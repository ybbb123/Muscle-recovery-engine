"""Independent checks. No model selection or pooling across exercises."""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import curve_fit
from benchmark import cohorts, change, conditional, report, curve


def ablate(y, auxiliary, label):
    # Compare magnitude of transfer against a control leg or a soreness rating.
    # Earlier probe only, forecast the 72h measurement.
    rows = []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        train = y[keep]
        delta = np.diff(train, axis=1).ravel()
        row = {"frozen": (train[:,1].mean(), train[:,1].std(ddof=1)),
               "offset": (y[i,0] + delta.mean(), delta.std(ddof=1)),
               "medianStep": (y[i,0] + np.median(delta), delta.std(ddof=1))}
        for key, x in auxiliary.items():
            row[key] = conditional(np.c_[x[keep],train[:,1]], x[i])
        rows.append(row)
    report(label,y[:,1:],rows,"offset")


def group():
    # Pareja-Blanco et al., Table 3, V1-load. Arm order 60/20,60/40,80/20,80/40.
    t = np.array([0., 6., 24., 48.])
    y = np.array([[81.,93.1,92.2,95.5], [67.4,95.6,92.6,93.],
                  [78.7,95.9,95.9,100.8], [77.2,93.2,89.2,95.9]]) - 100
    def model(t, a, tau):
        return -a*np.exp(-t/tau)
    for row in y:
        p, _ = curve_fit(model,t,row,p0=(-row[0],10),bounds=([0,.01],[100,200]))
        print("A tau rmse", np.round([*p,np.sqrt(np.mean((model(t,*p)-row)**2))],2))
    for size in (1,2):
        pred = [curve(t,np.delete(y,i,axis=0).mean(0),size) for i in range(4)]
        print("held protocol", size, np.mean(abs(pred-y)).round(3))
    print("held protocol mean",np.mean(abs((y.sum(0)-y)/3-y)).round(3))
    # Refalo Table 3 pooled change m/s, rows 3-RIR,1-RIR,FAIL.
    v = np.array([[-.05,.01,.01],[-.09,-.02,-.01],[-.15,-.02,0.]])
    print("FAIL minus 3-RIR",v[-1]-v[0])


def diagnostics(studies):
    for k,(t,x,_) in studies.items():
        y = change(x)
        print(k, "mean", y.mean(0).round(2), "SD",y.std(0,ddof=1).round(2),
              "worsened", (np.diff(y)<0).sum(), "/", np.diff(y).size)
    a,b = (change(studies[k][1]) for k in ("H1","H2"))
    d = b-a
    print("paired B2-B1",d.mean(0).round(2), "SD",d.std(0,ddof=1).round(2))
    # Same baseline measurement error in all ratios induces serial dependence
    # even with independent post-test values. Deliberately synthetic, arbitrary units.
    rng = np.random.default_rng(13)
    noise = rng.normal(0,5,(100000,3))
    z = noise + np.array([100,70,80])
    print("synthetic raw vs ratio correlation",np.corrcoef(z[:,1:].T)[0,1].round(3),
          np.corrcoef(change(z).T)[0,1].round(3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    studies = cohorts(Path(sys.argv[1]))
    if len(sys.argv) == 2:
        group()
        diagnostics(studies)
    else:
        for k in ("M","W"):
            t,x,p = studies[k]
            j = t.index(48)
            y = change(x)[:, j:j+2]
            aux = {"own": y[:,:1], "pain": p[:,j:j+1],
                   "both": np.c_[y[:,0],p[:,j]]}
            if k == "M":
                c = change(studies["control"][1])[:,0]
                aux.update(other=c[:,None], paired=np.c_[y[:,0],c])
            # Absolute level model includes raw baseline and raw 48h test.
            rows = []
            for i in range(len(y)):
                keep = np.arange(len(y)) != i
                mu,sd = conditional(x[keep][:,[0,j+1,j+2]], x[i,[0,j+1]])
                rows.append((100*(mu/x[i,0]-1), 100*sd/x[i,0]))
            ablate(y,aux,k)
            print("#", k, "raw-level MAE", round(np.mean(abs(np.array(rows)[:,0]-y[:,1])),3))
