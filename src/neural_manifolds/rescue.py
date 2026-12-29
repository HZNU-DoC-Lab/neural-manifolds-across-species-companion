"""Response-only adapter fitting and inference on frozen networks."""
import numpy as np
from .interventions import ModularIntervention

def windows(batch,mem):
    step=batch.report.argmax(1)
    assert np.all(step>0)
    ev=batch.latent['evidence_steps']
    start=ev+2 if mem else np.maximum(1,ev//2)
    stop=np.maximum(start+1,step-2)
    assert np.all(start<step)
    if mem:
        assert np.all(stop<step) and all(not np.any(x[t:,0])for x,t in zip(batch.observations,stop))
    return step,start,stop
class Audit(ModularIntervention):
    def messages(self,t,a,b,*hist):
        import torch
        ma,mb=super().messages(t,a,b,*hist)
        mask=t>=self.start
        if self.stop is not None:mask&=t<self.stop
        for h,out in ((a,ma),(b,mb)):
            assert torch.equal(out[~mask],h[~mask]) and not torch.count_nonzero(out[mask])
        return ma,mb
def affine(x,y,orth=False):
    x=x.astype(float);y=y.astype(float)
    a=x.mean(0);b=y.mean(0);u=x-a;v=y-b
    if orth:
        left,_,right=np.linalg.svd(u.T@v,full_matrices=False)
        w=left@right
        assert np.max(np.abs(w.T@w-np.eye(len(w))))<1e-10
    else:w=np.linalg.solve(u.T@u+np.eye(x.shape[1]),u.T@v)
    return w,b-a@w
def apply(x,wb):return x@wb[0]+wb[1]
def first(batch):return np.arange(len(batch.targets)),batch.report.argmax(1)
def label(batch):return batch.targets[first(batch)]
def action(model,x):
    import torch
    return model.readout(torch.tensor(x,dtype=torch.float32)).detach().numpy()
def fit(model,batch,mem,seed):
    import torch
    step,start,stop=windows(batch,mem)
    x=torch.as_tensor(batch.observations)
    c=Audit('exchange',1,start)
    with torch.inference_mode():
        ha=model(x)[1].numpy()
        hb=model(x,intervention=c)[1].numpy()
    assert c.n_local_updates==x.shape[1]
    before=np.arange(x.shape[1])[None,:]<start[:,None]
    assert np.array_equal(ha[before],hb[before])
    z={'A':ha[first(batch)].astype(float),'B':hb[first(batch)].astype(float)}
    rng=np.random.default_rng(51002+seed);p=np.arange(len(x))
    while np.any(p==np.arange(len(x))):p=rng.permutation(len(x))
    weights={'sham_permutation':p,'fit_target':label(batch),'fit_ids':batch.latent['episode_id']}
    for arm,k in [('C','B'),('D','B'),('F','A')]:
        for method,y in [(1,z['A'][:,128:]),(2,np.eye(3)[label(batch)])]:
            w,b=affine(z[k][:,128:],y[p] if arm=='D' else y,method==1)
            weights[arm+str(method)+'_w']=w
            weights[arm+str(method)+'_b']=b
    probes={}
    for k in z:
        for module,slice_ in [('A',slice(0,128)),('B',slice(128,256))]:
            for key,y in [('choice',label(batch)==2)]+([('sample',batch.latent['stimulus_sign']>0)]if mem else []):
                probes[k,module,key]=affine(z[k][:,slice_],np.eye(2)[y.astype(int)])
    return weights,probes,dict(fit_steps=int(x.shape[1]),masked_pairs=int((np.arange(x.shape[1])[None,:]>=start[:,None]).sum()),permutation_fixed_points=0,
                               sham_label_agreement=float(np.mean(label(batch)[p]==label(batch))))
def respond(model,x,weights,arm):
    # Only one B vector per response. No trial labels, intact reference or module A.
    assert x.ndim==2 and x.shape[1]==128
    y=apply(x.astype(float),(weights[arm+'_w'],weights[arm+'_b']))
    return action(model,y) if arm.endswith('1') else y
