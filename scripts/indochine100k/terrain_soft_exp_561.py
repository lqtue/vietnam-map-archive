"""Check before the pooled run: soft line field (colour difference from the local background) against two height-map
targets, on 5 sheets. Run from the main checkout root with sheet ids as arguments (scans from terrain_fit_561.py fetch)."""
import sys, json, math, numpy as np
sys.path.insert(0,'/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k')
import terrain_fit_561 as T, osm_check_561 as O, terrain_pick_561 as P
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from matplotlib.path import Path as MP
F=T.F; S=T.S; pad=T.SEARCH
def soft_field(rgb):
    x=rgb.astype(float)
    rb=x[...,0]-x[...,2]               # brown positive, blue negative
    bg=ndi.median_filter(rb[::2,::2],size=15); bg=np.kron(bg,np.ones((2,2)))[:rb.shape[0],:rb.shape[1]]
    d=rb-bg
    return ndi.gaussian_filter(np.clip(d,0,None),T.SIG_DENS)-ndi.gaussian_filter(np.clip(-d,0,None),T.SIG_DENS), ndi.gaussian_filter(np.abs(d),T.SIG_DENS)
def run(sid):
    d=json.load(open(T.S/f"{sid}.json")); M,_=O.fit(d)
    rgb=np.array(Image.open(T.CACHE/f"{sid}.png")); H3,W3=rgb.shape[:2]
    mpp=F*math.hypot(M[0,0],M[1,0])*math.cos(math.radians(d["wgs84"]["NW"][1]))
    q=np.array([d["corners"][c] for c in O.CORNERS])/F
    yy,xx=np.mgrid[0:H3,0:W3]
    inside=ndi.binary_erosion(MP(q).contains_points(np.c_[xx.ravel(),yy.ravel()]).reshape(H3,W3),iterations=25)
    signed,absf=soft_field(rgb); signed[~inside]=0; absf[~inside]=0
    ys,xs=np.mgrid[-pad:H3+pad,-pad:W3+pad]
    gx=M[0,0]*(xs*F+F/2)+M[0,1]*(ys*F+F/2)+M[0,2]; gy=M[1,0]*(xs*F+F/2)+M[1,1]*(ys*F+F/2)+M[1,2]
    lon=np.degrees(gx/O.R); lat=np.degrees(2*np.arctan(np.exp(gy/O.R))-np.pi/2)
    w,e,s_,n_=lon.min()-.01,lon.max()+.01,lat.min()-.01,lat.max()+.01
    z=P.dem(w,s_,e,n_).astype(float); z[z<-100]=np.nan; z=np.where(np.isnan(z),np.nanmean(z),z)
    r_i=(n_-lat)/(n_-s_)*(z.shape[0]-1); c_i=(lon-w)/(e-w)*(z.shape[1]-1)
    zr=ndi.map_coordinates(z,[r_i,c_i],order=1)
    dog=ndi.gaussian_filter(zr,T.SIG_FINE)-ndi.gaussian_filter(zr,T.SIG_COARSE)
    gy_,gx_=np.gradient(ndi.gaussian_filter(zr,2)); slope=ndi.gaussian_filter(np.hypot(gx_,gy_),T.SIG_DENS)
    def ncc(A,B):
        A0=A-A.mean(); nA=np.sqrt((A0**2).sum()); n=A.size; o=np.ones_like(A)
        sB=fftconvolve(B,o[::-1,::-1],"valid"); sB2=fftconvolve(B**2,o[::-1,::-1],"valid")
        return fftconvolve(B,A0[::-1,::-1],"valid")/(nA*np.sqrt(np.maximum(sB2-sB**2/n,1e-9)))
    out={}
    for nm,A,B in (("signed~dog",signed,dog),("abs~slope",absf,slope)):
        c=ncc(A,B); iy,ix=np.unravel_index(np.argmax(c),c.shape)
        out[nm]=(round((ix-pad)*mpp),round(-(iy-pad)*mpp),round(float(c.max()),3))
    return out
for sid in sys.argv[1:]:
    print(sid[:8],run(sid),flush=True)
