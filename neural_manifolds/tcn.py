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
