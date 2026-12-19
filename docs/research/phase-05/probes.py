"""Synthetic numerical, replay and timing checks. Optional upstream NumPy probe."""
from hashlib import sha256
from math import exp
from pathlib import Path
from statistics import median
import sys
from timeit import repeat
import numpy as np
from benchmark import conditional


def myo(path):
    # Reviewed subset of upstream file, never fetch or execute an unpinned module.
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != "7b7453e8babea9bb0929e2c36048f4b8d5990a51077d20b5f7f1ccdf3b14d1bd":
        raise ValueError("Inspect revision first")
    code = raw.decode().splitlines()
    env = {"np": np}
    exec("from __future__ import annotations\n" + "\n".join(code[110:320]), env)
    params = dict(F=.00970, R=.00091, r=15, tauact=.01, taudeact=.04)
    step = env["three_cc_r_step"]
    def run(n, duration=.02):
        a,f = np.zeros(3),np.zeros(3)
        for _ in range(n):
            a,r,f = step(np,a,f,np.array([.1,.5,1.]),dt=duration/n,**params)
            np.testing.assert_allclose(a+r+f, 1)
            assert np.min([a,r,f]) >= 0
        return a,f
    print("max active difference at 20ms",abs(run(1)[0]-run(200)[0]).max())
    a,f = run(1,60)
    print("60s fatigue",f)
    print("after 1h rest",step(np,a,f,np.zeros(3),dt=3600,**params)[2])


def event_probe():
    # Multiple hypothetical decay scales, independent features.
    taus = (6., 24., 72., 168.)
    events = [(i*.4, (i%7)/7) for i in range(10000)]
    def propagate(state, hour, dose):
        t, h = state
        if hour < t:
            raise ValueError("replay required")
        return hour, tuple(v*exp(-(hour-t)/tau)+dose for tau,v in zip(taus,h))
    def replay(seq, state=(0.,(0.,)*4)):
        for hour,dose in seq:
            state = propagate(state,hour,dose)
        return state
    last = replay(events)
    direct = [sum(d*exp(-(last[0]-t)/tau) for t,d in events) for tau in taus]
    np.testing.assert_allclose(last[1],direct,rtol=1e-12)
    fixed = [*events[:-2], (events[-2][0],2.), events[-1]]
    assert replay(fixed[-2:],replay(events[:-2])) == replay(fixed)
    assert last != replay(fixed)
    t = last[0]
    assert propagate(last,t+48,0)[1][0] < propagate(last,t+24,0)[1][0]
    def branches():
        return [propagate(propagate(last,t+1,i/100),t+24,0) for i in range(100)]
    assert branches()[0] == propagate(propagate(last,t+1,0),t+24,0)
    assert last == replay(events)
    # Same-time dose and test need an explicit sequence.
    assert propagate(last,t,1) != last
    train = np.random.default_rng(4).normal(size=(30,4))
    h = np.zeros(3)
    p = conditional(train,h)
    np.testing.assert_allclose(p,conditional(train*[1,10,1,1],h))
    for name,fn,n in (("replay",lambda:replay(events),5),
                      ("100 branches",branches,100),
                      ("conditional incl. covariance",lambda:conditional(train,h),100)):
        print(name,round(median(repeat(fn,number=n,repeat=7))*1e6/n,2),"us")
    # In an Euler count, a one-day pulse sampled at 1/16 week may hit 2 or 3 times.
    for start in [1.,1.01]:
        t = np.arange(0,2,1/16)
        print("rectangular area ratio",((t>=start)&(t<start+1/7)).sum()*7/16)


if __name__ == "__main__":
    event_probe()
    if len(sys.argv)>1:
        myo(sys.argv[1])
