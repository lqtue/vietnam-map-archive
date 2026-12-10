import json,math,sys,numpy as np
sys.path.insert(0,'scripts/indochine100k')
W='work/indochine-100k/'
def shape(c):
    nw,ne,se,sw=[np.array(c[k],float) for k in('NW','NE','SE','SW')]
    vec=lambda a,b:b-a; ang=lambda v:math.degrees(math.atan2(v[1],v[0]))
    top,bot=vec(nw,ne),vec(sw,se); l,r=vec(nw,sw),vec(ne,se)
    return dict(skewpx=np.linalg.norm((nw+se-ne-sw)/2), tilt_tb=ang(bot)-ang(top), tilt_lr=ang(r)-ang(l),
      square=((ang(l)+ang(r))-(ang(top)+ang(bot)))/2-90, dW=np.linalg.norm(bot)-np.linalg.norm(top), dH=np.linalg.norm(r)-np.linalg.norm(l))
def rep(name,S):
    print('##',name,'sheets',len(S))
    for k in ('square','tilt_tb','tilt_lr','dW','dH','skewpx'):
        v=np.array([s[k] for s in S]); print(f"  {k:8s} signed median {np.median(v):7.3f} | abs median {np.median(abs(v)):6.3f} p90 {np.quantile(abs(v),.9):6.3f} max {abs(v).max():6.2f}")
h=json.load(open(W+'corners-hand-561.json')); ref=json.load(open(W+'corners-refined-all-561.json'))
hand=[k for k in h if any(math.dist(h[k][c],ref[k][c]['px'])>1e-6 for c in h[k])] 
rep('2nd ed, all (refined+hand)',[shape(v) for v in h.values()]); rep('2nd ed, sheets with a hand corner',[shape(h[k]) for k in hand])
L=json.load(open(W+'first-325/live-after-write-2026-12-07.json'))
run=json.load(open(W+'side-strips-325/run.json')); by={}
for r in run:
    if r['ok']: by.setdefault(r['sid'],{})[r['c']]=r['new']
rep('1st ed, side finder, 4 corners',[shape(v) for v in by.values() if len(v)==4])
it=json.load(open(W+'corner-audit-325/yn-union/items.json')); it=it['items'] if isinstance(it,dict) else it
A=json.load(open(W+'corner-audit-325/yn-union/answers.json')); tc={}
for i,x in enumerate(it):
    a=A.get(str(i)); 
    if x['plant'] or not a: continue
    if a['answer']=='y': tc.setdefault(x['sheet'],{})[x['corner']]=x['shown_full']
    elif a['answer']=='n' and 'x' in a: tc.setdefault(x['sheet'],{})[x['corner']]=[a['x']+x['x0'],a['y']+x['y0']]
rep('1st ed, Tue corners, 4 per sheet',[shape(v) for v in tc.values() if len(v)==4] or [shape(next(iter(h.values())))])
# bow along sides, 1st ed
import side_finder_325 as SF
picks=json.load(open(W+'corner-v2-dev/picks.json')); bows=[];dev=[];per={}
for sid,p in picks.items():
    for side in('top','right','bottom','left'):
        q=p[side]
        if not q['ok']: continue
        s_in={'top':1,'left':1,'bottom':-1,'right':-1}[side]; pts=[]
        for pc in SF.load_pieces(sid,side):
            try: ls,_=SF.piece_lines(pc,q['a'],q['b'],s_in)
            except Exception as e: continue
            c=[]
            for l in ls:
                t=l['t']; pos=l['pos']; c.append((abs(pos-(q['a']+q['b']*t)),t,pos))
            if c and min(c)[0]<8: pts.append(min(c)[1:])
        pts=np.array(sorted(pts))
        if len(pts)<5: continue
        t,y=pts.T; span=t[-1]-t[0]
        if span<3000: continue
        u=(t-t[0])/span*2-1; co=np.polyfit(u,y,2); r=y-np.polyval(np.polyfit(u,y,1),u)
        out=-1 if side in('top','left') else 1
        bows.append((side,-co[0]*out)); dev.append(np.ptp(r))
print('bow sides',len(bows),'peak-to-peak from straight: median %.1f p90 %.1f max %.1f px'%(np.median(dev),np.quantile(dev,.9),max(dev)))
for s in('top','right','bottom','left'):
    b=np.array([x for k,x in bows if k==s]); print('  ',s,len(b),'signed bow (+ = outward) median %.2f, share outward %.2f'%(np.median(b),(b>0).mean()))
