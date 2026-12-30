"""Bedenin kendisini denetler: python tools/karakter/saglik.py ["ad;ad"]   (ekipman için denetle.py)
Deriyi çizicideki yöntemle (çift dördey, omuzda doğrusal karışım) hem karelerde hem kare aralarında kurar ve ölçer:
esneme  derinin dinlenmeye göre en çok uzadığı yer (kat)      gecme  bir uzvun başka bölgenin içine girdiği derinlik (cm)
zemin   yerin altına inen nokta (cm)                          sicrama  bir ara adımda en çok giden nokta (cm)        dongu  döngünün başı ile sonu arası (cm)"""
import os,sys;os.environ["OPENBLAS_NUM_THREADS"]="1";YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../library'];sys.stdout.reconfigure(encoding='utf8')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
import onb,yaz,poz,veri,govde as G
I=None
SINIR=dict(esneme=5.5,gecme=3.0,zemin=2.5,sicrama=30,dongu=3)
def carp(a,b):
    w,x,y,z=a.T;W,X,Y,Z=b.T;return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],1)
def deri(P,ix,w,q,t):
    """q (kemik,4), t (kemik,3) -> çizicideki çift dördey karışımı"""
    q=q/np.linalg.norm(q,axis=1,keepdims=True);d=.5*carp(np.c_[np.zeros(len(t)),t],q);a=q[ix];b=d[ix];s=np.where((a*a[:,:1]).sum(2)<0,-w,w)[...,None];a=(a*s).sum(1);b=(b*s).sum(1);l=np.linalg.norm(a,axis=1,keepdims=True);a/=l;b/=l
    v,u=a[:,1:],a[:,:1];Y=P+2*np.cross(v,np.cross(v,P)+u*P)+2*(u*b[:,1:]-b[:,:1]*v+np.cross(v,b[:,1:]))
    # omuz çevresi (gövde ile üst kolun birlikte taşıdığı deri) çizicideki gibi doğrusal karışıma geçer
    g=(w*np.isin(ix,(2,5,16))).sum(1);k=(w*np.isin(ix,(6,7,17,18))).sum(1);h=np.clip(g*k/.14,0,1);h=.9*h*h*(3-2*h);m=h>1e-4
    if m.any():V=q[ix[m]];p=P[m][:,None];D=p+2*np.cross(V[...,1:],np.cross(V[...,1:],p)+V[...,:1]*p)+t[ix[m]];Y[m]+=h[m,None]*((D*w[m][...,None]).sum(1)-Y[m])
    return Y
def hazir():
    global I
    if I is None:
        m=yaz.onbellek();W=m['W'];T=m['T'];K=G.KEM;ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True);en=W.argmax(1)
        ad=np.array(['govde' if k in('pel','bel','gov') else 'bas' if k in('boy','kaf') else {'kl':'govde','ua':'ust','fa':'on','el':'el','th':'uyluk','sh':'kaval','ft':'ayak','tp':'ayak'}[k[:2]]+('' if k[:2]=='kl' else k[-1]) for k in K])[en]
        E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);I=dict(isk=poz.Iskelet(m),H=m['H'],ix=ix,w=w,T=T,bol=ad,E=E,seyrek=np.arange(0,len(W),4))
    return I
def yer(q,p):
    """eklemin yerinden kemiğin kayması"""
    q=q/np.linalg.norm(q,axis=1,keepdims=True);d=G.donek(I['isk'].J);return q,p-(d+2*np.cross(q[:,1:],np.cross(q[:,1:],d)+q[:,:1]*d))
def kemikler(Q):
    n=len(Q);q=np.stack([yaz.ayni(np.array([poz.quat(Q[i][k][0]) for i in range(n)])) for k in range(len(G.KEM))],1);return q,np.array([[r@d+t for (r,t),d in zip(f,G.donek(I['isk'].J))] for f in Q])   # çizicideki gibi eklemin yeri
# birbirine komşu olmayan bölge çiftleri: (giren, içine girilen). Uyluk-baldır ve uyluk-karın teması ette doğaldır, yumuşak sınırla ölçülür.
def ciftler():
    o=[]
    for s,t in(('L','R'),('R','L')):
        o+=[(f'el{s}',x,0) for x in('govde','bas','uylukL','uylukR','kavalL','kavalR',f'ust{t}',f'on{t}')]+[(f'on{s}',x,0) for x in('govde','bas','uylukL','uylukR','kavalL','kavalR',f'ust{t}',f'on{t}')]+[(f'ust{s}','bas',1),(f'kaval{s}',f'kaval{t}',0),(f'ayak{s}',f'kaval{t}',0),(f'ayak{s}',f'uyluk{t}',0),(f'kaval{s}',f'uyluk{t}',0),(f'kaval{s}','govde',1),(f'ayak{s}','govde',1),(f'uyluk{s}',f'uyluk{t}',3)]
    return o
CF=ciftler()
OZ=None
def bir(x):
    global OZ
    import hashlib;OZ=OZ or hashlib.md5(open(__file__,'rb').read()).hexdigest()[:10];I=hazir();a,(Q,el,JJ,PP,_r),k_=onb.cozum(I['isk'],x);return x['ad'],onb.sakla(k_,lambda:olc(I,a,Q,el,any(f==5 for pc in PP[0] for f,_ in pc)),'s'+OZ)
def olc(I,a,Q,el,zem):
    q,t=kemikler(Q);n=len(Q);H=I['H'];P0=H['kavra'].copy()
    for s,g in(('L',P0[:,0]>0),('R',P0[:,0]<0)):
        if el[s]:P0[g]=H['gevsek' if el[s]==1 else 'duz'][g]
    L0=np.linalg.norm(P0[I['E'][:,0]]-P0[I['E'][:,1]],axis=1);say=I['E'][L0>.7];L0=L0[L0>.7];o={};enk=lambda k,v,*e:o.__setitem__(k,(round(float(v),1),*e)) if v>o.get(k,(0,))[0] else None
    tek=len(a.keys)==1 and not a.bag;U=[0.] if tek else np.unique(np.r_[np.linspace(0,1,2*min(n,25)-1)]);onc=None;ilk=None
    for no,u in enumerate(U):
        f=u*(n-1);i=min(int(f),n-2);v=f-i;P=deri(P0,I['ix'],I['w'],*yer(q[i]*(1-v)+q[i+1]*v,t[i]*(1-v)+t[i+1]*v));z=round(float(u),2)
        r=np.linalg.norm(P[say[:,0]]-P[say[:,1]],axis=1)/L0;j=np.argpartition(r,-12)[-12];enk('esneme',r[j],I['bol'][say[j,0]],z);zem and enk('zemin',-np.partition(P[:,1],20)[20],I['bol'][P[:,1].argmin()],z)
        if onc is not None and n>2:
            d=np.linalg.norm(P-onc,axis=1);enk('sicrama',d.max(),I['bol'][d.argmax()],z)
        onc=P;ilk=P if ilk is None else ilk
        if no%2==0 and(len(U)<14 or no%4==0):
            N=G.normal(P,I['T']);S=I['seyrek'];agac={}
            for A,B,pay in CF:
                ga=S[I['bol'][S]==A];gb=np.where(I['bol']==B)[0];pa=P[ga];lo,hi=P[gb].min(0)-1,P[gb].max(0)+1;pa=pa[((pa>lo)&(pa<hi)).all(1)]
                if len(pa)<3:continue
                if B not in agac:agac[B]=(cKDTree(P[gb]),gb)
                tr,gg=agac[B];d,j=tr.query(pa,k=5);de=-np.median(((pa[:,None]-P[gg[j]])*N[gg[j]]).sum(2),1);de=np.where((d[:,0]<11),de,0)
                if (de>0).sum()>2:enk('gecme',np.sort(de)[-3]-pay,A+'>'+B,z)
    if a.dongu:enk('dongu',np.linalg.norm(P-ilk,axis=1).max())
    return o
if __name__=='__main__':
    D=veri.oku()
    if len(sys.argv)>1:D=[x for x in D if x['ad'] in sys.argv[1].split(';')]
    yaz.onbellek()
    with ProcessPoolExecutor(10) as ex:R=list(ex.map(bir,D,chunksize=4))
    for k,s in SINIR.items():
        b=sorted(((o[k],ad) for ad,o in R if k in o and o[k][0]>s),reverse=True);print(f'## {k} > {s}: {len(b)}');[print('  ',ad,*v) for v,ad in b]
