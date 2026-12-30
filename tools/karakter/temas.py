"""Bedenin yere ve ekipmana değmesini denetler: python tools/karakter/temas.py ["ad;ad"]   (iç içe geçme için denetle.py, bedenin kendisi için saglik.py)
havada    hareket boyunca yerinde duran ama yere ya da ekipmana değmeyen el, dirsek, diz, ayak (boşluk cm @an)
acik el   ekipmanı tutması gerekirken açık duran el          bos yumruk  çevresinde tutacak şey olmayan kapalı el
destek    bedenin hiçbir yere değmediği an (sıçramalarda doğaldır)"""
import os,sys;os.environ["OPENBLAS_NUM_THREADS"]="1";YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../library'];sys.stdout.reconfigure(encoding='utf8')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import ConvexHull
import onb,yaz,poz,veri,saglik as S,govde as G
I=None
def hazir():
    global I
    if I is None:
        I=S.hazir();m=yaz.onbellek();W=m['W'];J=m['J'];P=m['P'];K=G.KI;b=lambda *k:W[:,[K[x] for x in k]].sum(1);pr={}
        for q in 'LR':
            pr['ayakucu'+q]=b('tp'+q)>.5;pr['topuk'+q]=(b('ft'+q)>.6)&(P[:,2]<J['an'+q][2]-1);pr['el'+q]=b('el'+q)>.5
            pr['dirsek'+q]=(np.linalg.norm(P-J['el'+q],axis=1)<7)&(b('ua1'+q,'ua2'+q,'fa1'+q,'fa2'+q)>.8);pr['diz'+q]=(np.linalg.norm(P-J['kn'+q],axis=1)<9)&(b('th1'+q,'th2'+q,'sh'+q)>.8)
        I['parca']={k:np.where(v)[0][::2] for k,v in pr.items()}
    return I
def uzak(E,SK,i,p):
    """p noktalarının en yakın ekipman yüzeyine uzaklığı (14 cm'den uzak parçalar sayılmaz)"""
    d=np.full(len(p),99.);m=p.mean(0);y0=float(np.linalg.norm(p-m,axis=1).max())
    for t in E:
        k=min(i,len(t[-1] if t[0] else t[2])-1)
        if t[0]==0:
            a,b,r0,r1=t[2][k];v=b-a;L=v@v;s=np.clip((m-a)@v/L,0,1) if L>1e-9 else 0
            if np.linalg.norm(m-a-s*v)-y0-max(r0,r1)>14:continue
            s=np.clip((p-a)@v/L,0,1) if L>1e-9 else np.zeros(len(p));x=np.linalg.norm(p-a-s[:,None]*v,axis=1)-(r0+(r1-r0)*s)
        else:
            R,o=t[3][k];y=(p-o)@R
            if t[0]==2:
                h=np.maximum(np.abs(t[2][0]),1e-6);r=t[2][1]
                if np.linalg.norm(np.maximum(np.abs((m-o)@R)-h,0))-y0-r>14:continue
                x=np.linalg.norm(np.maximum(np.abs(y)-h,0),axis=1)-r
            else:
                A,r=SK[t[2]][1],float(np.max(SK[t[2]][2]));z=(m-o)@R
                if np.linalg.norm(np.maximum(np.maximum(A.min(0)-z,z-A.max(0)),0))-y0-r>14:continue
                key=('h',t[2])
                if key not in SK:
                    try:SK[key]=ConvexHull(A,qhull_options='QJ').equations
                    except Exception:SK[key]=None
                h=SK[key]
                if h is None:continue
                x=(y@h[:,:3].T+h[:,3]).max(1)-r
        d=np.minimum(d,x)
    return d
OZ=None
def bir(x):
    global OZ
    import hashlib;OZ=OZ or hashlib.md5(open(__file__,'rb').read()).hexdigest()[:10];a,c,k=onb.cozum(hazir()['isk'],x);return x['ad'],onb.sakla(k,lambda:olc(a,c),'t'+OZ)
def olc(a,c):
    H=hazir();Q,el,JJ,PP,ku=c;sk={};E=poz.ekipman(PP,sk)+ku;SK={v[0]:v for v in sk.values()};q,t=S.kemikler(Q);n=len(Q);h=H['H'];P0=h['kavra'].copy()
    for s,g in(('L',P0[:,0]>0),('R',P0[:,0]<0)):
        if el[s]:P0[g]=h['gevsek' if el[s]==1 else 'duz'][g]
    zem=any(f==5 for pc in PP[0] for f,_ in pc);F=sorted(set(np.linspace(0,n-1,min(n,13)).astype(int)));X=[S.deri(P0,H['ix'],H['w'],*S.yer(q[i],t[i])) for i in F];o=[]
    tut={s:[uzak(E,SK,i,poz.V(JJ[i]['ha'+s])[None])[0] if E else 99 for i in F] for s in 'LR'}
    B={}
    for k,ix in H['parca'].items():
        B[k]=[min(uzak(E,SK,i,Y[ix]).min() if E else 99,Y[ix][:,1].min() if zem else 99) for i,Y in zip(F,X)]
        c=np.array([Y[ix].mean(0) for Y in X]);dur=np.array([len(F)==1 or max(np.linalg.norm(c[j]-c[j_]) for j_ in(max(0,j-1),min(len(F)-1,j+1)))<1.1 for j in range(len(F))]);g=np.array(B[k]);w=dur&(g>.9)&(g<(3 if k[:3]=='diz' else 13))
        if w.mean()>=.3 and not(k[:2]=='el' and el[k[-1]]==0):
            if k[:5]=='topuk' and np.median(np.array(B['ayakucu'+k[-1]])[w])<.9:continue   # parmak ucunda durur
            if k[:7]=='ayakucu' and np.median(np.array([Y[H['parca']['topuk'+k[-1]]][:,1].min() for Y in X])[w])<.9:continue
            o.append(('havada',k,round(float(g[w].max()),1),round(F[int(np.argmax(np.where(w,g,-1)))]/max(1,n-1),2)))
    for s in 'LR':
        d=np.array(tut[s])
        if el[s] and np.median(d)<2.2 and not (el[s]==2 and max(np.array(B['el'+s]))<1.5):o.append(('acik el',s,round(float(np.median(d)),1),0))
        if not el[s] and np.median(d)>4.5 and not getattr(a,'el',None):o.append(('bos yumruk',s,round(float(np.median(d)),1),0))
    hep=[]
    for i,Y in zip(F,X):
        yy=Y[::6];hep.append(min(uzak(E,SK,i,yy).min() if E else 99,yy[:,1].min() if zem else 99))
    if (zem or E) and max(hep)>1.5:o.append(('destek','beden',round(float(max(hep)),1),round(F[int(np.argmax(hep))]/max(1,n-1),2)))
    return o
if __name__=='__main__':
    D=veri.oku()
    if len(sys.argv)>1:D=[x for x in D if x['ad'] in sys.argv[1].split(';')]
    yaz.onbellek()
    with ProcessPoolExecutor(10) as ex:R=list(ex.map(bir,D,chunksize=4))
    for tur in('havada','acik el','bos yumruk','destek'):
        L=[(ad,[y[1:] for y in o if y[0]==tur]) for ad,o in R];L=[l for l in L if l[1]];print(f'## {tur}: {len(L)}');[print('  ',ad,'|',', '.join(f'{k} {v}@{z}' for k,v,z in y)) for ad,y in L]
