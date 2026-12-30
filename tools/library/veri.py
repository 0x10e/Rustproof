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
BAKIS=[(r"^pushup\((?!.*dar)|^(tekkolsinav|alkissinav|askisinav|pike|okcu|kademelisinav|agirsinav|bantsinav|derinsinav|skull|jm)\(|^bench_.*w=17",(-45,4)),(r"^(thrust|smiththrust|dbthrust|bantthrust|thrustmak|topcurl|kayarcurl|yuruyenkopru)\(",(-42,5)),(r"^(plank|teker|dagci|barteker|topcek|omuzdokun|orumcek)\(",(-36,1)),
    (r"^(upright|ustext|halatustext|yanbuk|kabloyan)\(|^raise_\((\)|one|'yan')",(-45,12)),(r"^(tuckup|crunch\('v')",(-60,22)),(r"^toprollout\(",(-60,4)),(r"^plankjack\(",(-78,4)),(r"^(yuzharf)\(",(-60,26)),
    (r"^amutdur|^pike\(True",(128,8)),(r"^yanbacak",(75,18)),(r"rotasyon\(True",(-72,14)),(r"rotasyon\((?!True)",(55,14)),(r"^pushdown\('rope",(48,12)),(r"^yanmak",(-60,14))]
SIK={'Clean and jerk':5,'Clean and press':5,'Squat clean':5,'Squat snatch':8,'Dünyanın en iyi esnetmesi':3,'Burpee':5,'Turkish get up':2,'Toes to bar':2,'Box jump':2}   # kolun hızlı döndüğü hareketlerde kare sayısı katlanır (arakare.py)
# kalıbı başka hareketlerde doğru olan ama bu harekette çalışan kası saklayan bakışlar (gorunur.py bulur): (yön, eğim) -> İngilizce adlar
BAKISAD={k:y for y,v in {
 (135,12):"Kettlebell Deadlift|Kettlebell Romanian Deadlift|Kneeling High Pulley Row|Hip Circles|Band Pull Apart|Cross Cable Triceps Extension|Overhead Shrug",(135,16):"Side Lying External Rotation",(135,26):"Bird Dog",(135,4):"Inverted Row",
 (45,12):"Curtsy Lunge|Lateral Band Walk|Dragon Flag",(55,12):"Cable Hip Abduction|Band Hip Abduction|Standing Hip Abduction|Multi Hip Machine Abduction",(45,22):"Neck Side Stretch",(45,4):"Reverse Plank|90/90 Hip Stretch|Stability Ball Pike",(65,26):"Superman|Prone Swimmers",
 (-60,16):"Side Lying Quad Stretch",(-60,14):"Cuban Press",(-110,12):"Suitcase Carry",(-70,12):"Side Lunge Stretch",(-30,12):"Neck Extension Machine",(-120,12):"Cable Hip Adduction|Plate Neck Extension",(-135,4):"Lying Cable Pullover|Figure Four Stretch",(-135,12):"Foam Roll Glutes",
 (-125,22):"Side Lying Adductor Raise",(-60,6):"Copenhagen Plank",(45,18):"Side Lying Leg Raise|Clamshell|Banded Clamshell",(-25,22):"Hip Abduction Machine",(45,14):"Ball Adductor Squeeze",(-135,6):"Seated Leg Curl"}.items() for k in v.split('|')}
# tek yanı çalışan hareketlerde kasın boyanacağı yan (boyayı govde.yanlar yapar): kural -> İngilizce adlar. L sol, R sağ.
# 'L': gövde kasları dışında hepsi solda. 'L:a R:b': yalnız sayılanlar o yanda, kalanı iki yanda. '+R:a': o kas sağda da yardımcı.
TARAF={k:e for e,v in {
 'L':"""One Arm Dumbbell Bench Press|One Arm Dumbbell Fly|One Arm Push Up|Single Arm Cable Fly|Single Arm Machine Chest Press|One Arm Lat Pulldown|One Arm Dumbbell Row|Single Arm Seated Cable Row|Kettlebell Row
  Meadows Row|Single Arm Standing Cable Row|Half Kneeling Single Arm Pulldown|Single Arm Machine Row|Single Arm Machine Pulldown|One Arm Shoulder Press|Half Kneeling Landmine Press|Kettlebell Press|Cable Lateral Raise
  Cable External Rotation|Cable Internal Rotation|Isometric Neck Side Flexion|Band External Rotation|Single Arm Cable Rear Delt Fly|Band Internal Rotation|Single Arm Dumbbell Lateral Raise|One Arm Cable Front Raise
  Bottoms Up Kettlebell Press|Single Arm Machine Shoulder Press|Cross Body Hammer Curl|One Arm Cable Curl|Bayesian Cable Curl|One Arm Dumbbell Preacher Curl|Concentration Curl|One Arm Pushdown|One Arm Low Pulley Extension
  One Arm Dumbbell Extension|One Arm Lying Extension|Dumbbell Kickback|Cable Triceps Kickback|One Arm Dumbbell Curl|Single Leg Press|One Leg Extension|Pistol Squat|Bulgarian Split Squat|Dumbbell Step Up|Barbell Step Up
  Cable Hip Adduction|Single Leg Romanian Deadlift|Standing Leg Curl|Single Leg Hip Thrust|Single Leg Glute Bridge|Cable Glute Kickback|Donkey Kick|Fire Hydrant|Barbell Bulgarian Split Squat|Bodyweight Step Up|Single Leg Curl
  Single Leg Calf Raise|Bodyweight Bulgarian Split Squat|Smith Machine Bulgarian Split Squat|Step Up with Knee Drive|Single Leg Box Squat|Skater Squat|Band Glute Kickback|Cable Hip Flexion|Standing Knee Raise
  Side Lying Adductor Raise|Kneeling Leg Curl|Glute Kickback Machine|Multi Hip Machine Extension|Doorway Chest Stretch|Cross Body Shoulder Stretch|Overhead Triceps Stretch|Standing Side Stretch|Standing Quad Stretch
  Half Kneeling Hip Flexor Stretch|Pigeon Stretch|Standing Calf Stretch|Soleus Stretch|Neck Side Stretch|Wrist Flexor Stretch|Wrist Extensor Stretch|Leg Swings|Lying Hamstring Stretch|Standing Hamstring Stretch
  90/90 Hip Stretch|Couch Stretch|Thread the Needle|Knee to Wall Ankle Mobilization|Single Leg Seated Forward Fold""",
 'R':'Side Lying External Rotation|Side Lying Leg Raise|Clamshell|Banded Clamshell|Foam Roll Glutes|Figure Four Stretch|Side Lying Quad Stretch',
 'L +R:onbacak':"""Dumbbell Lunge|Barbell Lunge|Dumbbell Reverse Lunge|Barbell Reverse Lunge|Split Squat|Curtsy Lunge|Smith Machine Split Squat|Bodyweight Lunge|Bodyweight Reverse Lunge|Dumbbell Split Squat|Goblet Reverse Lunge
  Front Foot Elevated Split Squat|Smith Machine Reverse Lunge""",
 'L +R:ortakalca':'Cable Hip Abduction|Band Hip Abduction|Standing Hip Abduction|Multi Hip Machine Abduction',
 'L +R:arkabacak':'B-Stance Romanian Deadlift',
 'L:onbacak,kalca':'Lateral Lunge|Barbell Side Squat|Dumbbell Lateral Lunge|Cossack Squat',
 'L:kalca,arkabacak':"World's Greatest Stretch",
 'L:onbacak':'Warrior Pose','L:omuz':'One Arm Kettlebell Swing|Quadruped Thoracic Rotation|Turkish Get Up','L:omuz,onkol':'Kettlebell Clean','L:omuz,sirt':'Kettlebell Snatch','L:omuz,trapez':'Dumbbell Snatch|Waiter Walk',
 'R:kalca':'Bird Dog|Seated Spinal Twist|Supine Spinal Twist','R:icbacak L:kalca':'Side Lunge Stretch','R:icbacak L:yankarin,omuz':'Copenhagen Plank',
 'L:yankarin,ortakalca,onomuz':'Side Plank|High Side Plank|Side Plank Hip Dip','L:yankarin':'Dumbbell Side Bend|Cable Side Bend','L:onkol,trapez R:yankarin':'Suitcase Carry'}.items() for k in re.split(r'\||\n +',v)}
def yap(x):
    a=eval(x['anim'],vars(anims));a.n*=SIK.get(x['ad'],1);h=x.get('tutus') or tutus(x)
    if not getattr(a,'el',None):a.el={'*':h} if h else {'*':'kavra'} if any(getattr(p,'halat',0) for p in a.props) else None
    if x['ekip']=='Kablo':anims.kuleler(a)
    k=x['kas'];kas=[k] if k not in('esneme','kardiyo','tum') else x['yan']
    if x['en'] in BAKISAD:a.yaw,a.pitch=BAKISAD[x['en']];return a,kas
    if k in('esneme','kardiyo','tum'):return a,kas
    if 0<a.yaw<75 and kas[0] in ON:a.yaw=-a.yaw
    for d,(y,e) in BAKIS:
        if re.search(d,x['anim']):a.yaw,a.pitch=y,e
    return a,kas
