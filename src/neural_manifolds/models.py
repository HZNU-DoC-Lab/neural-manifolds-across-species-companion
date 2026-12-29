"""PyTorch architecture definitions. Importing this module requires PyTorch."""
from __future__ import annotations

import math
import torch
from torch import nn

from .tasks import FEATURES


class SequenceModel(nn.Module):
    def __init__(self, family: str, hidden_size: int = 256, rank: int = 8, memory_window: int | None = None):
        super().__init__()
        self.family, self.hidden_size, self.rank = family, hidden_size, rank
        self.memory_window = memory_window
        n_features = len(FEATURES)
        if family == "dense_rnn":
            self.core = nn.RNN(n_features, hidden_size, batch_first=True, nonlinearity="tanh")
        elif family == "gru":
            self.core = nn.GRU(n_features, hidden_size, batch_first=True)
        elif family == "lstm":
            self.core = nn.LSTM(n_features, hidden_size, batch_first=True)
        elif family == "lowrank_rnn":
            self.input = nn.Linear(n_features, hidden_size)
            self.left = nn.Parameter(torch.empty(hidden_size, rank))
            self.right = nn.Parameter(torch.empty(rank, hidden_size))
            nn.init.orthogonal_(self.left, gain=math.sqrt(1.1))
            nn.init.orthogonal_(self.right, gain=math.sqrt(1.1))
            self.bias = nn.Parameter(torch.zeros(hidden_size))
        elif family in ("symbolic_transformer", "visual_transformer"):
            self.hidden_size = 128
            if family == "symbolic_transformer":
                # Each observed variable is quantized with a fixed vocabulary;
                # field embeddings encode symbolic roles without target labels.
                self.symbol_embedding = nn.Embedding(n_features * 97, 128)
            else:
                self.patch_encoder = nn.Sequential(nn.Conv2d(1, 32, kernel_size=4, stride=4), nn.GELU(), nn.Flatten(), nn.Linear(32 * 4 * 4, 128))
            layer = nn.TransformerEncoderLayer(d_model=128, nhead=4, dim_feedforward=512, dropout=0., activation="gelu", batch_first=True, norm_first=True)
            self.core = nn.TransformerEncoder(layer, num_layers=4, enable_nested_tensor=False)
            self.position = nn.Embedding(1024, 128)
            self.norm = nn.LayerNorm(128)
        else:
            raise ValueError(f"Unsupported architecture {family!r}")
        self.readout = nn.Linear(self.hidden_size, 3)

    def forward(self, x, valid=None, state=None, return_layers=False):
        layers = {}
        if self.family in ("dense_rnn", "gru", "lstm"):
            if valid is not None:
                packed = nn.utils.rnn.pack_padded_sequence(x, valid.sum(1).cpu(), batch_first=True, enforce_sorted=False)
                packed_h, final = self.core(packed, state)
                h, _ = nn.utils.rnn.pad_packed_sequence(packed_h, batch_first=True, total_length=x.shape[1])
            else:
                h, final = self.core(x, state)
        elif self.family == "lowrank_rnn":
            h_t = x.new_zeros((len(x), self.hidden_size)) if state is None else state
            states = []
            # W_rec = left @ right, strictly rank <= rank, no hidden dense term.
            for t, xt in enumerate(x.unbind(1)):
                candidate = torch.tanh(self.input(xt) + (h_t @ self.right.T) @ self.left.T + self.bias)
                h_t = candidate if valid is None else torch.where(valid[:, t, None], candidate, h_t)
                states.append(h_t)
            h = torch.stack(states, 1)
            final = h_t
        else:
            if self.family == "symbolic_transformer":
                q = (x.clamp(-3, 3) * 16).round().long() + 48
                field = torch.arange(len(FEATURES), device=x.device) * 97
                embedded = self.symbol_embedding(q + field).sum(-2) / math.sqrt(len(FEATURES))
            else:
                embedded = self.patch_encoder(x.flatten(0, 1)).reshape(x.shape[0], x.shape[1], 128)
            length = embedded.shape[1]
            if length > self.position.num_embeddings:
                raise ValueError("Sequence exceeds frozen positional capacity (1024)")
            h = embedded + self.position(torch.arange(length, device=x.device))[None]
            indexes = torch.arange(length, device=x.device)
            causal = indexes[None] > indexes[:, None]
            if self.memory_window is not None:
                causal |= indexes[None] < indexes[:, None] - self.memory_window + 1
            for i, layer in enumerate(self.core.layers):
                h = layer(h, src_mask=causal, src_key_padding_mask=None if valid is None else ~valid)
                if return_layers:
                    layers[f"layer_{i + 1}"] = h
            h = self.norm(h)
            final = h[:, -1] if valid is None else h[torch.arange(len(h), device=h.device), valid.sum(1)-1]
        layers["final_hidden"] = h
        return self.readout(h), h, final, layers

    def recurrent_matrix(self):
        if self.family == "lowrank_rnn":
            return self.left @ self.right
        if self.family == "dense_rnn":
            return self.core.weight_hh_l0
        raise ValueError("A gated/transformer architecture has no single recurrence matrix")


class RecurrentPolicy(nn.Module):
    def __init__(self, family: str, hidden_size=256):
        super().__init__()
        self.family = family
        self.hidden_size = hidden_size
        cell = nn.GRUCell if family in ("rl_gru", "ppo_gru") else nn.RNNCell
        self.core = cell(len(FEATURES), hidden_size)
        self.policy = nn.Linear(hidden_size, 3)
        self.value = nn.Linear(hidden_size, 1)

    def step(self, x, state, reset=None):
        if reset is not None:
            state = state * (~reset).float()[:, None]
        state = self.core(x, state)
        return self.policy(state), self.value(state).squeeze(-1), state

    def rollout(self, observations, state, resets):
        logits, values, states = [], [], []
        for x, reset in zip(observations.unbind(0), resets.unbind(0)):
            p, v, state = self.step(x, state, reset)
            logits.append(p); values.append(v); states.append(state)
        return torch.stack(logits), torch.stack(values), state, torch.stack(states)


class ModularModel(nn.Module):
    """Two 128-unit modules with explicit local and cross operators.

    Input evidence enters A, contextual/report channels enter B; both operators
    receive trial boundary/feedback channels. Behavior is read out from B,
    making exchange potentially necessary, without assuming preservation.
    GRU cross interventions act on messages BEFORE gate evaluation.
    """
    intervention_site = "cross_messages_before_all_gru_gates"

    def __init__(self, family: str, module_size=128):
        super().__init__()
        self.family, self.module_size = family, module_size
        gates = 3 if family == "modular_gru" else 1
        width = gates * module_size
        self.input_a = nn.Linear(len(FEATURES), width)
        self.input_b = nn.Linear(len(FEATURES), width)
        self.local_a = nn.Linear(module_size, width)
        self.local_b = nn.Linear(module_size, width)
        self.cross_ab = nn.Linear(module_size, width, bias=False)  # B -> A
        self.cross_ba = nn.Linear(module_size, width, bias=False)  # A -> B
        self.readout = nn.Linear(module_size, 3)
        self.register_buffer("input_mask_a", torch.tensor([1., 1., 0., 0., 0., 1., 1., 1.]))
        self.register_buffer("input_mask_b", torch.tensor([0., 0., 1., 1., 1., 1., 1., 1.]))

    def _gru(self, h, local, cross_h, cross, inp):
        lr, lz, _ = local(h).chunk(3, -1)
        cr, cz, _ = cross(cross_h).chunk(3, -1)
        ir, iz, inn = inp.chunk(3, -1)
        r, z = torch.sigmoid(lr + cr + ir), torch.sigmoid(lz + cz + iz)
        # Each candidate receives its own reset-gated local state and the
        # transmitted state under the receiver's gate. Operators stay explicit.
        candidate = torch.tanh(torch.nn.functional.linear(r * h, local.weight[2*self.module_size:], local.bias[2*self.module_size:]) + torch.nn.functional.linear(r * cross_h, cross.weight[2*self.module_size:]) + inn)
        return (1 - z) * candidate + z * h

    def forward(self, x, valid=None, state=None, return_layers=False, intervention=None):
        a, b = (x.new_zeros((len(x), self.module_size)), x.new_zeros((len(x), self.module_size))) if state is None else state
        aa, bb = [], []
        history_a, history_b = [], []
        for t, xt in enumerate(x.unbind(1)):
            ma, mb = a, b
            if intervention is not None:
                ma, mb = intervention.messages(t, a, b, history_a, history_b)
            ia, ib = self.input_a(xt * self.input_mask_a), self.input_b(xt * self.input_mask_b)
            if self.family == "modular_gru":
                new_a = self._gru(a, self.local_a, mb, self.cross_ab, ia)
                new_b = self._gru(b, self.local_b, ma, self.cross_ba, ib)
            else:
                new_a = torch.tanh(self.local_a(a) + self.cross_ab(mb) + ia)
                new_b = torch.tanh(self.local_b(b) + self.cross_ba(ma) + ib)
            if valid is None:
                a, b = new_a, new_b
            else:
                a, b = torch.where(valid[:, t, None], new_a, a), torch.where(valid[:, t, None], new_b, b)
            if intervention is not None:
                a, b = intervention.states(t, a, b)
            aa.append(a); bb.append(b); history_a.append(a); history_b.append(b)
        ha, hb = torch.stack(aa, 1), torch.stack(bb, 1)
        hidden = torch.cat((ha, hb), -1)
        return self.readout(hb), hidden, (a, b), {"module_a": ha, "module_b": hb, "final_hidden": hidden}


def build_model(spec: dict):
    family = spec["family"]
    if family == "v11_causal_tcn":
        from .tcn import Causal
        return Causal()
    if family in ("rl_rnn", "rl_gru", "ppo_rnn", "ppo_gru"):
        return RecurrentPolicy(family, spec.get("hidden_size", 256))
    if family in ("modular_rnn", "modular_gru"):
        return ModularModel(family, spec.get("module_size", 128))
    memory_window = spec.get("memory_window")
    budget = spec.get("memory_budget_elements")
    if budget is not None:
        if family in ("symbolic_transformer", "visual_transformer"):
            # Four layers x key/value x width128: cached scalar values per
            # historical token. Current-step temporaries are excluded for both
            # architectures. This is an equal ceiling, with actual use logged.
            past = int(budget)//(4*2*128)
            if past < 1:
                raise ValueError("128-wide four-layer transformer needs >=1024 cached scalars for one past token; use a common >=1024-state budget or explicit width sensitivity")
            memory_window = past+1
        else:
            needed = int(spec.get("hidden_size", 256))*(2 if family == "lstm" else 1)
            if needed > int(budget):
                raise ValueError("Recurrent state exceeds the prespecified common memory budget")
    return SequenceModel(family, spec.get("hidden_size", 256), spec.get("rank", spec.get("recurrent_rank", 8)), memory_window)
