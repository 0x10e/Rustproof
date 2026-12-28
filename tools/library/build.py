"""Kütüphaneyi üretir: python tools/library/build.py
Metinler: web/library.js ve app/src/main/assets/hareketler.json. Beden ve hareket verisi: tools/karakter/yaz.py; 3B ve 2B görünüm aynı veriden çizilir.
cizim.txt: 2B görünümde altta çıkan Everkinetic çizimleri (hareket|web/cizim ve assets/cizim içindeki ad)."""
import json,os,sys
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../karakter']
from veri import oku
KOK=os.path.abspath(YER+'/../..')
KAS={'gogus','sirt','omuz','trapez','biceps','triceps','onkol','karin','bel','kalca','onbacak','arkabacak','icbacak','baldir','boyun','tum','kardiyo','esneme'}
def metin():
    D=oku();ad=[x['ad'] for x in D];assert len(set(ad))==len(ad),[a for a in ad if ad.count(a)>1]
    en=[x['en'].lower() for x in D];assert len(set(en))==len(en),[a for a in en if en.count(a)>1]
    for x in D:assert {x['kas'],*x['yan']}<=KAS and x['birim'] in('tekrar','sn','dk'),x['ad']
    C=dict(l.split('|') for l in open(YER+'/cizim.txt',encoding='utf8').read().split('\n') if l and l[0]!='#');assert set(C)<=set(ad),set(C)-set(ad)
    for c in C.values():assert os.path.exists(f'{KOK}/web/cizim/{c}.webp') and os.path.exists(f'{KOK}/app/src/main/assets/cizim/{c}.webp'),c
    s=json.dumps([dict(a=x['ad'],e=x['en'],k=x['kas'],y=x['yan'],q=x['ekip'],u=x['birim'],s=x['adim'],d=x['dikkat'],**({'c':C[x['ad']]} if x['ad'] in C else {})) for x in D],ensure_ascii=False,separators=(',',':'))
    w=lambda p,s:open(KOK+p,'w',encoding='utf8',newline='\n').write(s);w('/web/library.js','window.LIBRARY='+s+';\n');w('/app/src/main/assets/hareketler.json',s);print(len(D),'hareket',len(s)//1024,'KB metin')
if __name__=='__main__':
    metin()
    if 'metin' not in sys.argv:
        import yaz;D,d=yaz.main();yaz.kaydet(d);print({k:len(v)//1024 for k,v in d.items()},'KB ikili')
