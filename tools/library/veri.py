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
ALT={'Ters tutuş cable row','Ters tutuş barfiks','Ters tutuş lat pulldown','Ters tutuş row','Ters tutuş pushdown','Arkadan kablo curl','Yüksek makara curl','Zottman curl','Makine curl','Bilek curl','Dambıl bilek curl','Ön kol çevirme','Ters tutuş bench press','Yates row','21 curl','Arnold press','Ayakta Arnold press','Kettlebell curl','Cable fly','Orta makara fly','Alt makara fly','Lastikle fly','Dambıl fly','Eğimli dambıl fly','Ters eğimli dambıl fly','Tek kol dambıl fly','Dambıl yerde fly','Kablo ile sehpa fly','Eğimli kablo fly','Tek kol kablo fly','Pec deck','Kablo bilek curl'}
UST={'EZ bar ters curl','Kablo ters curl','Arkadan bilek curl','Ters dambıl bilek curl','Ters bilek curl','Tek kol pushdown','Ters curl','Ters dambıl curl','Lastikle dik çekiş'}
# kolun düz durduğu ya da kulpun iki türlü tutulabildiği yerde avucun yönü: ad -> (hareketin neresinde, (öne, yukarı, içe)), gövdeye göre
YON={'Baş üstü squat':(0,(1,0,0)),'Baş üstü omuz silkme':(0,(1,0,0)),'Baş üstü taşıma':(0,(1,0,0)),'Tek kol baş üstü taşıma':(0,(1,0,0)),'Tek kol kettlebell swing':(1,(0,-1,0)),'Kablo squat':(0,(-1,0,0)),'Kettlebell goblet squat':(0,(-1,0,0)),'Ön raf taşıma':(0,(0,0,1)),'Çift kettlebell ön squat':(0,(0,0,1)),'Sumo deadlift high pull':(0,(-1,0,0)),'Pasif asılma':(0,(1,0,0)),'Kettlebell clean':(0,(-1,0,0)),'Kettlebell snatch':(0,(-1,0,0))}
def tutus(x):
    """avuç yönü: alt (avuç yukarı/kendine), ust, notr; boşsa ekipmandan bulunur"""
    a=x['anim']
    if x['ad'] in ALT:return 'alt'
    if x['ad'] in UST:return 'ust'
    if x['ad'] in YON:return YON[x['ad']]
    if a[:5]=='boks(' or a[:6]=='torba(':return 'notr'
    if a[:5]=='curl(' and not any(t in a for t in('notr','rope','rev','plaka')):return 'alt'
# çalışan kasın göründüğü bakış: kalıp -> (yön, eğim)
BAKIS=[(r"^pushup\((?!.*dar)|^(tekkolsinav|alkissinav|askisinav|pike)\(",(-45,4)),(r"^(thrust|smiththrust|dbthrust|topcurl)\(",(-42,5)),(r"^(plank|teker|dagci|barteker|topcek|omuzdokun|orumcek)\(",(-36,1)),
    (r"^amutdur|^pike\(True",(128,8)),(r"^yanbacak",(75,18)),(r"rotasyon\(True",(-52,10)),(r"rotasyon\(",(55,14)),(r"^pushdown\('rope",(48,12)),(r"^yanmak",(-60,14))]
SIK={'Clean and jerk':5,'Clean and press':5,'Squat clean':5,'Squat snatch':8,'Dünyanın en iyi esnetmesi':3,'Burpee':5,'Turkish get up':2,'Toes to bar':2,'Box jump':2}   # kolun hızlı döndüğü hareketlerde kare sayısı katlanır (arakare.py)
def yap(x):
    a=eval(x['anim'],vars(anims));a.n*=SIK.get(x['ad'],1);h=x.get('tutus') or tutus(x)
    if not getattr(a,'el',None):a.el={'*':h} if h else {'*':'kavra'} if any(getattr(p,'halat',0) for p in a.props) else None
    if x['ekip']=='Kablo':anims.kuleler(a)
    k=x['kas'];kas=[k] if k not in('esneme','kardiyo','tum') else x['yan']
    if k in('esneme','kardiyo','tum'):return a,kas
    if 0<a.yaw<75 and kas[0] in ON:a.yaw=-a.yaw
    for d,(y,e) in BAKIS:
        if re.search(d,x['anim']):a.yaw,a.pitch=y,e
    return a,kas
