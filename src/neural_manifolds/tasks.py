"""Controlled latent tasks shared by symbolic, visual and language renderers.

The proposal leaves stimulus distributions and episode lengths within ranges
unspecified. This module is the versioned operationalization; changing these
choices after a frozen comparison requires an amendment. No target is an input.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Any

import numpy as np

TASKS = ("discrimination", "action_selection", "accumulation", "maintenance", "updating")
FEATURES = ("evidence_a", "evidence_b", "cue_a", "cue_b", "report_permitted", "previous_reward", "previous_action", "trial_start")
SPLIT_NAMES = ("train", "validation", "test", "intervention_basis", "intervention_test")
TASK_VERSION = "latent-tasks-v3-trial-provenance"
EVIDENCE_QUANTUM = .25
EVIDENCE_LEVELS = np.arange(-12, 13, dtype=np.float32) * EVIDENCE_QUANTUM


def quantize_evidence(values):
    """One shared generator quantization, before task labels and rendering."""
    return (np.rint(np.clip(values, -3, 3)/EVIDENCE_QUANTUM)*EVIDENCE_QUANTUM).astype(np.float32)


def language_alphabet(split):
    return "ABCDEFGHIJKLMNOPQRSTUVWXY" if split == "train" else "YXWVUTSRQPONMLKJIHGFEDCBA"


def language_pair(values, split="train"):
    values = np.asarray(values)/EVIDENCE_QUANTUM
    if values.shape != (2,) or not np.allclose(values, np.rint(values), atol=1e-6) or np.any(np.abs(values) > 12):
        raise ValueError("Language renderer requires two exact common-generator evidence values")
    alphabet = language_alphabet(split)
    return "".join(alphabet[int(round(float(v)))+12] for v in values)


def decode_language_pair(pair, split="train"):
    alphabet = language_alphabet(split)
    if len(pair) != 2 or any(letter not in alphabet for letter in pair):
        raise ValueError("Invalid evidence pair")
    return np.asarray([(alphabet.index(letter)-12)*EVIDENCE_QUANTUM for letter in pair], np.float32)


def generator_seed(initialization_seed: int, split: str, stream: int = 0) -> int:
    """Separate RNG namespaces, including held-out intervention-basis activity."""
    if split not in SPLIT_NAMES:
        raise ValueError(f"Unknown split {split!r}")
    digest = hashlib.sha256(f"{TASK_VERSION}:{initialization_seed}:{split}:{stream}".encode()).digest()
    return int.from_bytes(digest[:8], "little")


@dataclass
class Batch:
    observations: np.ndarray  # [batch,time,feature]
    targets: np.ndarray       # 0=wait; 1=negative; 2=positive
    valid: np.ndarray
    report: np.ndarray        # permitted response steps, never padded steps
    event: np.ndarray         # 0=padding,1=sample,2=delay,3=report,4=distractor
    latent: dict[str, np.ndarray]

    def metadata(self) -> dict[str, Any]:
        return {"task_version": TASK_VERSION, "feature_names": FEATURES, "n_episodes": len(self.observations), "n_valid_steps": int(self.valid.sum()), "n_report_steps": int(self.report.sum())}


class TaskGenerator:
    """Independent streams and held-out delay/difficulty/distractor combinations.

    Validation is reserved for development and checkpoint selection. Test uses
    strengths absent from training, longer delays and distractor levels not
    trained in combination. Test is never called by the training loop.
    """
    def __init__(self, task: str, seed: int, split: str = "train", variant: str = "cued", stream: int = 0):
        aliases = {"delayed_matching": "maintenance", "delayed_match": "maintenance", "evidence_accumulation": "accumulation", "reversal": "updating", "context_accumulation": "accumulation"}
        self.task = aliases.get(task, task)
        if self.task not in TASKS:
            raise ValueError(f"Unsupported task {task!r}")
        if variant not in ("cued", "reward_inferred"):
            raise ValueError(f"Unsupported updating variant {variant!r}")
        self.variant, self.split = variant, split
        self.stream_seed = generator_seed(seed, split, stream)
        self.rng = np.random.default_rng(self.stream_seed)
        self.n_generated = 0

    def state_dict(self) -> dict:
        return {"rng": self.rng.bit_generator.state, "n_generated": self.n_generated}

    def load_state_dict(self, state: dict) -> None:
        self.rng.bit_generator.state = state["rng"]
        self.n_generated = state["n_generated"]

    def _difficulty(self) -> float:
        values = {"train": (.15, .35, .7, 1.), "validation": (.15, .35, .7, 1.), "test": (.225, .5, .85)}
        return float(self.rng.choice(values.get(self.split, (.225, .5, .85))))

    def _delay(self) -> int:
        values = list(range(10, 41, 2)) if self.split == "train" else list(range(11, 40, 2))
        return int(self.rng.choice(values))

    def _episode(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
        r = self.rng
        sign, irrelevant_sign = r.choice((-1, 1), 2)
        strength, context, delay = self._difficulty(), int(r.choice((-1, 1))), self._delay()
        evidence_steps = int(r.integers(20, 61)) if self.task in ("accumulation", "updating") else int(r.integers(3, 8))
        if self.task == "maintenance":
            evidence_steps = 3
        n = evidence_steps + (delay if self.task == "maintenance" else 2) + 3
        x = np.zeros((n, len(FEATURES)), np.float32)
        event = np.full(n, 2, np.int8)
        x[0, 7] = 1
        event[:evidence_steps] = 1
        evidence_a = quantize_evidence(r.normal(sign * strength, .7, evidence_steps))
        evidence_b = quantize_evidence(r.normal(irrelevant_sign * strength, .7, evidence_steps))
        x[:evidence_steps, 0] = evidence_a
        x[:evidence_steps, 1] = evidence_b
        distractor = 0.
        if self.task == "discrimination":
            # Correct class is the generative signed stimulus, with observation noise.
            target_sign = sign
        elif self.task == "action_selection":
            x[:, 2] = context
            target_sign = sign * context
        elif self.task in ("accumulation", "updating"):
            channel = 0 if context == 1 else 1
            x[:, 2 + channel] = 1
            target_sign = 1 if float((evidence_a if channel == 0 else evidence_b).sum()) >= 0 else -1
        else:
            x[:evidence_steps, 1] = 0
            distractor = float(r.choice((0., .3) if self.split == "train" else (.15, .45)))
            x[evidence_steps:evidence_steps + delay, 1] = quantize_evidence(r.normal(0., distractor, delay))
            event[evidence_steps:evidence_steps + delay] = 4 if distractor else 2
            # Rule is revealed only after the sample is absent.
            x[-3:, 2] = context
            target_sign = sign * context
        x[-3:, 4] = 1
        event[-3:] = 3
        y = np.zeros(n, np.int64)
        y[-3:] = 1 if target_sign < 0 else 2
        latent = {"stimulus_sign": int(sign), "irrelevant_sign": int(irrelevant_sign), "strength": strength, "context": context, "delay": delay, "distractor": distractor, "evidence_steps": evidence_steps, "target": int(y[-1]), "switch": 0}
        return x, y, event, latent

    def _updating_block(self):
        # A block is one episode with eight choices. A switch changes which
        # evidence channel matters. Past action/reward is observable; the hidden
        # channel is absent from reward-inferred observations.
        parts, ys, events, latents = [], [], [], []
        context = int(self.rng.choice((-1, 1)))
        last_action = last_target = None  # Only queried after the first trial.
        switch_at = int(self.rng.integers(3, 6))
        for trial in range(8):
            if trial == switch_at:
                context *= -1
            x, y, event, lat = self._episode()
            channel = 0 if context == 1 else 1
            n = int(lat["evidence_steps"])
            target = 2 if x[:n, channel].sum() >= 0 else 1
            y[-3:] = target
            x[:, 2:4] = 0
            if self.variant == "cued":
                x[:, 2 + channel] = 1
            # Random probing actions generate legitimate history, never the
            # current correct action. At each next trial feedback concerns the
            # preceding trial, allowing inference of the old contingency.
            if trial:
                x[0, 5] = float(last_action == last_target)
                x[0, 6] = -1 if last_action == 1 else 1
            last_action = int(self.rng.integers(1, 3))
            last_target = target
            lat.update(context=context, target=target, switch=int(trial == switch_at))
            parts.append(x); ys.append(y); events.append(event); latents.append(lat)
        first = latents[0].copy()
        first.update(switch=switch_at, n_trials=8, scalar_summary_scope="first_trial_only")
        # Every trial's oracle labels remain available for matched-phase RDMs,
        # switching contrasts and difficulty stratification. These arrays never
        # enter an observation renderer or a policy/model input.
        for key in latents[0]:
            first[f"trial_{key}"] = np.asarray([lat[key] for lat in latents])
        lengths = np.asarray([len(part) for part in parts], dtype=np.int64)
        first["trial_start_step"] = np.r_[0, lengths.cumsum()[:-1]]
        first["trial_stop_step"] = lengths.cumsum()
        first["trial_report_step"] = lengths.cumsum()-3
        return np.concatenate(parts), np.concatenate(ys), np.concatenate(events), first

    def sample(self, batch_size: int) -> Batch:
        episodes = [self._updating_block() if self.task == "updating" else self._episode() for _ in range(batch_size)]
        length = max(len(e[0]) for e in episodes)
        x = np.zeros((batch_size, length, len(FEATURES)), np.float32)
        y = np.zeros((batch_size, length), np.int64)
        event = np.zeros((batch_size, length), np.int8)
        valid = np.zeros((batch_size, length), bool)
        latent = {k: [] for k in episodes[0][3]}
        for i, (xi, yi, ei, li) in enumerate(episodes):
            n = len(xi)
            x[i, :n], y[i, :n], event[i, :n], valid[i, :n] = xi, yi, ei, True
            for key in latent:
                latent[key].append(li[key])
        latent["episode_id"] = [hashlib.sha256(f"{self.task}:{self.variant}:{self.stream_seed}:{self.n_generated+i}".encode()).hexdigest() for i in range(batch_size)]
        latent["generator_seed"] = [str(self.stream_seed)] * batch_size
        if self.task == "updating":
            latent["trial_id"] = [[f"{episode_id}:trial{j}" for j in range(8)] for episode_id in latent["episode_id"]]
        self.n_generated += batch_size
        return Batch(x, y, valid, (x[..., 4] > .5) & valid, event, {k: np.asarray(v) for k, v in latent.items()})


def visual_render(observations: np.ndarray) -> np.ndarray:
    """Render observations into 16x16 grayscale patches, without latent labels.

    All eight observed channels occupy fixed 4x8 patches. Stimulus values are
    clipped to the same fixed range for all renderers, rather than standardized
    using a target or future episode statistics.
    """
    x = np.asarray(observations, np.float32)
    images = np.zeros((*x.shape[:-1], 1, 16, 16), np.float32)
    for j in range(8):
        row, col = (j // 2) * 4, (j % 2) * 8
        images[..., 0, row:row+4, col:col+8] = np.clip(x[..., j], -3, 3)[..., None, None] / 3
    return images


def terminal_metrics(logits: np.ndarray, batch: Batch) -> dict[str, float]:
    """Choice accuracy is averaged over trials, not abundant waiting steps."""
    pred = np.asarray(logits).argmax(-1)
    # Exactly one scored time per response window: its first permitted step.
    first = batch.report & ~np.concatenate((np.zeros((len(batch.report), 1), bool), batch.report[:, :-1]), axis=1)
    return {"terminal_choice_accuracy": float((pred[first] == batch.targets[first]).mean()), "legal_wait_accuracy": float((pred[batch.valid & ~batch.report] == 0).mean()), "report_wait_rate": float((pred[first] == 0).mean()), "n_choices": int(first.sum())}


def language_render(batch: Batch, split: str = "train", task: str = "maintenance") -> list[tuple[str, str]]:
    """Literal observed event streams; no hidden context or future rule text.

    Arbitrary vocabulary remapping differs in held-out test surface forms.
    Stimulus quantization occurs in the common generator, before deriving
    labels. Letter encoding is reversible and never changes evidence sums.
    """
    labels = ("ka", "zo") if split == "train" else ("vem", "nuk")
    alphabet = language_alphabet(split)
    instructions = {"discrimination": "Classify noisy signed stimulus a.", "action_selection": "Classify a multiplied by cued mapping c.", "accumulation": "Sum evidence in cued channel a or b and classify sign.", "maintenance": "Remember original a sample, ignore b distractors, classify sample sign times final c.", "updating": "Use currently cued evidence channel; a new cue changes the relevant channel."}
    records = []
    for i in range(len(batch.observations)):
        x = batch.observations[i]
        starts = np.flatnonzero(batch.report[i] & ~np.r_[False, batch.report[i, :-1]])
        for step in starts:
            history = []
            # Cued updating is rendered trial by trial; every new rule is
            # observed. Reward-inferred reversal has its separate RL arm.
            trial_starts = np.flatnonzero(x[:step+1, 7] > .5)
            beginning = int(trial_starts[-1]) if len(trial_starts) else 0
            # Encode every event up to the actual response; no answer in prompt.
            last_cue = None
            for row in x[beginning:step+1]:
                cue = tuple(row[2:4].astype(int))
                if cue != last_cue:
                    history.append(f"c={cue[0]},{cue[1]}")
                    last_cue = cue
                if row[5] or row[6]:
                    history.append(f"past={int(row[6])},{int(row[5])}")
                history.append(language_pair(row[:2], split))
                if row[4]:
                    history.append("go")
            key = " ".join(f"{letter}={float(value):g}" for value, letter in zip(EVIDENCE_LEVELS, alphabet))
            prompt = f"{instructions[task]} Each pair is exact a,b at one step. {key}. Negative={labels[0]}, positive={labels[1]}. " + ";".join(history) + ". Response:"
            records.append((prompt, labels[int(batch.targets[i, step]) - 1]))
    return records


class VectorTaskEnvironment:
    """Vectorized task environment with legal waiting, reward and block history.

    For reward-inferred reversal, policy history crosses trial boundaries;
    block resets, rather than rewarded responses, reset recurrent state.
    """
    def __init__(self, task: str, seed: int, n_envs: int = 64, split: str = "train"):
        self.task, self.n_envs, self.seed, self.split = task, n_envs, int(seed), split
        base = "updating" if task in ("reversal", "updating") else task
        self.generator = TaskGenerator(base, seed, split, variant="reward_inferred")
        self.episodes = []
        self.position = np.zeros(n_envs, np.int64)
        self.last_action = np.zeros(n_envs, np.int64)
        self.trial_count = np.zeros(n_envs, np.int64)
        self.episode_count = np.zeros(n_envs, np.int64)
        self.total_trials = np.zeros(n_envs, np.int64)
        self.episode_step = np.zeros(n_envs, np.int64)
        self.rule = self.generator.rng.choice((-1, 1), n_envs)
        self.switch_positions = np.asarray((7, 9, 11, 13) if split == "train" else (8, 10, 12), int)
        self.switch_at = self.generator.rng.choice(self.switch_positions, n_envs)
        for i in range(n_envs):
            self.episodes.append(self._new_trial(i))

    def _new_trial(self, i):
        if self.task in ("reversal", "updating"):
            if self.trial_count[i] == self.switch_at[i]:
                self.rule[i] *= -1
            # Contingency reversal uses same sensory evidence with a hidden
            # sign-to-response mapping. This differs explicitly from cued
            # relevant-channel switching in the supervised grid.
            old = self.generator.task
            self.generator.task = "discrimination"
            x, y, event, lat = self.generator._episode()
            self.generator.task = old
            x[:, 2:4] = 0
            target = 1 if lat["stimulus_sign"] * self.rule[i] < 0 else 2
            y[-3:] = target
            lat.update(hidden_switch_position=int(self.switch_at[i]), target=target)
            return x, y, event, lat
        episode = self.generator._episode()
        if self.task in ("maintenance", "delayed_matching", "delayed_match"):
            # Actual delayed matching: an independently selected match/nonmatch
            # probe is revealed after the sample-free delay. The sign of the
            # probe alone is balanced and cannot identify the response.
            x, y, event, lat = episode
            match = bool(self.generator.rng.integers(0, 2))
            probe_sign = lat["stimulus_sign"] * (1 if match else -1)
            x[:, 2:4] = 0
            x[-3:, 0] = probe_sign*lat["strength"]
            y[-3:] = 2 if match else 1
            lat.update(match=match, probe_sign=probe_sign, target=int(y[-1]))
        return episode

    def observe(self):
        return np.stack([e[0][p] for e, p in zip(self.episodes, self.position)])

    def oracle_state(self):
        """Analysis-only ground truth, deliberately separate from observe().

        The policy receives exactly FEATURES, never this dictionary. Capturing
        it consumes no random values and does not alter environment dynamics.
        """
        episode_ids = [hashlib.sha256(f"{TASK_VERSION}:{self.task}:{self.seed}:{self.split}:{self.n_envs}:env{i}:episode{self.episode_count[i]}".encode()).hexdigest() for i in range(self.n_envs)]
        latent = [episode[3] for episode in self.episodes]
        reversal = self.task in ("updating", "reversal")
        context = np.asarray([int(row["context"]) if self.generator.task == "accumulation" else 0 for row in latent])
        return {"episode_id": np.asarray(episode_ids), "trial_id": np.asarray([f"{episode_id}:trial{self.trial_count[i]}" for i, episode_id in enumerate(episode_ids)]), "environment_index": np.arange(self.n_envs), "episode_index": self.episode_count.copy(), "trial_index": self.trial_count.copy(), "trial_serial": self.total_trials.copy(), "step_in_trial": self.position.copy(), "step_in_episode": self.episode_step.copy(), "event_code": np.asarray([episode[2][p] for episode, p in zip(self.episodes, self.position)]), "target_action": np.asarray([episode[1][-1] for episode in self.episodes]), "true_rule": self.rule.copy() if reversal else context, "hidden_switch_position": self.switch_at.copy() if reversal else np.full(self.n_envs, -1), "stimulus_sign": np.asarray([row["stimulus_sign"] for row in latent]), "irrelevant_sign": np.asarray([row["irrelevant_sign"] for row in latent]), "strength": np.asarray([row["strength"] for row in latent]), "delay": np.asarray([row["delay"] for row in latent]), "distractor": np.asarray([row["distractor"] for row in latent]), "evidence_steps": np.asarray([row["evidence_steps"] for row in latent]), "match": np.asarray([int(row.get("match", -1)) for row in latent]), "probe_sign": np.asarray([row.get("probe_sign", 0) for row in latent])}

    def step(self, actions):
        actions = np.asarray(actions)
        if actions.shape != (self.n_envs,) or not np.isin(actions, (0, 1, 2)).all():
            raise ValueError("One integer wait/negative/positive action per environment is required")
        rewards = np.zeros(self.n_envs, np.float32)
        dones = np.zeros(self.n_envs, bool)
        info = {name: np.zeros(self.n_envs, bool) for name in ("terminal", "correct", "illegal", "unnecessary_wait", "trial_completed", "timed_out")}
        for i, action in enumerate(actions):
            x, y, _, _ = self.episodes[i]
            pos = self.position[i]
            permitted = x[pos, 4] > .5
            terminal = permitted and action in (1, 2)
            if action != 0 and not permitted:
                rewards[i] = -.05; info["illegal"][i] = True
            if permitted and action == 0:
                rewards[i] = -.01; info["unnecessary_wait"][i] = True
            if terminal:
                info["terminal"][i] = True
                info["correct"][i] = action == y[pos]
                rewards[i] = float(info["correct"][i])
            self.position[i] += 1
            self.episode_step[i] += 1
            if terminal or self.position[i] >= len(x):
                info["trial_completed"][i] = True
                info["timed_out"][i] = not terminal
                self.trial_count[i] += 1
                self.total_trials[i] += 1
                if self.task not in ("reversal", "updating") or self.trial_count[i] >= 20:
                    dones[i] = True
                    self.trial_count[i] = 0
                    self.episode_count[i] += 1
                    self.episode_step[i] = 0
                    self.rule[i] = self.generator.rng.choice((-1, 1))
                    self.switch_at[i] = self.generator.rng.choice(self.switch_positions)
                self.episodes[i] = self._new_trial(i)
                # Actual past feedback only; never teacher-forced current answer.
                self.episodes[i][0][0, 5] = float(info["correct"][i]) if terminal else 0.
                self.episodes[i][0][0, 6] = (-1 if action == 1 else 1) if terminal else 0.
                self.position[i] = 0
        return self.observe(), rewards, dones, info

    def state_dict(self):
        return {"task_version": TASK_VERSION, "identity": {"task": self.task, "seed": self.seed, "split": self.split, "n_envs": self.n_envs}, "generator": self.generator.state_dict(), "episodes": self.episodes, "position": self.position, "last_action": self.last_action, "trial_count": self.trial_count, "rule": self.rule, "switch_at": self.switch_at, "episode_count": self.episode_count, "total_trials": self.total_trials, "episode_step": self.episode_step}

    def load_state_dict(self, state):
        if state.get("task_version") != TASK_VERSION or state.get("identity") != {"task": self.task, "seed": self.seed, "split": self.split, "n_envs": self.n_envs}:
            raise ValueError("Environment checkpoint has a different generator or task/seed/split identity")
        self.generator.load_state_dict(state["generator"])
        for key in ("episodes", "position", "last_action", "trial_count", "rule", "switch_at", "episode_count", "total_trials", "episode_step"):
            setattr(self, key, state[key])
