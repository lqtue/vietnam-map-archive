#!/usr/bin/env python3
"""How the whole Vientiane sheet's drawing sits against the (W) sheet over their shared ground: water patches matched
on the common grid (3 km patches). Run from the main checkout root after `new12_561.py place`. Writes
work/indochine-100k/new12-spread.json. A comparison of two sheets, not a check against the ground."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.signal import fftconvolve
W=Path("/Users/airm1/Work/Projects/vma-indochine/work/indochine-100k"); D=Path("work/indochine-100k/new12-561")
T=json.load(open(W/"new12-trial.json"))["sheets"]
A=next(t for t in T if t["name"]=="Vientiane Ban Keun"); B=next(t for t in T if t["name"]=="Vientiane Ban Keun (W)")
M=15.0                                                      # metres per pixel on the common grid
x0,x1=max(A["frame_km"][0],B["frame_km"][0]),min(A["frame_km"][1],B["frame_km"][1])
y0,y1=max(A["frame_km"][2],B["frame_km"][2]),min(A["frame_km"][3],B["frame_km"][3])
nx,ny=int((x1-x0)*1000/M),int((y1-y0)*1000/M)
X,Y=np.meshgrid(x0+(np.arange(nx)+.5)*M/1000, y1-(np.arange(ny)+.5)*M/1000)
def sample(t):
    fx0,fx1,fy0,fy1=t["frame_km"]
    P=np.array([t["corners"][c] for c in ("NW","NE","SE","SW")],float)
    K=np.array([[fx0,fy1],[fx1,fy1],[fx1,fy0],[fx0,fy0]],float)
    Mi=np.linalg.lstsq(np.c_[K,np.ones(4)],P,rcond=None)[0]          # grid km -> full scan px
    q=np.c_[X.ravel(),Y.ravel(),np.ones(X.size)]@Mi/2                # half-size picture
    im=np.asarray(Image.open(D/f"{t['sheet']}.jpg").convert("RGB"),float)
    return np.stack([map_coordinates(im[...,i],[q[:,1],q[:,0]],order=1,cval=255).reshape(ny,nx) for i in range(3)],-1)
def water(rgb):                                              # blue ink: bluer than red
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    return gaussian_filter(((b-r>8)&(r<200)).astype(float),4)
a,b=water(sample(A)),water(sample(B))
S,R=200,80                                                  # patch 3 km, search +-1.2 km
rows=[]
for cy in range(R+S//2, ny-R-S//2, S):
    for cx in range(R+S//2, nx-R-S//2, S//2):
        tpl=b[cy-S//2:cy+S//2, cx-S//2:cx+S//2]
        if tpl.mean()<0.04: continue
        win=a[cy-S//2-R:cy+S//2+R, cx-S//2-R:cx+S//2+R]
        t=tpl-tpl.mean(); n=t.size
        num=fftconvolve(win,t[::-1,::-1],mode="valid")
        s1=fftconvolve(win,np.ones_like(t),mode="valid"); s2=fftconvolve(win**2,np.ones_like(t),mode="valid")
        den=np.sqrt(np.maximum(s2-s1**2/n,1e-9)*(t**2).sum())
        c=num/den; j,i=np.unravel_index(np.argmax(c),c.shape)
        if c[j,i]<0.35 or j in (0,c.shape[0]-1) or i in (0,c.shape[1]-1): continue
        # offset of the whole sheet's drawing from the (W) sheet's: east, north metres
        rows.append((x0+cx*M/1000, y1-cy*M/1000, (i-R)*M, -(j-R)*M, float(c[j,i])))
print("overlap",round(x1-x0,1),"x",round(y1-y0,1),"km | patches matched",len(rows))
print("  grid x    grid y   east m  north m  match")
for r in sorted(rows,key=lambda r:(-r[1],r[0])): print(f"  {r[0]:7.1f} {r[1]:8.1f}  {r[2]:6.0f}  {r[3]:6.0f}   {r[4]:.2f}")
(W/"new12-spread.json").write_text(json.dumps(rows))
r=np.array(rows); x,y=r[:,0],r[:,1]
for name,m in (("north",y>=1126),("middle",(y<1126)&(y>1110)),("river west of town",(abs(y-1099.3)<1)&(x<352)),
               ("river near town",(abs(y-1099.3)<1)&(x>=352)),("south bend",y<1095),("all",y>0)):
    e,n=np.median(r[m,2]),np.median(r[m,3]); print(f"{name:20s} patches {m.sum():2d}  east {e:5.0f}  north {n:5.0f}  size {np.hypot(e,n):4.0f} m")
sh=np.median(r[:,2:4],axis=0); left=np.hypot(*(r[:,2:4]-sh).T)
print("after the best single shift",np.round(sh),"left: median",round(np.median(left)),"90th",round(np.percentile(left,90)),"m")
