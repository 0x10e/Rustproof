"""Kütüphaneyi üretir: python tools/library/build.py
Metinler: web/library.js ve app/src/main/assets/hareketler.json. Beden ve hareket verisi: tools/karakter/yaz.py;
data/<dosya>.txt Türkçe, data/en/<dosya>.txt İngilizce adımlar ve uyarılar."""
import json,os,sys
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[YER,YER+'/../karakter']
from veri import oku
KOK=os.path.abspath(YER+'/../..')
KAS={'gogus','sirt','omuz','trapez','biceps','triceps','onkol','karin','bel','kalca','onbacak','arkabacak','icbacak','baldir','boyun','tum','kardiyo','esneme'}
def ingilizce(D):
    """data/en: hareket başına üç satır (İngilizce ad, adımlar, uyarı), Türkçe dosyayla aynı sırada"""
    I={}
    for f in sorted(os.listdir(YER+'/data/en')):
        L=[l.strip() for l in open(f'{YER}/data/en/{f}',encoding='utf8') if l.strip()];assert len(L)%3==0,f
        for i in range(0,len(L),3):assert L[i] not in I and L[i+2][:2]=='! ',L[i];I[L[i]]=(L[i+1].split(' / '),L[i+2][2:])
    assert set(I)=={x['en'] for x in D},set(I)^{x['en'] for x in D}
    for x in D:assert len(I[x['en']][0])==len(x['adim']),x['ad']
    return I
def metin():
    D=oku();ad=[x['ad'] for x in D];assert len(set(ad))==len(ad),[a for a in ad if ad.count(a)>1]
    en=[x['en'].lower() for x in D];assert len(set(en))==len(en),[a for a in en if en.count(a)>1]
    for x in D:assert {x['kas'],*x['yan']}<=KAS and x['birim'] in('tekrar','sn','dk'),x['ad']
    I=ingilizce(D);s=json.dumps([dict(a=x['ad'],e=x['en'],k=x['kas'],y=x['yan'],q=x['ekip'],u=x['birim'],s=x['adim'],d=x['dikkat'],se=I[x['en']][0],de=I[x['en']][1]) for x in D],ensure_ascii=False,separators=(',',':'))
    w=lambda p,s:open(KOK+p,'w',encoding='utf8',newline='\n').write(s);w('/web/library.js','window.LIBRARY='+s+';\n');w('/app/src/main/assets/hareketler.json',s);print(len(D),'hareket',len(s)//1024,'KB metin')
if __name__=='__main__':
    metin()
    if 'metin' not in sys.argv:
        import yaz;D,d=yaz.main();yaz.kaydet(d);print({k:len(v)//1024 for k,v in d.items()},'KB ikili')
