"""Exploratory: look for a frame line just inside or outside each stored side (one-line errors of the corner
finder). Needs the 1/3-scan pictures. Run from the main checkout root. Writes work/indochine-100k/frame-check-561.json
in the worktree: per sheet and side, share of dark samples on the stored line and the strongest line 13-29 px
(full scan) inward and outward. Flags are for a person to view, not a verdict."""
import sys,json,collections
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, uniform_filter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import serve_trial_561 as S, grid_trial_561 as R
SIDES=(('N','NW','NE'),('E','NE','SE'),('S','SE','SW'),('W','SW','NW'))
def profile(im,bg,a,b,centre):
    """share of dark samples along the side, at offsets inward from the stored line (1/3-scan px)"""
    d=b-a; n=np.array([-d[1],d[0]])/np.linalg.norm(d)
    if np.dot(centre-a,n)<0: n=-n
    t=np.linspace(.03,.97,600)[:,None]; base=a+t*d; off=np.arange(-12,12.01,.5)
    P=base[None]+off[:,None,None]*n
    v=map_coordinates(im,[P[...,1],P[...,0]],order=1,mode='nearest'); g=map_coordinates(bg,[P[...,1],P[...,0]],order=1,mode='nearest')
    return off,(v<g-18).mean(1)
res={}
for sid,t in S.SHEETS.items():
    src=S.source(sid)
    if not src or src[1]!=3.0: continue
    im=np.asarray(Image.open(src[0]).convert('L'),float); bg=uniform_filter(im,25)
    q={k:np.array(v,float)/3 for k,v in R.G.sheet(sid)['corners'].items()}; centre=sum(q.values())/4
    out={}
    for side,i,j in SIDES:
        off,p=profile(im,bg,q[i],q[j],centre)
        peaks=[(float(off[k]),float(p[k])) for k in range(1,len(off)-1) if p[k]>=p[k-1] and p[k]>=p[k+1] and p[k]>.35]
        here=max([v for o,v in peaks if abs(o)<=2] or [0])
        inner=max([(v,o) for o,v in peaks if 4.5<=o<=9.5] or [(0,0)])
        outer=max([(v,o) for o,v in peaks if -9.5<=o<=-4.5] or [(0,0)])
        out[side]={'here':round(here,2),'inner':[round(inner[0],2),inner[1]*3],'outer':[round(outer[0],2),outer[1]*3]}
    res[sid]=out
json.dump(res,open(R.W/'frame-check-561.json','w'))
print('sheets with a 1/3 picture:',len(res))
flag=[(S.SHEETS[s]['name'],k,v) for s,o in res.items() for k,v in o.items() if v['inner'][0]>.45 or v['here']<.25]
print('sides to view:',len(flag),'on',len({f[0] for f in flag}),'sheets')
for f in flag: print(' ',*f)
