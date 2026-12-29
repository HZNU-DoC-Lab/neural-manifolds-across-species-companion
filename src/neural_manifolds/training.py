"""Supervised, policy and language-loss kernels. Use only trusted local checkpoints."""
from __future__ import annotations

import contextlib
import hashlib
import json
import math
import os
from pathlib import Path
import random
import time
from typing import Any

import numpy as np

from .tasks import TaskGenerator, VectorTaskEnvironment, terminal_metrics, visual_render


def _write_json(path: Path, value: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, path)


def _seed(seed, torch):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    # Exact resume on the same platform is testable; cross-platform bitwise
    # equality is not claimed. Unsupported deterministic kernels fail visibly.
    torch.use_deterministic_algorithms(True)
    if hasattr(torch.backends, "cudnn"):
        torch.backends.cudnn.benchmark = False


def _rng(torch):
    return {"python": random.getstate(), "numpy": np.random.get_state(), "torch": torch.get_rng_state(), "cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else []}


def _restore_rng(state, torch):
    random.setstate(state["python"]); np.random.set_state(state["numpy"]); torch.set_rng_state(state["torch"].cpu())
    if torch.cuda.is_available() and state["cuda"]:
        torch.cuda.set_rng_state_all([s.cpu() for s in state["cuda"]])


@contextlib.contextmanager
def _preserve_rng(torch):
    """Analysis/model construction must not advance a live training RNG."""
    state = _rng(torch)
    try:
        yield
    finally:
        _restore_rng(state, torch)


def _save(path, state, torch):
    _require_finite(torch, "checkpoint state", state)
    tmp = path.with_suffix(".tmp")
    torch.save(state, tmp)
    os.replace(tmp, path)


def _load(path, torch):
    # Checkpoints are locally produced, trusted experiment state, including
    # NumPy and Python RNG state; never load arbitrary downloaded pickle files.
    state = torch.load(path, map_location="cpu", weights_only=False)
    _require_finite(torch, "loaded checkpoint state", state)
    return state


def _require_finite(torch, context, *values):
    """Aggregate tensor checks by device: one synchronization per device.

    Full state is checked only at construction/load/checkpoint; forward outputs
    and losses are checked each update, and clipping rejects nonfinite gradients.
    """
    checks = {}
    def visit(value):
        if torch.is_tensor(value):
            if value.is_floating_point() or value.is_complex():
                checks.setdefault(value.device, []).append(torch.isfinite(value.detach()).all())
        elif isinstance(value, dict):
            for item in value.values(): visit(item)
        elif isinstance(value, (list, tuple)):
            for item in value: visit(item)
        elif isinstance(value, (float, np.floating)) and not math.isfinite(value):
            raise FloatingPointError(f"Nonfinite {context}; software failure, not a learning outcome")
    for value in values: visit(value)
    if any(not bool(torch.stack(flags).all()) for flags in checks.values()):
        raise FloatingPointError(f"Nonfinite {context}; software failure, not a learning outcome")


def _device(torch, spec):
    selected = spec.get("device", "cuda" if torch.cuda.is_available() else "cpu")
    if selected.startswith("cuda") and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA device is available")
    return torch.device(selected)


def _tensors(batch, family, device, torch):
    obs = visual_render(batch.observations) if family == "visual_transformer" else batch.observations
    return torch.as_tensor(obs, device=device), torch.as_tensor(batch.targets, device=device), torch.as_tensor(batch.valid, device=device), torch.as_tensor(batch.report, device=device)


def _evaluate(model, generator, family, device, torch, n=1024, batch_size=128):
    model.eval()
    totals = {"terminal_choice_accuracy": 0., "legal_wait_accuracy": 0., "report_wait_rate": 0., "n_choices": 0}
    n_wait, wait_correct = 0, 0
    with torch.no_grad():
        for start in range(0, n, batch_size):
            batch = generator.sample(min(batch_size, n-start))
            x, y, valid, report = _tensors(batch, family, device, torch)
            logits, *_ = model(x, valid)
            _require_finite(torch, "validation logits", logits)
            metrics = terminal_metrics(logits.cpu().numpy(), batch)
            count = metrics["n_choices"]
            totals["terminal_choice_accuracy"] += metrics["terminal_choice_accuracy"] * count
            totals["report_wait_rate"] += metrics["report_wait_rate"] * count
            totals["n_choices"] += count
            w = valid & ~report
            n_wait += int(w.sum())
            wait_correct += int(((logits.argmax(-1) == 0) & w).sum())
    totals["terminal_choice_accuracy"] /= max(1, totals["n_choices"])
    totals["report_wait_rate"] /= max(1, totals["n_choices"])
    totals["legal_wait_accuracy"] = wait_correct / max(1, n_wait)
    model.train()
    return totals


def _extract(model, batch, path, family, device, torch):
    model.eval()
    with torch.no_grad():
        x, y, valid, report = _tensors(batch, family, device, torch)
        logits, hidden, state, layers = model(x, valid, return_layers=True)
        _require_finite(torch, "extracted model outputs", logits, hidden, state, layers)
    arrays = {"observations": batch.observations, "targets": batch.targets, "valid": batch.valid, "report": batch.report, "event": batch.event, "logits": logits.cpu().numpy(), "hidden": hidden.cpu().numpy()}
    arrays.update({f"latent_{k}": v for k, v in batch.latent.items()})
    arrays.update({k: v.detach().cpu().numpy() for k, v in layers.items()})
    if isinstance(state, tuple):
        arrays.update({f"recurrent_state_{i}": v.detach().cpu().numpy() for i, v in enumerate(state)})
    elif hasattr(state, "detach"):
        arrays["recurrent_state"] = state.detach().cpu().numpy()
    np.savez_compressed(path, **arrays)
    model.train()


def _profile(start, cpu_start, output, model, device, torch, extra):
    """Resource accounting stays outside the portable implementation."""
    return dict(extra, n_parameters=sum(p.numel() for p in model.parameters()))


def _supervised(spec, output, max_wall_seconds, torch):
    from .models import build_model
    start, cpu_start = time.monotonic(), time.process_time()
    family, seed = spec["family"], int(spec["seed"])
    _seed(seed, torch)
    device = _device(torch, spec)
    model = build_model(spec).to(device)
    _require_finite(torch, "initial model", model.state_dict())
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(spec.get("learning_rate", 3e-4)), weight_decay=float(spec.get("weight_decay", .01)))
    generator = TaskGenerator(spec["task"], seed, "train", spec.get("variant", "cued"))
    valid_generator = TaskGenerator(spec["task"], seed, "validation", spec.get("variant", "cued"))
    probe = TaskGenerator(spec["task"], seed, "validation", spec.get("variant", "cued"), stream=999).sample(int(spec.get("probe_episodes", 32)))
    checkpoint = output / "checkpoint.pt"
    update, seen, best, history, accumulated_seconds = 0, 0, -1., [], 0.
    if checkpoint.exists():
        state = _load(checkpoint, torch)
        validate_checkpoint_identity(state, spec)
        model.load_state_dict(state["model"]); optimizer.load_state_dict(state["optimizer"])
        generator.load_state_dict(state["generator"]); valid_generator.load_state_dict(state["validation_generator"])
        _restore_rng(state["rng"], torch)
        update, seen, best, history, accumulated_seconds = state["update"], state["episodes_seen"], state["best_accuracy"], state["history"], state["elapsed_seconds"]
        # A pause between the first checkpoint and probe export must not lose
        # the early TCN snapshot or substitute later weights for it.
        if family == "v11_causal_tcn":
            first = int(spec["validation_every"])
            if update == first:
                _extract(model, probe, output / "early_states.npz", family, device, torch)
            elif update > first and not (output / "early_states.npz").is_file():
                raise ValueError("Original early snapshot required for this resume")
    else:
        _save(output / "untrained.pt", {"model": model.state_dict(), "spec": spec, "spec_hash": _spec_hash(spec)}, torch)
        _extract(model, probe, output / "untrained_states.npz", family, device, torch)
        baseline = _evaluate(model, valid_generator, family, device, torch, n=int(spec.get("validation_episodes", 1024)), batch_size=int(spec.get("batch_size", 128)))
        history.append({"update": 0, "split": "validation", **baseline})
    cap = int(spec.get("max_updates", 100_000))
    batch_size, log_every = int(spec.get("batch_size", 128)), int(spec.get("validation_every", 1000))
    loader_seconds, train_seconds, io_seconds = 0., 0., 0.
    model.train()
    while update < cap:
        if max_wall_seconds is not None and time.monotonic()-start >= max_wall_seconds:
            break
        load_start = time.monotonic()
        batch = generator.sample(batch_size)
        x, y, valid, report = _tensors(batch, family, device, torch)
        loader_seconds += time.monotonic()-load_start
        tick = time.monotonic()
        logits, *_ = model(x, valid)
        _require_finite(torch, "supervised logits", logits)
        # Separate report/wait means prevent the many waiting steps from
        # dominating either learning or the primary success metric.
        ce = torch.nn.functional.cross_entropy(logits.reshape(-1, 3), y.reshape(-1), reduction="none").reshape_as(y)
        wait = valid & ~report
        loss = .5 * ce[report].mean() + .5 * ce[wait].mean()
        _require_finite(torch, "supervised loss", loss)
        optimizer.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        optimizer.step()
        train_seconds += time.monotonic()-tick
        update += 1; seen += batch_size
        if update % log_every == 0 or update == cap:
            metrics = _evaluate(model, valid_generator, family, device, torch, n=int(spec.get("validation_episodes", 1024)), batch_size=batch_size)
            history.append({"update": update, "split": "validation", "loss": float(loss.detach()), **metrics})
            if metrics["terminal_choice_accuracy"] > best:
                best = metrics["terminal_choice_accuracy"]
                _save(output / "best_validation.pt", {"model": model.state_dict(), "update": update, "accuracy": best, "spec": spec, "spec_hash": _spec_hash(spec)}, torch)
            # Performance-matched checkpoint is selected on validation only.
            if .8 <= metrics["terminal_choice_accuracy"] <= .9 and not (output / "performance_matched.pt").exists():
                _save(output / "performance_matched.pt", {"model": model.state_dict(), "update": update, "validation_accuracy": metrics["terminal_choice_accuracy"], "spec": spec, "spec_hash": _spec_hash(spec)}, torch)
            _write_json(output / "learning_curve.json", history)
            io_start = time.monotonic()
            _save(checkpoint, {"spec_hash": _spec_hash(spec), "spec": spec, "model": model.state_dict(), "optimizer": optimizer.state_dict(), "generator": generator.state_dict(), "validation_generator": valid_generator.state_dict(), "rng": _rng(torch), "update": update, "episodes_seen": seen, "best_accuracy": best, "history": history, "elapsed_seconds": accumulated_seconds + time.monotonic()-start}, torch)
            io_seconds += time.monotonic()-io_start
            if update == log_every:
                _extract(model, probe, output / "early_states.npz", family, device, torch)
    _save(checkpoint, {"spec_hash": _spec_hash(spec), "spec": spec, "model": model.state_dict(), "optimizer": optimizer.state_dict(), "generator": generator.state_dict(), "validation_generator": valid_generator.state_dict(), "rng": _rng(torch), "update": update, "episodes_seen": seen, "best_accuracy": best, "history": history, "elapsed_seconds": accumulated_seconds + time.monotonic()-start}, torch)
    _write_json(output / "learning_curve.json", history)
    _extract(model, probe, output / ("final_states.npz" if update >= cap else "latest_states.npz"), family, device, torch)
    profile = _profile(start, cpu_start, output, model, device, torch, {"updates_completed": update, "episodes_seen": seen, "valid_steps_last_batch": int(batch.valid.sum()) if update and "batch" in locals() else 0, "data_loader_seconds": loader_seconds, "optimizer_step_seconds": train_seconds, "checkpoint_io_seconds": io_seconds, "elapsed_seconds_all_executions": accumulated_seconds + time.monotonic()-start})
    status = "completed" if update >= cap else "checkpointed"
    _write_json(output / "model_cards.json", {"spec": spec, "status": status, "actual_training": True, "data_split": "No locked test data used", "primary_behavior": "terminal_choice_accuracy", "untrained_baseline": "untrained.pt and untrained_states.npz", "parameter_count": profile["n_parameters"], "input_memory": "full history" if "transformer" in family and model.memory_window is None else "recurrent hidden state or restricted history", "equal_memory_budget_comparison": {"common_state_budget_scalars": spec.get("memory_budget_elements"), "transformer_kv_cache_scalars_per_past_token": 1024 if "transformer" in family else None, "historical_attention_window": getattr(model, "memory_window", None), "recurrent_actual_state_scalars": (spec.get("hidden_size", 256)*(2 if family == "lstm" else 1)) if "transformer" not in family else None, "scope": "equal ceiling on persistent floating-point state; input history is masked, temporary workspace and parameters excluded; different actual usage reported"}, "failures_retained": True, "validation_best_accuracy": best, "convergence_claim": "requires held-out architecture/task analysis; training completion alone is not convergence"})
    return {"status": status, "updates": update, "output_dir": str(output), "best_validation_accuracy": best}


def _spec_hash(spec):
    # Walltime/device are execution controls; all scientific choices are hashed.
    clean = {k: v for k, v in spec.items() if k not in ("device", "wall_seconds", "max_wall_seconds", "output_dir")}
    implementation = hashlib.sha256()
    modules = ["tasks.py", "models.py", "training.py", "interventions.py"]
    if spec["family"] == "v11_causal_tcn":
        modules.append("tcn.py")
    for name in modules:
        implementation.update((Path(__file__).parent/name).read_bytes())
    return hashlib.sha256(json.dumps({"spec": clean, "implementation_sha256": implementation.hexdigest()}, sort_keys=True).encode()).hexdigest()


def validate_checkpoint_identity(checkpoint, spec):
    """Reject same-shaped weights from another task, seed or implementation."""
    embedded = checkpoint.get("spec")
    if not isinstance(embedded, dict) or _spec_hash(embedded) != _spec_hash(spec):
        raise ValueError("Checkpoint scientific identity does not match requested task/family/seed/specification")
    if checkpoint.get("spec_hash") != _spec_hash(spec):
        raise ValueError("Checkpoint implementation/source identity does not match current frozen engine")


def _ppo(spec, output, max_wall_seconds, torch):
    from .models import build_model
    start, cpu_start = time.monotonic(), time.process_time()
    seed = int(spec["seed"]); _seed(seed, torch)
    device = _device(torch, spec)
    model = build_model(spec).to(device)
    _require_finite(torch, "initial policy model", model.state_dict())
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(spec.get("learning_rate", 3e-4)), weight_decay=float(spec.get("weight_decay", .01)))
    n_envs, horizon = int(spec.get("n_envs", 64)), int(spec.get("rollout_steps", 128))
    env = VectorTaskEnvironment(spec["task"], seed, n_envs=n_envs)
    state = torch.zeros(n_envs, model.hidden_size, device=device)
    reset = torch.zeros(n_envs, dtype=torch.bool, device=device)
    step_count, update, history, elapsed_previous = 0, 0, [], 0.
    checkpoint = output / "checkpoint.pt"
    if checkpoint.exists():
        ckpt = _load(checkpoint, torch)
        if ckpt["spec_hash"] != _spec_hash(spec):
            raise ValueError("PPO specification changed across resume")
        model.load_state_dict(ckpt["model"]); optimizer.load_state_dict(ckpt["optimizer"])
        env.load_state_dict(ckpt["environment"])
        state, reset = ckpt["hidden"].to(device), ckpt["reset"].to(device)
        step_count, update, history, elapsed_previous = ckpt["environment_steps"], ckpt["update"], ckpt["history"], ckpt["elapsed_seconds"]
        _restore_rng(ckpt["rng"], torch)
    else:
        _save(output / "untrained.pt", {"model": model.state_dict(), "spec": spec, "spec_hash": _spec_hash(spec)}, torch)
    loaded_update, validation_seconds = update, 0.
    validation_episodes = int(spec.get("policy_validation_episodes", spec.get("validation_episodes", 1024)))

    def validation_assets(final=False):
        nonlocal validation_seconds
        work = [(output / "untrained_validation_states.npz", lambda: evaluate_policy(spec, output / "untrained.pt", output / "untrained_validation_states.npz", episodes=validation_episodes, split="validation"))]
        if final:
            work.extend([(output / "final_validation_states.npz", lambda: evaluate_policy(spec, checkpoint, output / "final_validation_states.npz", episodes=validation_episodes, split="validation")), (output / "paired_validation_states.npz", lambda: extract_policy_pair(spec, output / "untrained.pt", checkpoint, output / "untrained_validation_states.npz", output / "paired_validation_states.npz"))])
        for path, operation in work:
            if (not path.exists() or not path.with_suffix(".json").exists()) and max_wall_seconds is not None and max_wall_seconds-(time.monotonic()-start) < 30:
                return False
            tick = time.monotonic()
            operation()
            validation_seconds += time.monotonic()-tick
        return True

    validation_assets()
    cap = int(spec.get("max_environment_steps", 10_000_000))
    gamma, gae_lambda, clip = .99, .95, .2
    while step_count + n_envs <= cap and update < int(spec.get("max_updates", math.ceil(cap/n_envs/horizon))):
        if max_wall_seconds is not None and time.monotonic()-start >= max_wall_seconds:
            break
        length = min(horizon, (cap-step_count)//n_envs)
        initial_state = state.detach().clone()
        observations, resets, actions, log_probs, values, rewards, dones = [], [], [], [], [], [], []
        stats = {"n_choices": 0, "n_correct": 0, "illegal_actions": 0, "unnecessary_waits": 0}
        with torch.no_grad():
            for _ in range(length):
                obs = torch.as_tensor(env.observe(), device=device)
                logits, value, state = model.step(obs, state, reset)
                _require_finite(torch, "policy rollout outputs", logits, value, state)
                distribution = torch.distributions.Categorical(logits=logits)
                action = distribution.sample()
                _, reward, done, info = env.step(action.cpu().numpy())
                observations.append(obs); resets.append(reset); actions.append(action); log_probs.append(distribution.log_prob(action)); values.append(value)
                rewards.append(torch.as_tensor(reward, device=device)); dones.append(torch.as_tensor(done, device=device))
                stats["n_choices"] += int(info["terminal"].sum()); stats["n_correct"] += int(info["correct"].sum()); stats["illegal_actions"] += int(info["illegal"].sum()); stats["unnecessary_waits"] += int(info["unnecessary_wait"].sum())
                reset = torch.as_tensor(done, device=device)
            _, next_value, _ = model.step(torch.as_tensor(env.observe(), device=device), state, reset)
            _require_finite(torch, "policy bootstrap value", next_value)
        obs_t, resets_t, actions_t, old_log, value_t, reward_t, done_t = [torch.stack(v) for v in (observations, resets, actions, log_probs, values, rewards, dones)]
        advantage = torch.zeros_like(reward_t); running = torch.zeros(n_envs, device=device)
        for t in reversed(range(length)):
            next_v = next_value if t == length-1 else value_t[t+1]
            mask = (~done_t[t]).float()
            delta = reward_t[t] + gamma*next_v*mask - value_t[t]
            running = delta + gamma*gae_lambda*mask*running
            advantage[t] = running
        returns = advantage + value_t
        normalized = (advantage-advantage.mean()) / (advantage.std(unbiased=False)+1e-8)
        _require_finite(torch, "PPO returns and advantages", returns, normalized)
        for epoch in range(int(spec.get("ppo_epochs", 4))):
            # Keep temporal order and reconstruct recurrent state for each
            # complete environment trajectory in every optimization epoch.
            for ids in torch.randperm(n_envs, device=device).split(int(spec.get("ppo_minibatch_envs", 16))):
                p, v, _, _ = model.rollout(obs_t[:, ids], initial_state[ids], resets_t[:, ids])
                _require_finite(torch, "PPO optimization outputs", p, v)
                distribution = torch.distributions.Categorical(logits=p)
                new_log = distribution.log_prob(actions_t[:, ids])
                ratio = (new_log-old_log[:, ids]).exp()
                a = normalized[:, ids]
                policy_loss = -torch.minimum(ratio*a, ratio.clamp(1-clip, 1+clip)*a).mean()
                value_loss = .5*(v-returns[:, ids]).square().mean()
                entropy = distribution.entropy().mean()
                loss = policy_loss + float(spec.get("value_loss_coefficient", .5))*value_loss - float(spec.get("entropy_coefficient", .01))*entropy
                _require_finite(torch, "PPO loss", loss)
                optimizer.zero_grad(set_to_none=True); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True); optimizer.step()
        state = state.detach()
        step_count += n_envs*length; update += 1
        history.append({"update": update, "environment_steps": step_count, "terminal_choice_accuracy": stats["n_correct"]/stats["n_choices"] if stats["n_choices"] else None, **stats, "policy_loss": float(policy_loss.detach()), "value_loss": float(value_loss.detach()), "entropy": float(entropy.detach())})
        if update % int(spec.get("checkpoint_every", 10)) == 0:
            _save(checkpoint, {"spec": spec, "spec_hash": _spec_hash(spec), "model": model.state_dict(), "optimizer": optimizer.state_dict(), "environment": env.state_dict(), "hidden": state.cpu(), "reset": reset.cpu(), "rng": _rng(torch), "environment_steps": step_count, "update": update, "history": history, "elapsed_seconds": elapsed_previous+time.monotonic()-start}, torch)
            _write_json(output / "learning_curve.json", history)
    # Once the fit cap is reached, leave its checkpoint bytes unchanged while
    # an interrupted extraction resumes. File hashes bind the paired outputs.
    if update != loaded_update or not checkpoint.exists():
        _save(checkpoint, {"spec": spec, "spec_hash": _spec_hash(spec), "model": model.state_dict(), "optimizer": optimizer.state_dict(), "environment": env.state_dict(), "hidden": state.cpu(), "reset": reset.cpu(), "rng": _rng(torch), "environment_steps": step_count, "update": update, "history": history, "elapsed_seconds": elapsed_previous+time.monotonic()-start}, torch)
    _write_json(output / "learning_curve.json", history)
    finished = step_count+n_envs > cap or update >= int(spec.get("max_updates", math.ceil(cap/n_envs/horizon)))
    validation_complete = validation_assets(final=True) if finished else False
    _profile(start, cpu_start, output, model, device, torch, {"environment_steps": step_count, "updates": update, "elapsed_seconds_all_executions": elapsed_previous+time.monotonic()-start, "policy_validation_seconds_this_execution": validation_seconds, "paired_validation_complete": validation_complete, "policy_validation_requested_trials": validation_episodes})
    result = {"status": "completed" if finished and validation_complete else "checkpointed", "environment_steps": step_count, "updates": update, "output_dir": str(output), "training_cap_reached": finished, "paired_validation_complete": validation_complete}
    _write_json(output / "model_cards.json", {**result, "spec": spec, "algorithm": "recurrent PPO", "actual_training": True, "discount": gamma, "gae_lambda": gae_lambda, "clipping": clip, "evaluation": "learning curve is on-policy training behavior; separate immutable untrained/final independent interactive validation is exported", "reversal_variant": "reward-inferred sign-to-action reversal, one random hidden switch per 20-trial block; trainingpositions7/9/11/13 heldout8/10/12", "maintenance_variant": "actual delayed matching with balanced independent match/nonmatch probe after a sample-free delay", "untrained_baseline": "untrained.pt", "hidden_state_extraction": "untrained_validation_states.npz and final_validation_states.npz include actions, rewards, resets, trial/episode IDs and analysis-only oracle metadata", "paired_representation_control": "paired_validation_states.npz compares both models on the identical frozen untrained observation/reset history; off-policy representation control, not an interactive behavior score", "inference_status": "requires held-out geometry/coordination and independent-seed tests; export completion is not convergence"})
    return result


def evaluate_policy(spec: dict, checkpoint: Path, output: Path, episodes=1024, split="validation"):
    """Immutable independent validation, including analysis-only oracle metadata.

    Every recorded action can be replayed against a fresh environment. Model
    construction and evaluation restore all caller RNG states even on failure.
    Oracle targets, hidden rules and future switch positions are never inputs.
    """
    import torch
    from .models import build_model
    from .core import canonical_hash, file_hash, immutable_json, read_json
    from .interventions import _atomic_npz_once
    from .tasks import FEATURES, TASK_VERSION, generator_seed
    if episodes < 1:
        raise ValueError("Policy evaluation requires at least one requested trial")
    checkpoint, output = Path(checkpoint), Path(output).with_suffix(".npz")
    identity = {"version": "policy-validation-provenance-v2", "spec_hash": _spec_hash(spec), "checkpoint_sha256": file_hash(checkpoint), "requested_trials": episodes, "split": split, "n_envs": 16, "action_selection": "argmax", "task_version": TASK_VERSION, "environment_generator_seed": str(generator_seed(int(spec["seed"]), split))}
    identity_hash = canonical_hash(identity)
    metadata_path = output.with_suffix(".json")
    if metadata_path.exists():
        saved = read_json(metadata_path)
        if saved["identity_hash"] != identity_hash or not output.exists() or file_hash(output) != saved["arrays_sha256"]:
            raise ValueError("Immutable policy evaluation identity or arrays differ")
        return saved["metrics"]
    with _preserve_rng(torch):
        ckpt = _load(checkpoint, torch); validate_checkpoint_identity(ckpt, spec)
        device = _device(torch, spec)
        model = build_model(spec).to(device)
        model.load_state_dict(ckpt["model"]); model.eval()
        env = VectorTaskEnvironment(spec["task"], int(spec["seed"]), n_envs=16, split=split)
        state = torch.zeros(16, model.hidden_size, device=device)
        reset = torch.zeros(16, dtype=torch.bool, device=device)
        arrays, count, correct, completed_trials, failed_report = {}, 0, 0, 0, 0
        max_steps = max(100, math.ceil(episodes*100/16))
        with torch.no_grad():
            for step in range(max_steps):
                obs, oracle = env.observe(), env.oracle_state()
                logits, values, state = model.step(torch.as_tensor(obs, device=device), state, reset)
                _require_finite(torch, "policy validation outputs", logits, values, state)
                actions = logits.argmax(-1).cpu().numpy()
                _, reward, done, info = env.step(actions)
                count += int(info["terminal"].sum()); correct += int(info["correct"].sum())
                failed_report += int(info["timed_out"].sum()); completed_trials += int(info["trial_completed"].sum())
                row = {"hidden": state.cpu().numpy(), "observations": obs, "actions": actions, "rewards": reward, "logits": logits.cpu().numpy(), "values": values.cpu().numpy(), "reset_before_step": reset.cpu().numpy(), "reset_after_step": done, "valid": np.ones(16, bool), "report": obs[:, 4] > .5, **info, **{f"oracle_{k}": v for k, v in oracle.items()}}
                for key, value in row.items():
                    arrays.setdefault(key, []).append(np.asarray(value).copy())
                reset = torch.as_tensor(done, device=device)
                if completed_trials >= episodes:
                    break
        if completed_trials < episodes:
            raise RuntimeError("Policy validation exceeded the prespecified safety horizon before completing requested trials")
        metrics = {"terminal_choice_accuracy": correct/completed_trials, "n_trials": completed_trials, "n_responses": count, "n_no_response": failed_report, "split": split}
        output.parent.mkdir(parents=True, exist_ok=True)
        _atomic_npz_once(output, **{k: np.stack(v) for k, v in arrays.items()})
        immutable_json(metadata_path, {"identity": identity, "identity_hash": identity_hash, "arrays_sha256": file_hash(output), "metrics": metrics, "feature_names": list(FEATURES), "hidden_state_phase": "after processing each current observation and applying reset_before_step", "oracle_scope": "analysis only; all oracle_* arrays excluded from observation/policy/optimizer inputs", "episode_semantics": "reversal episodes are 20-trial blocks; other tasks reset every trial", "paired_behavior_scope": "same held-out environment seed and task distribution; realized trajectories may differ across policies due to actions/feedback"})
        return metrics


def extract_policy_pair(spec, untrained_checkpoint, final_checkpoint, reference_validation, output):
    """Matched-input state comparison on a frozen untrained validation history.

    Interactive performance is measured separately for each policy. The final
    model here receives the untrained policy's observed feedback/reset history;
    it is an off-policy representation control, never an interactive score.
    """
    import torch
    from .models import build_model
    from .core import canonical_hash, file_hash, immutable_json, read_json
    from .interventions import _atomic_npz_once
    untrained_checkpoint, final_checkpoint = Path(untrained_checkpoint), Path(final_checkpoint)
    reference_validation, output = Path(reference_validation), Path(output).with_suffix(".npz")
    reference_meta = read_json(reference_validation.with_suffix(".json"))
    if file_hash(reference_validation) != reference_meta["arrays_sha256"] or file_hash(untrained_checkpoint) != reference_meta["identity"]["checkpoint_sha256"] or reference_meta["identity"]["spec_hash"] != _spec_hash(spec):
        raise ValueError("Paired representation reference is not bound to the requested untrained model")
    identity = {"version": "policy-shared-input-pair-v1", "spec_hash": _spec_hash(spec), "untrained_checkpoint_sha256": file_hash(untrained_checkpoint), "final_checkpoint_sha256": file_hash(final_checkpoint), "reference_arrays_sha256": file_hash(reference_validation)}
    identity_hash, metadata_path = canonical_hash(identity), output.with_suffix(".json")
    if metadata_path.exists():
        saved = read_json(metadata_path)
        if saved["identity_hash"] != identity_hash or not output.exists() or file_hash(output) != saved["arrays_sha256"]:
            raise ValueError("Immutable paired policy representation identity or arrays differ")
        return saved["summary"]
    with _preserve_rng(torch):
        untrained = _load(untrained_checkpoint, torch); final = _load(final_checkpoint, torch)
        validate_checkpoint_identity(untrained, spec); validate_checkpoint_identity(final, spec)
        device = _device(torch, spec)
        model = build_model(spec).to(device); model.load_state_dict(final["model"]); model.eval()
        with np.load(reference_validation, allow_pickle=False) as reference:
            arrays = {key: reference[key] for key in reference.files}
        state = torch.zeros(arrays["observations"].shape[1], model.hidden_size, device=device)
        hidden, logits = [], []
        with torch.no_grad():
            for obs, reset in zip(arrays["observations"], arrays["reset_before_step"]):
                p, _, state = model.step(torch.as_tensor(obs, device=device), state, torch.as_tensor(reset, device=device))
                _require_finite(torch, "paired policy outputs", p, state)
                hidden.append(state.cpu().numpy()); logits.append(p.cpu().numpy())
        paired = {"untrained_hidden": arrays["hidden"], "trained_hidden": np.stack(hidden), "untrained_logits": arrays["logits"], "trained_logits": np.stack(logits)}
        for key, value in arrays.items():
            if key in ("hidden", "logits", "values"):
                continue
            name = key if key.startswith("oracle_") or key in ("observations", "reset_before_step", "reset_after_step", "valid", "report") else f"reference_{key}"
            paired[name] = value
        output.parent.mkdir(parents=True, exist_ok=True)
        _atomic_npz_once(output, **paired)
        summary = {"n_steps": len(hidden), "n_envs": len(state), "split": reference_meta["identity"]["split"], "reference_policy": "untrained", "interactive_performance": "not computed from this replay; use separate untrained/final interactive validation"}
        immutable_json(metadata_path, {"identity": identity, "identity_hash": identity_hash, "arrays_sha256": file_hash(output), "summary": summary, "scope": "identical observations and reset/feedback history for both hidden-state trajectories; off-policy shared-input representation control", "oracle_scope": "analysis only; oracle arrays never enter model inputs"})
        return summary


def causal_lm_accumulate_loss(model, input_ids, attention_mask, labels, microbatch_size=1):
    """Backpropagate the exact effective-batch shifted-token mean objective.

    The caller zeros gradients before this function and clips/steps once after
    it. Chunk losses are weighted by supervised shifted-token counts, rather
    than averaging differently sized chunks or changing optimizer exposure.
    """
    import torch
    if microbatch_size < 1 or input_ids.ndim != 2 or input_ids.shape != attention_mask.shape or input_ids.shape != labels.shape:
        raise ValueError("Aligned causal-LM arrays and positive microbatch size required")
    if input_ids.shape[1] < 2 or torch.any(labels[attention_mask == 0] != -100):
        raise ValueError("Causal targets must have a preceding token and padding targets must be ignored")
    target_count = int((labels[:, 1:] != -100).sum())
    if target_count < 1:
        raise ValueError("No supervised shifted target tokens in effective batch")
    total_loss = input_ids.new_zeros((), dtype=torch.float64)
    for start in range(0, len(input_ids), microbatch_size):
        stop = min(start+microbatch_size, len(input_ids))
        count = int((labels[start:stop, 1:] != -100).sum())
        if not count:
            continue
        length = int(attention_mask[start:stop].sum(1).max())
        result = model(input_ids=input_ids[start:stop, :length], attention_mask=attention_mask[start:stop, :length], labels=labels[start:stop, :length])
        _require_finite(torch, "causal-LM microbatch outputs", result.loss, getattr(result, "logits", None))
        loss = result.loss*(count/target_count)
        loss.backward()
        total_loss = total_loss+loss.detach().double()
    return float(total_loss), target_count
