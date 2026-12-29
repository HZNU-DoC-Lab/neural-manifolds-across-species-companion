"""Causal model and parameter specification used for the learning curves."""
import torch
from torch import nn
from . import models as nm

class Causal(nn.Module):
    def __init__(self):
        super().__init__()
        self.up=nn.Linear(len(nm.FEATURES),32)
        self.conv=nn.ModuleList([nn.Linear(96,32)for _ in range(9)])
        self.read=nn.Linear(32,3)
    def forward(self,x,valid=None,return_layers=False):
        h=self.up(x)
        for i,w in enumerate(self.conv):
            lag=1<<i
            def shift(k):
                if k>=h.shape[1]:return torch.zeros_like(h)
                return nn.functional.pad(h[:,:-k],(0,0,k,0))
            h=torch.tanh(h+w(torch.cat([h,shift(lag),shift(lag*2)],2)))
        return self.read(h),h,None,{}
def spec4(op,j):
    return dict(family='v11_causal_tcn',arm='supervised',task=op,seed=j,hidden_size=32,device='cpu',learning_rate=3e-4,weight_decay=.01,batch_size=128,max_updates=100000,probe_episodes=32,validation_every=1000,validation_episodes=1024,variant='cued',kernels=3,dilation=[2**i for i in range(9)])

OPERATIONS = ('action_selection', 'maintenance', 'discrimination', 'accumulation', 'updating')


def fit(operation, seed, output):
    """One original CPU configuration. Use only a trusted local run directory."""
    from . import training
    if operation not in OPERATIONS or seed not in range(1000, 1010):
        raise ValueError("Operation or seed outside the development panel")
    spec = spec4(operation, seed)
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()) and not (output / "checkpoint.pt").is_file():
        raise ValueError("Nonempty directory without a checkpoint")
    torch.set_num_threads(1)
    training._supervised(spec, output, None, torch)
    record = training._load(output / "checkpoint.pt", torch)
    training.validate_checkpoint_identity(record, spec)
    if record["update"] != 100000 or record["episodes_seen"] != 12800000:
        raise RuntimeError("Incomplete endpoint")
    import json
    card = output / "model_cards.json"
    metadata = json.loads(card.read_text(encoding="utf8"))
    metadata.update(input_memory="causal convolution up to 1023 time points; full valid sequence",
                    equal_memory_budget_comparison=None)
    training._write_json(card, metadata)


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    cli = argparse.ArgumentParser(description=fit.__doc__)
    cli.add_argument("operation", choices=OPERATIONS)
    cli.add_argument("seed", type=int, choices=range(1000, 1010))
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    fit(args.operation, args.seed, args.output)
