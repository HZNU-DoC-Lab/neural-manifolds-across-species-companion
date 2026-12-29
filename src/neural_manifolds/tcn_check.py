"""Two-step engineering test adapted from the original TCN prefix and resume check."""
from pathlib import Path
from tempfile import TemporaryDirectory
import tempfile
import torch
import numpy as np

from . import training as tr, models as nm
from .tcn import spec4, OPERATIONS as ops, Causal


def check(f):
    torch.set_num_threads(1)
    net=nm.build_model(spec4("maintenance", 17111))
    assert isinstance(net, Causal)
    x=torch.randn(3,99,len(nm.FEATURES));z=x.clone();z[:,55:]+=3.
    assert torch.equal(net(x)[0][:,:55],net(z)[0][:,:55])
    for op in ops:
        g=tr.TaskGenerator(op,1000,'validation','cued',stream=999).sample(32)
        assert g.observations.shape[1]<=1023
    spec=dict(spec4('maintenance',17111),validation_every=1,max_updates=2,validation_episodes=16,batch_size=4)
    with tempfile.TemporaryDirectory(dir=f)as d:
        d=Path(d);tr._supervised(spec,d,None,torch)
        a=tr._load(d/'checkpoint.pt',torch)
        od=d/'resume';od.mkdir()
        orig=tr._save
        class Pause(Exception):pass
        def stop(path,obj,torch):
            orig(path,obj,torch)
            if path.name=='checkpoint.pt' and obj['update']==1:raise Pause()
        tr._save=stop
        try:tr._supervised(spec,od,None,torch)
        except Pause:pass
        finally:tr._save=orig
        assert tr._load(od/'checkpoint.pt',torch)['update']==1
        tr._supervised(spec,od,None,torch)
        b=tr._load(od/'checkpoint.pt',torch)
        assert a['history']==b['history']and all(torch.equal(v,b['model'][k])for k,v in a['model'].items())

        for name in ('early_states.npz', 'final_states.npz', 'untrained_states.npz'):
            with np.load(d / name) as full, np.load(od / name) as resumed:
                assert full.files == resumed.files
                for key in full.files:
                    np.testing.assert_array_equal(full[key], resumed[key])
        try:
            tr.validate_checkpoint_identity(b, dict(spec, seed=17112))
        except ValueError:
            pass
        else:
            raise AssertionError("Mismatched seed accepted")
    print("Prefix, five probe streams, checkpoint identity and exact 1-to-2 resume passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    with TemporaryDirectory() as folder:
        check(Path(folder))
