"""Ekipmanın bedenin içinden geçtiği yerleri ölçer: python tools/karakter/denetle.py [en az derinlik, varsayılan 3.5] ["ad;ad"]
Satır: hareket | parça-beden bölgesi derinlik(cm)@an. Hareket eklenince ya da değişince çalıştır; bisiklet selesi gibi bacak arasındaki parçalar yanlış uyarı verir."""
import os,sys;os.environ["OPENBLAS_NUM_THREADS"]="1";YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../library'];sys.stdout.reconfigure(encoding='utf8')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import onb,yaz,poz,govde as G,veri
from scipy.spatial import ConvexHull,cKDTree
I=None
def bir(x):
    global I
    if I is None:
        m=yaz.onbellek();W=m['W'];K=G.KEM;el=W[:,[K.index('elL'),K.index('elR')]].sum(1);bol=np.array(['govde' if k in('pel','bel','gov') else 'bas' if k in('boy','kaf') else 'ayak' if k[:2] in('ft','tp') else 'bacak' if k[:2] in('th','sh') else 'el' if k[:2]=='el' else 'kol' for k in K])[W.argmax(1)];I=(poz.Iskelet(m),m['H']['kavra'],W,m['T'],bol)
    isk,P0,W,T,bol=I;a,(Q,el,JJ,PP,ku),_k=onb.cozum(isk,x);sk={};E=poz.ekipman(PP,sk)+ku;n=len(Q);S={v[0]:v for v in sk.values()};o={}
    for i in sorted({0,n//4,n//2,3*n//4,n-1}):
        P=np.zeros_like(P0)
        for k in range(len(G.KEM)):
            w=W[:,k];g=w>0;R,t=Q[i][k];P[g]+=w[g,None]*(P0[g]@R.T+t)
        N=G.normal(P,T);tr=cKDTree(P);P1,b1=P[::3],bol[::3]
        for no,t in enumerate(E):
            if t[1] in(3,):continue
            if t[0]==0:
                a_,b_,r0,r1=t[2][min(i,len(t[2])-1)];u=np.linspace(0,1,max(2,int(np.linalg.norm(b_-a_)/2.5)))[:,None];p=a_+(b_-a_)*u;d,j=tr.query(p,k=6);
                de=-np.median(((p[:,None]-P[j])*N[j]).sum(2),1);b=bol[j[:,0]];ok=(b!='el')&(d[:,0]<14)&(de>0);
                if ok.any():
                    q=np.argmax(np.where(ok,de,-9));y=(f'çubuk{no}',b[q]);o[y]=max(o.get(y,(0,0)),(round(float(de[q]+r0),1),round(i/(n-1),2)))
            else:
                A,r=(S[t[2]][1],S[t[2]][2]) if t[0]==1 else (poz.koseler(*t[2]),np.array([t[2][1]]));R,tt=t[3][min(i,len(t[3])-1)];B=A@R.T+tt
                try:h=ConvexHull(B,qhull_options='QJ').equations
                except Exception:continue
                c=B.mean(0);_,sv,vt=np.linalg.svd(B-c,full_matrices=True);nn=vt[2]
                if np.abs((B-c)@nn).max()<1.5 and len(B)<20:   # ince levha: bir yandan öbür yana geçen parça
                    try:h2=ConvexHull((B-c)@vt[:2].T,qhull_options='QJ').equations
                    except Exception:continue
                    ic=((P-c)@vt[:2].T@h2[:,:2].T+h2[:,2]).max(1)<-2.5+r.max();z=(P-c)@nn
                    for b in('govde','bas','ayak','bacak','kol'):
                        g=ic&(bol==b)
                        for q_ in(-1,1):
                            gg=g&(P[:,0]*q_>0) if b!='govde' and b!='bas' else g
                            u_=np.clip(z[gg],-25,25);v=min(u_.max(initial=0),-u_.min(initial=0))-r.max()
                            if v>.5 and (np.abs(z[gg])<r.max()+2).sum()>8:y=(f'levha{no}/{t[1]}',b);o[y]=max(o.get(y,(0,0)),(round(float(v+4),1),round(i/(n-1),2)))
                    continue
                L=(P1@h[:,:3].T+h[:,3]).max(1)-r.max()
                for b in('govde','bas','ayak','bacak','kol'):
                    g=b1==b;v=-L[g].min()
                    if v>0:y=(f'parça{no}/{t[1]}',b);o[y]=max(o.get(y,(0,0)),(round(float(v),1),round(i/(n-1),2)))
    return x['ad'],o
if __name__=='__main__':
    D=veri.oku()
    if len(sys.argv)>2:D=[x for x in D if x['ad'] in sys.argv[2].split(';')]
    e=float(sys.argv[1]) if len(sys.argv)>1 else 3.5
    with ProcessPoolExecutor(6) as ex:R=list(ex.map(bir,D,chunksize=6))
    for ad,o in R:
        s=[f'{k[0]}-{k[1]} {v[0]}@{v[1]}' for k,v in o.items() if v[0]>=e]
        if s:print(ad,'|',', '.join(s))
