"""Bütün hareketlerin iskeletini derisiz kurar: yazım hatalarını birkaç saniyede yakalar. python tools/library/hizli.py"""
import sys;sys.stdout.reconfigure(encoding='utf8')
from concurrent.futures import ProcessPoolExecutor
from veri import *
def bir(x):
    try:
        a,_=yap(x)
        for i in range(a.n+1):
            k=a.pose(i/a.n);J=solve(a.bag(k,i/a.n) if a.bag else k)
            for p in a.props:
                for _,pc in p(J,i/a.n):
                    for f,c in pc:assert c and all(len(q[0])==3 for q in c)
        assert all(abs(v)<1000 for p in J.values() for v in p)
    except Exception as e:return x['ad']+': '+type(e).__name__+' '+str(e)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:H=[h for h in ex.map(bir,oku(),chunksize=12) if h]
    print('\n'.join(H) or 'temiz');sys.exit(bool(H))
