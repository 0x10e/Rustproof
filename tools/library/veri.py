"""data/*.txt dosyalarını okur, her hareketin çizimini hazırlar."""
import glob,os,re
import anims3 as anims
from anims3 import *
YOL=os.path.dirname(os.path.abspath(__file__))
ON={'gogus','biceps','karin','onbacak','icbacak','onkol'}   # önden görünmesi gerekenler
def oku():
    o=[]
    for f in sorted(glob.glob(YOL+'/data/*.txt')):
        L=[l.rstrip('\n') for l in open(f,encoding='utf8') if l.strip()];assert len(L)%3==0,f
        for i in range(0,len(L),3):
            h=L[i].split('|');assert len(h)==7,L[i];assert L[i+2][:2]=='! ',L[i]
            ad,en,k,y,ek,b,an=h;st=[s.strip() for s in L[i+1].split(' / ')]
            o.append(dict(ad=ad,en=en,kas=k,yan=[x for x in y.split(',') if x],ekip=ek,birim=b,anim=an,adim=st,dikkat=L[i+2][2:],grup=f.replace('\\','/').split('/')[-1][:1]))
    return o
ALT={'Ters tutuş cable row','Ters tutuş barfiks','Ters tutuş lat pulldown','Ters tutuş row','Ters tutuş pushdown','Arkadan kablo curl','Yüksek makara curl','Zottman curl','Makine curl','Bilek curl','Dambıl bilek curl','Ön kol çevirme','Ters tutuş bench press','Yates row','21 curl','Kablo bilek curl'}
UST={'EZ bar ters curl','Kablo ters curl','Arkadan bilek curl','Ters dambıl bilek curl','Ters bilek curl','Tek kol pushdown','Ters curl','Ters dambıl curl','Lastikle dik çekiş'}
def tutus(x):
    """avuç yönü: alt (avuç yukarı/kendine), ust, notr; boşsa ekipmandan bulunur"""
    a=x['anim']
    if x['ad'] in ALT:return 'alt'
    if x['ad'] in UST:return 'ust'
    if a[:5]=='boks(' or a[:6]=='torba(':return 'notr'
    if a[:5]=='curl(' and not any(t in a for t in('notr','rope','rev','plaka')):return 'alt'
# çalışan kasın göründüğü bakış: kalıp -> (yön, eğim)
BAKIS=[(r"^pushup\((?!.*dar)|^(tekkolsinav|alkissinav|askisinav|pike)\(",(-45,4)),(r"^(thrust|smiththrust|dbthrust|topcurl)\(",(-42,5)),(r"^(plank|teker|dagci|barteker|topcek|omuzdokun|orumcek)\(",(-36,1)),
    (r"^amutdur|^pike\(True",(-48,10)),(r"^yanbacak",(75,18)),(r"rotasyon\(True",(-52,10)),(r"rotasyon\(",(55,14)),(r"^pushdown\('rope",(48,12)),(r"^raise_.*'mak'",(-60,14))]
def yap(x):
    a=eval(x['anim'],vars(anims));h=x.get('tutus') or tutus(x)
    if h and not getattr(a,'el',None):a.el={'*':h}
    k=x['kas'];kas=[k] if k not in('esneme','kardiyo','tum') else x['yan']
    if k in('esneme','kardiyo','tum'):return a,kas
    if 0<a.yaw<75 and kas[0] in ON:a.yaw=-a.yaw
    for d,(y,e) in BAKIS:
        if re.search(d,x['anim']):a.yaw,a.pitch=y,e
    return a,kas
