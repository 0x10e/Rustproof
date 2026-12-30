"""Kareler arasında eklemlerin birbirinden kopup kopmadığını ölçer: python tools/karakter/arakare.py [sınır cm, varsayılan 1.5]
Çizici iki kare arasını düz geçer; bir kemik iki kare arasında çok dönerse deri o anda bozulur. Hareket eklenince ya da değişince çalıştır."""
import os,sys;os.environ["OPENBLAS_NUM_THREADS"]="1";YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../library'];sys.stdout.reconfigure(encoding='utf8')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import onb,yaz,poz,veri,govde as G
I=None
CIFT=[(a+q,b+q,j+q) for q in 'LR' for a,b,j in(('ua1','ua2','sh'),('ua2','fa1','el'),('fa1','fa2','el'),('fa2','el','wr'),('th1','th2','hi'),('th2','sh','kn'),('sh','ft','an'),('kla','ua1','sh'))]
def don(q):
    w,x,y,z=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def bir(x):
    global I
    I=I or poz.Iskelet(yaz.onbellek());a,(Q,*_r),_k=onb.cozum(I,x);mx=(0,'',0);n=len(Q)
    if n<2:return mx,x['ad']
    DN=G.donek(I.J);K={k:(yaz.ayni(np.array([poz.quat(Q[i][c][0]) for i in range(n)])),np.array([Q[i][c][0]@DN[c]+Q[i][c][1] for i in range(n)]),DN[c]) for c,k in enumerate(G.KEM)}
    for a_,b,j in CIFT:
        p=I.J[j];f=lambda k,i,u:(lambda q,t:don(q/np.linalg.norm(q))@(p-K[k][2])+t)(K[k][0][i]*(1-u)+K[k][0][i+1]*u,K[k][1][i]*(1-u)+K[k][1][i+1]*u)
        for i in range(n-1):
            d=np.linalg.norm(f(a_,i,.5)-f(b,i,.5))-max(np.linalg.norm(f(a_,i,u)-f(b,i,u)) for u in(0,1))
            if d>mx[0]:mx=(round(float(d),1),a_+'-'+b,round((i+.5)/(n-1),2))
    return mx,x['ad']
if __name__=='__main__':
    s=float(sys.argv[1]) if len(sys.argv)>1 else 1.5
    with ProcessPoolExecutor(6) as ex:R=list(ex.map(bir,veri.oku(),chunksize=8))
    b=sorted((r for r in R if r[0][0]>s),reverse=True);print(len(R),'hareket,',len(b),'uyarı')
    for m,ad in b:print(ad,*m)
