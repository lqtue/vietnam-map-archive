import json, sys, numpy as np
from PIL import Image
sys.path.insert(0,'scripts/indochine100k'); import corner_audit_325 as C
D='work/indochine-100k/corner-audit-325/'
sp=json.load(open(D+'split-v2.json')); live=C.load_live()
def load(sid,c):
    x0,y0=json.load(open(f"{D}crops/{sid}_{c}.json"))
    g=np.asarray(Image.open(f"{D}crops/{sid}_{c}.png").convert('L'),float)
    return 255-g, x0, y0
def axis_data(dark, c, axis, guess):
    """profiles across rows for strips along the line. guess = (gx, gy) window coords of a starting corner."""
    sx,sy=C.INWARD[c]
    if axis=='h': along,a_in,Dm,s_out=guess[0],sx,dark,-sy
    else: along,a_in,Dm,s_out=guess[1],sy,dark.T,-sx
    ts=[int(along+a_in*k) for k in range(40,281,8)]; ts=[t for t in ts if 4<=t<596]
    P=np.array([Dm[:,t-4:t+4].mean(1) for t in ts])     # (strips, rows)
    return P, s_out
def peaks(v, min_h):
    base=np.median(v); out=[]
    for i in range(2,len(v)-2):
        if v[i]==v[i-2:i+3].max() and v[i]-base>=min_h: out.append(i)
    return out
def find_axis(dark,c,axis,guess,prm):
    P,s_out=axis_data(dark,c,axis,guess)
    if len(P)<12: return None,'clipped'
    agg=np.median(P,0); sd=P.std(0)
    # band rows: high variation along the line (bars) and dark on average
    bandness=sd*(agg>np.median(agg)+prm['BAND_DARK'])
    # smooth
    k=np.ones(5)/5; bsm=np.convolve(bandness,k,'same')
    if bsm.max()<prm['BAND_MIN']: return None,'no band'
    # band candidates: local maxima of bsm above BAND_MIN; take the innermost one (nearest the map side)
    cands=[i for i in peaks(bsm,0) if bsm[i]>=prm['BAND_MIN']]
    if not cands: return None,'no band'
    g0 = guess[1] if axis=='h' else guess[0]
    # inward direction in row index = -s_out
    inward=-s_out
    # the band nearest the guess
    b=min(cands,key=lambda i: abs(i-g0))
    # map edge: first line peak inward of the band, within GAP_MIN..GAP_MAX px of the band centre
    lines=peaks(agg,prm['LINE_MIN'])
    inner=[i for i in lines if prm['GAP_MIN']<= (i-b)*inward <= prm['GAP_MAX']]
    if not inner: return None,'no line inside the band'
    e=min(inner,key=lambda i:(i-b)*inward)
    # line centre: darkness-weighted mean within +-2
    w=agg[e-2:e+3]-np.median(agg); w=np.clip(w,0,None)
    pos=e-2+float((w*np.arange(5)).sum()/w.sum()) if w.sum()>0 else float(e)
    return pos, 'ok'
PRM=dict(BAND_DARK=5, BAND_MIN=12, LINE_MIN=10, GAP_MIN=6, GAP_MAX=70)
def find(sid,c,prm=PRM):
    dark,x0,y0=load(sid,c)
    guess=(300,300)   # window centre (the window is centred on the starting corner)
    y,wy=find_axis(dark,c,'h',guess,prm); x,wx=find_axis(dark,c,'v',guess,prm)
    if y is None or x is None: return None, (wy if y is None else '')+' '+(wx if x is None else '')
    return (x0+x, y0+y), 'ok'
if __name__=='__main__':
    from collections import Counter
    which=sys.argv[1] if len(sys.argv)>1 else 'dev'
    E=[]; why=Counter(); n=0
    for sid in sp[which]:
        for c in C.CORNERS:
            try: r,w=find(sid,c)
            except FileNotFoundError: continue
            n+=1
            if r is None: why[w.strip()]+=1; continue
            X,Y=live[sid]['corners'][c]; E.append(np.hypot(r[0]-X,r[1]-Y))
    E=np.array(E); print(which,'corners',n,'answered',len(E),f'{len(E)/n:.0%}','median',round(np.median(E),1),'p90',round(np.percentile(E,90),1),'>12px',int((E>12).sum()),f'({(E>12).mean():.1%})'); print(why.most_common(6))

PRM2=dict(SEARCH=60, LINE_MIN=8, M_FROM=6, M_TO=58, M_SD=4.0, B_FROM=61, B_TO=82, B_SD=8.0, B_RUN=4)
def find_axis2(dark,c,axis,guess,prm=PRM2):
    P,s_out=axis_data(dark,c,axis,guess)
    if len(P)<12: return None,'clipped'
    agg=np.median(P,0); sd=P.std(0); base=np.median(agg)
    g0=int(round(guess[1] if axis=='h' else guess[0]))
    def at(a,o):
        r=e+s_out*o
        return a[r] if 0<=r<600 else np.nan
    best=[]
    for e in range(g0-prm['SEARCH'], g0+prm['SEARCH']+1):
        if not (2<=e<598): continue
        if not (agg[e]==agg[max(0,e-2):e+3].max() and agg[e]-base>=prm['LINE_MIN']): continue
        so=[at(sd,o) for o in range(prm['M_FROM'],prm['B_TO']+prm['B_RUN']+1)]
        if np.any(np.isnan(so)): continue
        st=None
        for i in range(len(so)-prm['B_RUN']+1):
            if all(v>prm['B_SD'] for v in so[i:i+prm['B_RUN']]): st=i+prm['M_FROM']; break
        if st is None or not (prm['B_FROM']<=st<=prm['B_TO']): continue
        if np.median(so[:st-prm['M_FROM']-2])>prm['M_SD']: continue
        best.append((agg[e]-base, e))
    if not best: return None,'no frame pattern'
    if len(best)>1:
        best.sort(reverse=True)
        if abs(best[0][1]-best[1][1])>3 and best[1][0]>0.7*best[0][0]: return None,'two lines fit'
    e=best[0][1]
    w=np.clip(agg[e-2:e+3]-base,0,None)
    return (e-2+float((w*np.arange(5)).sum()/w.sum()) if w.sum()>0 else float(e)), 'ok'
FA=None
def find2(sid,c,prm=PRM2):
    dark,x0,y0=load(sid,c); fa=FA or find_axis2
    y,wy=fa(dark,c,'h',(300,300),prm); x,wx=fa(dark,c,'v',(300,300),prm)
    if y is None or x is None: return None, ('h:'+wy if y is None else '')+' '+('v:'+wx if x is None else '')
    return (x0+x, y0+y), 'ok'
def score(which, fn=None, prm=PRM2, verbose=True):
    from collections import Counter
    E=[]; why=Counter(); n=0; per=[]
    for sid in sp[which]:
        for c in C.CORNERS:
            try: r,w=find2(sid,c,prm)
            except FileNotFoundError: continue
            n+=1
            if r is None: why[w.strip()]+=1; per.append((sid,c,None)); continue
            X,Y=live[sid]['corners'][c]; d=float(np.hypot(r[0]-X,r[1]-Y)); E.append(d); per.append((sid,c,d))
    E=np.array(E)
    if verbose: print(which,'corners',n,'answered',len(E),f'{len(E)/n:.0%}','median',round(float(np.median(E)),1),'p90',round(float(np.percentile(E,90)),1),'>12px',int((E>12).sum()),f'({(E>12).mean():.1%})', why.most_common(5))
    return per


PRM3=dict(SEARCH=60, LINE_MIN=8, E_FROM=22, E_TO=62, E_MAX=8.0, E_SD=5.0, B_FROM=64, B_TO=92, B_SD=8.0, B_DARK=10.0)
def find_axis3(dark,c,axis,guess,prm=PRM3):
    P,s_out=axis_data(dark,c,axis,guess)
    if len(P)<12: return None,'clipped'
    agg=np.median(P,0); sd=P.std(0)
    g0=int(round(guess[1] if axis=='h' else guess[0]))
    ok=[]
    for e in range(g0-prm['SEARCH'], g0+prm['SEARCH']+1):
        if not (2<=e<598) or agg[e]!=agg[e-2:e+3].max(): continue
        rr=lambda a,b: [e+s_out*o for o in range(a,b)]
        R1=rr(prm['E_FROM'],prm['E_TO']); R2=rr(prm['B_FROM'],prm['B_TO'])
        if min(R1+R2)<0 or max(R1+R2)>599: continue
        paper=np.median(agg[R1])
        if agg[e]-paper<prm['LINE_MIN']: continue
        if np.percentile(agg[R1],90)-paper>prm['E_MAX'] or np.median(sd[R1])>prm['E_SD']: continue
        if np.max(sd[R2])<prm['B_SD'] or np.max(agg[R2])-paper<prm['B_DARK']: continue
        ok.append((agg[e]-paper,e))
    if not ok: return None,'no frame pattern'
    # several candidates: the frame lines next to each other; the map edge is the one with the empty margin outward -> innermost
    inward=-s_out
    e=min(ok,key=lambda t:t[1]*inward)[1]
    base=np.median(agg[[e+s_out*o for o in range(prm['E_FROM'],prm['E_TO'])]])
    w=np.clip(agg[e-2:e+3]-base,0,None)
    return (e-2+float((w*np.arange(5)).sum()/w.sum()) if w.sum()>0 else float(e)), 'ok'
