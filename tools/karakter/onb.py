"""Çözülmüş hareketlerin disk önbelleği: denetimler yalnızca değişen hareketleri yeniden hesaplar."""
import os,sys,pickle,hashlib,glob
import numpy as np
import poz,govde as G,veri,yaz
YER=G.YOL+'/kaynak/.onb/'
KOD=hashlib.md5(b''.join(open(f,'rb').read() for f in(poz.__file__,G.__file__))).hexdigest()   # body.py değişince çözülmüş eklemler de değişir, onlar anahtarda
def anahtar(x,a,ek=''):
    JJ=[G.B.solve(k) for k in poz.kareler(a)];P=poz.parcalar(a,JJ);h=hashlib.md5((KOD+ek+repr(getattr(a,'el',None))+repr((a.dongu,a.n,getattr(a,'sabitel',0),getattr(a,'serbest',0)))).encode());y=lambda v:np.round(np.array(v,float),3).tobytes()
    for k,J in zip(poz.kareler(a),JJ):h.update(y([J[k_] for k_ in sorted(J)]));h.update(repr([k.get('duz'),k.get('elyon'),type(k.get('foot')),type(k.get('leg'))]).encode())
    for p in P:
        for pc in p:
            for f,c in pc:h.update(bytes([f]));h.update(y([(*q,r) for q,r in c]))
    return h.hexdigest()
def sakla(ad,f,ek=''):
    os.makedirs(YER,exist_ok=True);p=YER+ad+'-'+ek[:12]+'.pkl'
    if os.path.exists(p):
        try:return pickle.load(open(p,'rb'))
        except Exception:pass
    v=f();t=p+str(os.getpid());pickle.dump(v,open(t,'wb'));os.replace(t,p);return v
def cozum(isk,x):
    """-> (Anim, cozsik sonucu)"""
    a,_=veri.yap(x);k=anahtar(x,a)
    def f():o=poz.cozsik(isk,a);return a.n,o
    a.n,o=sakla(k,f,'coz');return a,o,k
def temizle(gun=2):
    import time
    for f in glob.glob(YER+'*'):
        if time.time()-os.path.getmtime(f)>gun*86400:os.remove(f)
