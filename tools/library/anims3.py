"""Üçüncü hareket kalıpları dosyası: 1.1 sürümüyle eklenen hareketler."""
from makine import *
kopya=lambda a,**k:[a.__dict__.__setitem__(x,y) for x,y in k.items()] and a
def dur(a,i=0,s=3600):
    """anahtarlardan birinde bekler (duraklamalı tekrar)"""
    a.keys=a.keys[:i+1]+[M(a.keys[i])]*2+a.keys[i+1:];a.n=max(a.n,12);a.sure=s;return a
def sabit(a,i=0):
    """tek duruş"""
    a.keys=[a.keys[i]];a.bag=None;return a
def bant2(F,W='ha',r=.8):
    """iki uca bağlı lastik: F (sol nokta) aynalanır"""
    return lambda J,t:[('arka',[(3,[((F[0],F[1],s*F[2]),r-.1),(J[W+q],r-.1)]) for q,s in(('L',1),('R',-1))])]
def dizbant(ust=9,r=8.4):
    """dizlerin hemen üstünü saran lastik halka"""
    return halka(lambda J,q:add(J['kn'+q],nrm(sub(J['hi'+q],J['kn'+q])),ust),lambda J,q:sub(J['hi'+q],J['kn'+q]),r)
# ---- göğüs ----
def sikistir():
    a=bench_('notr');A,B=a.keys
    for k,z in((A,5.3),(B,5.3)):k['hand']=(k['hand'][0],k['hand'][1],z);k['elbow']=(k['elbow'][0],-1,.7)
    return a
def tekfly():
    a=cross_('orta');A,B=a.keys;r=(4,8,8,6);A,B=M(A,arm=[A['arm'],r]),M(B,arm=[(84,-14,86,-34),r],twist=-8);a.keys=[A,B];return degis(a,cable((-26,125,105),to='L'))
def yerfly():
    k=dict(hip=(0,9),torso=-90,foot=(46,AN,14),knee=(0,1,.1));return Anim([M(k,arm=(180,86,180,66)),M(k,arm=(180,4,180,-20))],[db((1,0,0)),floor(-85,65)],yaw=52)
def duvarsinav():
    x=62;K=[]
    for t in(7,17):
        q=rad(t);f=ucta(12.5,-.2,24+t*.6);h=(f[0]+83*math.sin(q),f[1]+83*math.cos(q));K.append(dict(hip=h,torso=t,foot=(*f,8),toe=24+t*.6,knee=(1,0,.05),duz=1,avuc=(-.8,-3,0),parmak=(0,1,.1),elyon=(1,0,0),hand=(x-4,134,24),elbow=(-.5,-1,.7)))
    return Anim(K,[box([(x,2,42),(x,2,-42),(x,175,42),(x,175,-42)],r=1.5,z='arka'),floor(-35,60)],yaw=-52)
def okcu():
    a=pushup(w=44,alt=25);A,B=a.keys;h=A['hand'];n=yanlis(h);f=(A['foot'][0],A['foot'][1],16)
    A=M(A,hand=[h,n],foot=f);X=M(B,hip=(*B['hip'][:2],19),lean=0,foot=[f,yanlis(f)],hand=[h,n],elbow=[(-1,.3,.7),(-.6,.6,.4)],duz=1);Y=M(X,hip=(*B['hip'][:2],-19),elbow=[(-.6,.6,.4),(-1,.3,.7)]);return don_(Anim([A,X,A,Y,A],[floor(-95,75,50)],yaw=26,n=24),4800)
def hindu():
    f=lambda x,y,p:(lambda a:dict(hip=(a[0]+math.sqrt(82.8**2-(y-a[1])**2),y),foot=(*a,12),toe=p,tout=0,knee=(.2,-1,0),duz=1,hand=(46,5,22)))(ucta(x,0,p))   # bacak düz, yalnız eller ve ayak uçları yerde
    P=M(f(-52,80,34),torso=128,head=4,elbow=(-.6,0,1));L=M(f(-52,38,62),torso=97,head=-10,elbow=(-1,.4,.5));U=M(f(-52,19,74),torso=56,curl=-30,head=-10,elbow=(-1,.1,.3));G=M(f(-52,44,58),torso=74,curl=-8,elbow=(-1,.1,.3))
    return don_(Anim([P,L,U,G,P],[floor(-95,75)],yaw=28,n=24),4200)
def derinsinav():
    """tutamaklar üstünde şınav: göğüs ellerin altına iner"""
    a=pushup(w=25,el_y=22,alt=15);h=a.keys[0]['hand']
    for k in a.keys:k.update(duz=0,hand=(h[0],18.5,h[2]))
    a.props=[lambda J,t:[(4,[(3,[((h[0]-9,18.5,s*h[2]),1.6),((h[0]+9,18.5,s*h[2]),1.6)])]+[(3,[((h[0]+x,1.5,s*h[2]),1.4),((h[0]+x,18.5,s*h[2]),1.4)]) for x in(-9,9)]+[(3,[((h[0]+x,1.4,s*h[2]-6),1.4),((h[0]+x,1.4,s*h[2]+6),1.4)]) for x in(-9,9)]) for s in(1,-1)],floor(-95,75)];return a
def sirtplaka(r=14):
    def f(J,t):
        u=nrm(sub(J['nek'],J['wai']));n=cross(u,(0,0,1));c=add(add(J['wai'],u,12),n,-11.6);m=nrm(add(n,u,.135));return [(9,[silindir(add(c,m,-1.6),add(c,m,1.6),r)])]  # sırt belden omuza doğru 8 derece yükselir
    return f
def agirsinav():return ekle(pushup(),sirtplaka())
def bantsinav():
    def f(J,t):
        u=nrm(sub(J['nek'],J['wai']));n=cross(u,(0,0,1));p={q:add(add(J['sh'+q],n,-9.5),u,-7) for q in 'LR'};a={q:add(add(J['sh'+q],n,1),(0,0,1 if q=='L' else -1),8.4) for q in 'LR'};L=[(3,[(p['L'],.74),(p['R'],.74)])]
        for q in 'LR':a_=add(a[q],u,-7);L+=[(3,[(p[q],.74),(a_,.74)]),(3,[(a_,.74),(add(J['ha'+q],(0,-1.5,0)),.74)])]
        return [(9,L)]
    return ekle(pushup(),f)
def kademelisinav():
    a=pushup(w=25)
    for k in a.keys:h=k['hand'];k['hand']=[(h[0]+13,h[1],h[2]),(h[0]-9,h[1],-h[2])];k['duz']=1
    return a
# ---- sırt ----
def lbarfiks():
    a=pullup(20)
    for k in a.keys:k['leg']=(92,4,90,2,165)
    return a
def negatif():
    a=pullup(22);A,B=a.keys;return don_(Anim([B,B,A,A,B],a.props,yaw=a.yaw,n=20),6500)
def gogusbara():
    a=pullup(26);y=205;a.keys[1]=M(a.keys[1],hip=(-19,y-40),torso=-20,elbow=(-.6,-1,.6));return a
def havlu(dur_=False):
    y=205;a=pullup(12,notr=True);d=26
    for k in a.keys:k['hip']=(k['hip'][0],k['hip'][1]-d);h=k['hand'];k['hand']=(h[0],h[1]-d,10)
    a.props=[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])]),*[(4,[(6,[((x,y+1,s*10),1.1),((x,y-d-14,s*10),1.7)]) for x in(-.8,.8)]) for s in(1,-1)]]]
    if dur_:a.el={'*':'notr'};return sabit(a)
    return a
def meadows():
    """bar ucu yerde, tek kolla ucundan çekiş; öndeki dize dayanılır"""
    k=dict(hip=(-30,72),torso=66,head=-16,foot=[(-54,AN+2,16),(14,AN,-14)],toe=[14,0],knee=(1,0,.1));J=omuz_(k);S=J['shL'];r=add(J['knR'],(1,9.6,0))
    def b(J,t):p=(70,5,24);h=J['haL'];u=nrm(sub(h,p));return [('arka',[(3,[(p,1.6),(add(h,u,8),1.6)]),(4,ring(add(h,u,-17),12,u))])]
    return Anim([M(k,hand=[(S[0]+1,S[1]-57,22),r],elbow=[(-1,.4,.3),(-1,-.2,.2)]),M(k,twist=9,hand=[(S[0]-20,S[1]-18,27),r],elbow=[(-1,.5,.6),(-1,-.2,.2)])],[b,floor(-70,85)],yaw=40,)
def dbseal():return degis(sealrow(),db(neu))
def tekayaktarow():
    k=dict(hip=(-8,82),torso=10,foot=[(-26,AN,12),(20,AN,-10)],knee=(1,0,.15));S=omuz_(k)['shL'];r=(14,8,60,-20);F=(95,112,14);return Anim([M(k,twist=-12,arm=[(80,-2,82,-2),r]),M(k,twist=10,hand=[(S[0]+2,S[1]-28,22),omuz_(M(k,arm=r))['haR']],elbow=[(-1,-.3,.4),(-.6,-1,.4)])],[cable(F,to='L'),floor(-50,60)],yaw=38)
def dizpulldown(tek=False,bant=False):
    k=M(DIZ) if not tek else dict(hip=(0,47),foot=[(-34,8,11),(28,AN,-11)],toe=[50,0],knee=(1,-.2,.1));S=ordan(k);F=(26,212,0)
    if tek:r=(14,62,-16);return Anim([M(k,torso=3,hand=[(S[0]+15,S[1]+53,13),r],elbow=[(0,-1,.4),(-.6,-.6,.6)]),M(k,torso=-6,hand=[(S[0]+7,S[1]-4,20),r],elbow=[(-.4,-1,.4),(-.6,-.6,.6)])],[cable((26,212,12),to='L'),floor(-60,60)],yaw=42)
    A,B=M(k,torso=3,hand=(S[0]+14,S[1]+49,27 if not bant else 20),elbow=(-.1,-1,.7)),M(k,torso=-8,hand=(S[0]+9,S[1]-9,30 if not bant else 27),elbow=(-.3,-1,.6));return Anim([A,B],[cable(F) if not bant else cable([(26,212,3),(26,212,-3)],to='LR'),floor(-60,60)],yaw=142 if not bant else 40)
def bantegikrow():return degis(row('notr',w=20),lambda J,t:[('arka',[(3,[(J['haL'],.74),((8,1.4,16),.74)]),(3,[((8,1.4,16),.74),((8,1.4,-16),.74)]),(3,[((8,1.4,-16),.74),(J['haR'],.74)])])])
def kbegikrow():return degis(row('notr',w=20),kb('LR'))
YUZ=dict(hip=(0,13),torso=88,curl=-6,head=-6,leg=(-81,4,-87,3,-10))
def karmelegi():
    o=Anim([M(YUZ,arm=(96,10,98,8)),M(YUZ,arm=(-84,12,-82,8))],[floor(-95,110,60)],yaw=28,pitch=28,n=16)
    def B(k,t):   # kol yere paralel, baş üstünden kalçaya geniş yay
        w=10+158*t;return M(YUZ,arm=(96,w,97,w-3) if w<=90 else (-84,180-w,-83,177-w))
    o.bag=B;return o
def yuzharf(h='y'):
    """yüzüstü Y, T, W: kollar yerden kalkar"""
    a,b={'y':((84,30,86,30),(108,32,110,32)),'t':((0,84,0,84),(180,78,180,78)),'w':((-88,56,88,27),(-107,56,104,27))}[h];k=M(YUZ,curl=0,head=-2);B=M(YUZ,curl=-8);return Anim([M(k,arm=a),M(B,arm=b)],[floor(-95,110,60)],yaw=30,pitch=26)
def yuzucu():
    u,d=(110,10,112,8),(92,8,92,6);U,D_=(-104,4,-106,3,-20),(-84,4,-86,3,-10);k=M(YUZ,curl=-12,head=-8);A,B=M(k,arm=[u,d],leg=[D_,U]),M(k,arm=[d,u],leg=[U,D_]);return don_(Anim([A,B,A],[floor(-95,110)],yaw=28,n=16),1300)
def jefferson():
    h=30;k=dict(foot=(0,h+AN,9),knee=(1,0,.05));K=[]
    for hp,t,c,hd in(((0,88),2,0,0),((-3,88),20,34,22),((-10,87.6),58,44,24),((-15,87),92,40,20)):
        q=M(k,hip=(hp[0],hp[1]+h),torso=t,curl=c,head=hd,arm=(6,4,6,2));K.append(sarkan(M(q,arm=None,hand=(14,60,17))) if 0 else M(q,arm=(10 if t<10 else 4,4,10 if t<10 else 4,2)))
    return Anim(K,[bar(r=9,L=34),box([(-20,h-3,24),(-20,h-3,-24),(16,h-3,24),(16,h-3,-24),(-20,2,24),(-20,2,-24),(16,2,24),(16,2,-24)],r=2,z='arka'),floor(-55,55)],yaw=52,n=16)
def pasif():
    y=205;return Anim([dict(hip=(0,y-115),hand=(0,y,22),elbow=(0,-1,.4),leg=(4,3,-8,2,30),shrug=7)],[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])])]],yaw=140)
def halatrow():a=degis(cablerow(9),halatuc((130,50,0),24));a.el={'*':'kavra'};return a
def halkarow():
    a=askirow();n=lambda h,w:(h[0]+9*math.cos(w*math.pi/6),h[1]+9+9*math.sin(w*math.pi/6),h[2]);F=(92,238)
    a.props=[lambda J,t:[(4,[(3,[((*F,s*8),.7),(n(J['ha'+q],3),.7)])]+[(3,[(n(J['ha'+q],w),1.4),(n(J['ha'+q],w+1),1.4)]) for w in range(12)]) for q,s in(('L',1),('R',-1))],floor(-55,100)];return a
def bantgoodm():
    """lastik ayakların altından önden yukarı çıkar, omuzların üstünden ensenin arkasına dolanır"""
    a=goodm()
    def b(J,t):
        u=nrm(sub(J['nek'],J['wai']));f=nrm((u[1],-u[0],0));e=add(add(J['nek'],f,-8.6),u,-2);o=[(3,[(add(e,(0,0,-6)),.74),(add(e,(0,0,6)),.74)])]
        for s,q in((1,'L'),(-1,'R')):
            S=J['sh'+q];S=(S[0],S[1],s*12);P=[add(e,(0,0,s*6)),add(add(S,u,8.4),f,-3),add(add(S,u,6.4),f,6.4),add(add(S,u,-4),f,10.6),(13,1.6,s*13)];o+=[(3,[(x,.74),(y,.74)]) for x,y in zip(P,P[1:])]
        return [(5,o+[(3,[((13,1.6,13),.74),((13,1.6,-13),.74)])])]
    a.props=[b,floor(-50,55)]
    for k in a.keys:k['foot']=(3,AN,13)
    def el(k,t):   # yumruklar omuzların önünde lastiği tutar
        J=omuz_(k);u=nrm(sub(J['nek'],J['wai']));f=nrm((u[1],-u[0],0));p=add(add(mid(J['shL'],J['shR']),u,-4),f,11.4);return M(k,hand=(p[0],p[1],13),elbow=(-u[0]-.2*f[0],-u[1]-.2*f[1],.5))
    a.bag=el;a.el={'*':'kavra'};return a
# ---- omuz ----
def bradford():
    k=M(SEAT,hip=(0,51));f,g=dict(hand=(16,114,27),elbow=(.2,-1,.6)),dict(hand=(-15,122,31),elbow=(0,-1,1));o,t,r=dict(hand=(13,98,26),elbow=(.25,-1,.45)),dict(hand=(2,129,28),elbow=(.1,-1,.9)),dict(hand=(-8,103,33),elbow=(-.12,-1,1.1));return don_(Anim([M(k,o),M(k,f),M(k,t),M(k,g),M(k,r),M(k,g),M(k,t),M(k,f),M(k,o)],[bar(),bench(-12,20),floor()],yaw=48,n=24),4200)
def notron():
    a=raise_('on');a.props=[db(neu)]+a.props[1:];return a
def tekkabloon():
    a=raise_('on','cable',one=True);r=(2,8,4,6);return a
def halo():
    """kulpundan ters tutulan kettlebell başın çevresinde tam tur"""
    K=[]
    for i in range(17):
        b=2*math.pi*i/16;x,z=23*math.cos(b)+1,25*math.sin(b);y=151+14*max(0,-math.cos(b))+22*math.sin(b)**2;e=[lerp(lerp((.7,-.7,1),(.8,.6,.6),(1-math.cos(b))/2),(.4,1,.15),max(0,-q*math.sin(b))) for q in(1,-1)]
        K.append(dict(hip=(0,89),hand=[(x,y,z+6.4),(x,y,z-6.4)],elbow=e))
    o=don_(Anim(K+K[-2::-1],[lambda J,t:(lambda h:[(10,[(3,[(add(h,(0,-5,-6)),1.5),(add(h,(0,-5,6)),1.5)]),(3,[(add(h,(0,-5,-6)),1.5),(add(h,(0,6,-6)),1.7)]),(3,[(add(h,(0,-5,6)),1.5),(add(h,(0,6,6)),1.7)]),(4,[(add(h,(0,12,0)),8.6)])])])(mid(J['haL'],J['haR'])),floor()],yaw=-40,n=64),7200);o.el={'*':'gevsek'};return o
def tersgulle(cift=False):
    """gülle yukarıda dengede: kulp avuçta, gülle elin üstünde"""
    a=press('db',one=True);return degis(a,kb('L',lambda J,q:(0,1,0)))
def ciftkbpress():
    a=press('db');return degis(a,kb('LR',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.75,0,.55 if q=='L' else -.55))))
def egimliy():
    k=dict(hip=(-30,74),torso=48,foot=(-50,AN,12),toe=34);return Anim([M(k,arm=(4,6,4,4)),M(k,arm=(128,26,130,24))],[db(),box([(-14,72,13),(-14,72,-13),(16,102,13),(16,102,-13)]),post(0,84),floor(-60,45)],yaw=40)
def yandisrot():
    """sol yan yatış, üst kol kaburgaların üstünde; ön kol karnın önünden yukarı döner"""
    k=yankol(yanyat(18,80,(-14,4,-46),(-14,12.6,-46),headlean=-4,bilekac=85));K=lambda w:{x:y for x,y in M(k,hand=[k['hand'][0],None],arm=[None,(0,80,90+w,0)],duz=[1,0],elbow=[k['elbow'][0],(0,1,0)]).items()}
    return Anim([K(-22),K(12),K(46)],[db((0,0,1),side='R',r=4.4,L=6),floor(-40,55,90)],yaw=-80,pitch=16)
def trapcubuk():return deadlift(trap=True).props[0]
def trapsilk():
    k=dict(hip=(0,88),arm=(2,9,4,6));return Anim([M(k,shrug=-1),M(k,shrug=9)],[trapcubuk(),floor()],yaw=50)
def arkasilk():
    k=dict(hip=(0,88),arm=(-15,8,-13,5));return Anim([M(k,shrug=-1),M(k,shrug=8)],[bar(),floor()],yaw=140)
def smitharkasilk():
    a=arkasilk();X=solve(a.keys[0])['haL'][0];a.props[0]=bar(L=60,at=lambda J:(X,J['haL'][1],0));a.props.insert(1,rail(X));return a
def ustsilk():
    k=dict(hip=(0,89),arm=(178,22,180,20));return Anim([M(k,shrug=-3),M(k,shrug=6)],[bar(),floor()],yaw=48)
def otursilk():
    k=M(SEAT,hip=(0,51),arm=(2,8,4,6));return Anim([M(k,shrug=-1),M(k,shrug=9)],[db((1,0,0)),bench(-14,20),floor()],yaw=50)
def kureksinav():
    a=pushup(w=20);A=a.keys[0];h=A['hip'];B=M(A,hip=(h[0]+.6,h[1]-1.4),torso=A['torso']+2.6,elbow=(-1,0,.2));A=M(A,hip=(h[0]-.4,h[1]+1.4),torso=A['torso']-1.6,curl=5,elbow=(-1,0,.2));a.keys=[A,B];return a
def direksiyon():
    k=dict(hip=(0,88));K=[]
    for s in(-1,0,1,0,-1):
        b=rad(62*s);K.append(M(k,hand=[(53,132+13*math.sin(b),13*math.cos(b)),(53,132-13*math.sin(b),-13*math.cos(b))],elbow=(0,-1,.5)))
    return don_(Anim(K,[lambda J,t:[(12,[(4,ring(mid(J['haL'],J['haR']),13,(1,0,0)))])],floor()],yaw=-42,n=16),3200)
def boyunplaka(arka=False):
    """havluya sarılı plaka alında (ya da başın arkasında) durur, iki el kenarından tutar; baş, sehpanın ucundan dışarıdadır"""
    k=dict(hip=(8,52),torso=-90,foot=(50,AN,18),knee=(.2,1,.25)) if not arka else dict(hip=(-20,58),torso=90,foot=(-102.4,64,10),knee=(0,-1,0),toe=80);s=-1 if arka else 1
    def yer(J):   # plakanın ortası ve eksenleri
        c,d=basta(J,165.2,16.6) if not arka else basta(J,161,-13.8);n=(d[1],-d[0],0);v,w=(add(d,n,-.14),add(n,d,.14)) if not arka else (d,n);return c,nrm(v),nrm(w)
    def G(q,t):c,v,w=yer(omuz_(q));return M(q,hand=(c[0],c[1],8.2 if not arka else 9.4),elbow=(.2*s,.2 if not arka else -.2,1))
    def P(J,t):
        c,v,w=yer(J);h=add(add(c,w,-2.9*s),v,-2.8 if not arka else 0);return [(9,[silindir(add(c,w,-1.2),add(c,w,1.2),7.4 if not arka else 8.6),(7,[(add(add(h,v,i*2.6),EN,j*6.4),1.5) for i in(1,-1) for j in(1,-1)])])]
    o=Anim([G(M(k,head=h),0) for h in((-14,34) if not arka else (38,-16))],[P]+([bench(-36,22,43),floor(-95,65)] if not arka else [bench(-70,26,46),floor(-105,80)]),yaw=38);o.bag=G;return o
# ---- kol ----
def garson():
    """tek dambıl dik, üst başı iki avuç üstünde"""
    a=curl('notr');A,B=a.keys;A=M(A,arm=(8,-6,30,-14));B=M(B,arm=(14,-6,132,-14));a.keys=[A,B];return degis(a,lambda J,t:(lambda h:[(12,[silindir(add(h,(0,5.5,0)),add(h,(0,1.5,0)),6),(3,[(add(h,(0,1.5,0)),1.5),(add(h,(0,-12,0)),1.5)]),silindir(add(h,(0,-11,0)),add(h,(0,-15,0)),6)])])(mid(J['haL'],J['haR'])))
def yirmibir():
    a=curl('bar');A,B=a.keys;m=M(A,arm=lerp(A['arm'],B['arm'],.5));return don_(Anim([A,m,A,m,B,m,B,A],a.props,yaw=a.yaw,n=28),8400)
def kbcurl():return degis(curl('notr'),kb('LR',lambda J,q:(0,-1,0)))
def banthammer():return degis(curl('notr'),cable([(0,2,8),(0,2,-8)],to='LR'))
def caprazext():
    """çapraz kablo: her el karşı taraftaki yüksek makarayı tutar, kollar yana açılır"""
    k=dict(hip=(0,88),torso=4);return Anim([M(k,arm=(20,34,120,-78)),M(k,arm=(6,38,6,42))],[cable([(8,195,-58),(8,195,58)],to='LR'),floor(-45,45,60)],yaw=-24)
def kbustext():
    """iki yumruk kulpun üst demirini yan yana kavrar, top başın arkasında sarkar"""
    a=ustext('bar');k=[solve(q) for q in a.keys];a.keys=[{**{x:y for x,y in q.items() if x!='arm'},'hand':(J['haL'][0],J['haL'][1]-.8,4.6),'elbow':(.25,1,.35)} for q,J in zip(a.keys,k)]
    def f(J,t):
        h=mid(J['haL'],J['haR']);d=nrm((-.35,-1,0));o=[cubuk(add(h,EN,-8),add(h,EN,8),1.6)]
        for s in(1,-1):o.append((3,[(add(h,EN,s*8),1.6),(add(add(h,EN,s*6.4),d,9),1.8)]))
        return [(12,o+[(4,[(add(h,d,15.4),9.4)])])]
    return degis(a,f)
def halatustext():
    a=ustext('cable');k=[M(q,arm=(q['arm'][0],8,q['arm'][2],-6 if i==0 else 2)) for i,q in enumerate(a.keys)];a.keys=k;return degis(a,halatuc((-46,5,0),22))
def agirliksizext():
    """bara yaslanıp dirsekten bükülerek alnı bara yaklaştırma"""
    y=92;K=[]
    def G(t):q=rad(t);return dict(hip=(-62+83*math.cos(q),14+83*math.sin(q)),torso=90-t,foot=(-62,14.5,8),toe=66,knee=(0,-1,0))
    A=G(52);S=ordan(A);x=S[0]+math.sqrt(KOL**2-(S[1]-y)**2-25);B=G(40.5);return Anim([M(A,hand=(x,y,16),elbow=(.4,-1,.2)),M(B,hand=(x,y,16),elbow=(.8,-.6,.2))],[lambda J,t:[('arka',[(3,[((x,y,-60),1.7),((x,y,60),1.7)])])],rail(x,58,y+18),floor(-85,75)],yaw=34)
def kablobilek():return degis(bilek(),cable((80,6,0)))
# ---- bacak ----
def smithon():
    a=squat('onbar');X=8
    def G(k,t=0):
        for _ in range(3):k=M(k,hip=(k['hip'][0]+X-solve(k)['haL'][0],k['hip'][1]));k=onraf(k)
        return k
    a.keys=[G(k) for k in a.keys];a.bag=G;return kopya(a,props=[bar(r=18,L=60),rail(X)]+list(a.props)[1:])
def dbon(kb_=False):
    a=squat('onbar')
    for k in a.keys:barsiz(k);S=ordan(k);k.update(hand=(S[0]+8,S[1]+8,20) if not kb_ else (S[0]+13,S[1]+3,15),elbow=(.6,-1,.7) if not kb_ else (.5,-1,.6))
    return degis(a,db(neu) if not kb_ else kb('LR',lambda J,q:(add(nrm(sub(J['el'+q],J['ha'+q])),(-.35,0,1.1 if q=='L' else -1.1)),(1,0,0))))
def topukhalter():
    a=squat('bar',w=11,torso=26,d=46)
    for k in a.keys:k.update(foot=(0,AN+4,11),toe=16,hip=(k['hip'][0]+3,k['hip'][1]+4))
    return ekle(a,box([(-9,4.5,18),(-9,4.5,-18),(9,.8,18),(9,.8,-18),(-9,.8,18),(-9,.8,-18)],r=.8,z=-1200))
def traprdl():
    A=dict(hip=(0,88),torso=0,hand=(0,76,25),elbow=(-1,0,.1));B=dict(hip=(-25,82),torso=66,head=-20,hand=(0,44,25),elbow=(-1,0,.1),knee=(1,0,.1));o=Anim([sarkan(A,0),sarkan(B,0)],[trapcubuk(),floor(-50,50)],yaw=38);o.bag=lambda k,t:sarkan(k,0);return o
def kbrdl():
    A=dict(hip=(0,88),torso=0,hand=(18,77,4.5),elbow=(-1,0,.1));B=dict(hip=(-25,82),torso=70,head=-20,hand=(18,44,4.5),elbow=(-1,0,.1),knee=(1,0,.1));X=lambda t:21-11*t;o=Anim([sarkan(A,X(0)),sarkan(B,X(1))],[kb(),floor(-50,50)],yaw=-38);o.bag=lambda k,t:sarkan(k,X(t));return o
def smithbulgar():
    a=lunge('bar','bulgar');bx=lambda k:BACK(omuz_(k))[0];X=bx(a.keys[1])
    for i in range(3):
        for k in a.keys:k['hip']=(k['hip'][0]+X-bx(k),k['hip'][1])
    a.keys=[sirtel(k) for k in a.keys];a.props=[bar(r=16,L=60,at=lambda J:(X,BACK(J)[1],0)),rail(X)]+list(a.props)[1:];return sirtbar(a)
def gobletlunge():
    a=lunge('none','arka')
    for i,k in enumerate(a.keys):
        k.pop('arm',None);S=ordan(k);k.update(hand=(S[0]+17,S[1]-14,5),elbow=(.2,-1,.35))
    return ekle(a,dikdb(4))
def onyuksek():
    """ön ayak basamakta split squat"""
    h=14;a=lunge('db','sabit')
    for k,d in zip(a.keys,(h-4,h-8)):k['foot']=[(34,AN+h,8),(-42,14,-8)];k['hip']=(k['hip'][0]+(4 if d<8 else 0),k['hip'][1]+d*.6)
    return ekle(a,box([(16,h-3,14),(16,h-3,-4),(58,h-3,14),(58,h-3,-4),(16,2,14),(16,2,-4),(58,2,14),(58,2,-4)],r=2,z='arka'))
def dizstepup():
    a=stepup();h=36;K=a.keys;K[-1]=M(K[-1],foot=[(26,h+AN,8),(48,h+52,-9)],toe=[0,14],hip=(24,h+88));a.keys=K;a.props=list(a.props);return a
def kutupistol():
    a=pistol();h=46;a.keys[1]=M(a.keys[1],hip=(-28,56),torso=34,foot=[(0,AN,6),(48,24,-9)],toe=[0,-30]);return ekle(a,box([(-56,h-5,20),(-56,h-5,-20),(-24,h-5,20),(-24,h-5,-20),(-56,2,20),(-24,2,20),(-56,2,-20),(-24,2,-20)],r=2,z='arka'))
def patensquat():
    A=dict(hip=(0,88),foot=[(0,AN,6),(-18,26,-9)],toe=[0,40],knee=[(1,0,.1),(1,-.2,.05)],arm=(10,6,20,2));B=dict(hip=(-20,50),torso=46,head=-18,foot=[(0,AN,6),(-60,22,-9)],toe=[0,60],knee=[(1,0,.1),(1,-.9,.05)],arm=(76,6,84,2));return Anim([A,B],[floor(-75,55)],yaw=38)
def dbsumo(p='db'):
    a=deadlift(sumo=True);b=[]
    for i,k in enumerate(a.keys):k['hand']=(k['hand'][0],k['hand'][1],10 if p=='db' else 4.5);b.append(k)
    X=(lambda t:8+11*t) if p=='db' else (lambda t:6+15*max(0,t*1.3-.3));m=len(b)-1;a.keys=[sarkan(k,X(i/m)) for i,k in enumerate(b)];a.bag=lambda k,t:sarkan(k,X(t));return degis(a,db((1,0,0)) if p=='db' else kb())
def bantthrust(yer=False):
    a=thrust('none',not yer)
    return ekle(a,dizbant())
def bantmidye():return ekle(yanbacak('midye'),dizbant(r=9.3))
def dizkaldir(kablo=False):
    k=dict(hip=(0,89.6),arm=[(30,24,80,20),(30,24,80,20)]);s=(0,3,0,3,90);b=(100,3,4,2,92);A,B=M(k,leg=[(-8,3,-14,2,80) if kablo else s,s]),M(k,leg=[b,s]);h=solve(A)['haR'];q=[cable((-80,8,9),to='anL')] if kablo else [];return Anim([A,B],q+[direk(h[0],h[2]),floor(-85,55)],yaw=-42)
def bantlegcurl():
    """direğe bağlı lastik iki bileğin arkasından dolanır"""
    k=dict(hip=(0,52),torso=-4,hand=(-4,48,19),elbow=(-1,0,.3))
    def b(J,t):
        a={q:add(J['an'+q],nrm(sub(J['kn'+q],J['an'+q])),6) for q in 'LR'};g=nrm(sub(J['an'+'L'],J['toL']));P=[(112,24,0),add(a['L'],(0,0,5.2)),add(add(a['L'],g,5.4),(0,0,1)),add(add(a['R'],g,5.4),(0,0,-1)),add(a['R'],(0,0,-5.2)),(112,24,0)];return [('arka',[(3,[(x,.74),(y,.74)]) for x,y in zip(P,P[1:])])]
    return Anim([M(k,leg=(88,4,64,2,150)),M(k,leg=(88,4,-24,2,60))],[b,bench(-18,24),post(114,60),floor(-40,125)],yaw=38)
def kayarcurl():
    S=(-50,8)
    def K(fx,hy):a=math.asin(max(0,(hy-10.5)/51));return dict(hip=(S[0]+48*math.cos(a),hy),torso=-90-math.degrees(a),head=5+math.degrees(a),foot=(fx,9 if fx>50 else 7,9),toe=-50 if fx>50 else -14,knee=(.1,1,.1))
    return Anim([yerkol(K(*q),20) for q in((78,14),(56,24),(31,36))],[lambda J,t:[('arka',[(4,[((J['hl'+q][0]+x,1.2,(9 if q=='L' else -9)+z),.8) for x in(-6,6) for z in(-5,5)])]) for q in 'LR'],floor(-85,100)],yaw=34)
def yuruyenkopru():
    k=dict(torso=-122,head=30,knee=(.2,1,.1));K=[]
    for l,r,h in((40,40,36),(54,40,35),(54,58,32),(70,58,28),(70,74,23),(54,74,28),(54,56,32),(40,56,35),(40,40,36)):
        a=math.asin((h-10)/48);K.append(M(k,hip=(-44+48*math.cos(a),h),torso=-90-math.degrees(a),head=14+math.degrees(a),foot=[(l,8 if l>50 else AN,11),(r,8 if r>50 else AN,-11)],toe=[-34 if l>50 else 0,-34 if r>50 else 0]))
    return don_(Anim([yerkol(k) for k in K],[floor(-85,100)],yaw=34,n=24),6400)
def pogo():
    y=lambda h,toe:dict(hip=(0,88+h),foot=(0,AN+3+h,8),toe=toe,arm=(10,8,70,2),knee=(1,0,.1));return don_(Anim([y(0,12),y(6,30),y(15,46),y(6,30),y(0,12)],[floor()],yaw=48,n=16),620)
def kopenhag():
    """üstteki ayak sehpada, alttaki bacak havada yan duruş"""
    K=[]
    for hp,y in((30,13),(41,24)):
        G=lambda l:yanyat(hp,l,(9,y,-74),(0,46,-80),kn=(1,-.2,0),knR=(1,.2,0));a,b=50,100
        for _ in range(24):   # omuz dirseğin tam üstünde
            m=(a+b)/2
            if omuz_(G(m))['shL'][1]>4.6+UA:a=m
            else:b=m
        k=G(m);J=omuz_(k);S=J['shL'];R_=J['shR'];K.append((k,S,R_,hp))
    z=K[1][1][2];o=[]
    for k,S,R_,hp in K:e=z-S[2];o.append(M(k,hip=(0,hp,e),hand=[(26,5,z),(R_[0]+16,hp+10,R_[2]+e-22)],duz=[1,0],parmak=(1,0,0),elbow=[(-1,-1,0),(.2,.4,-1)]))
    return Anim(o,[box([(-14,38,-68),(16,38,-68),(-14,38,-108),(16,38,-108)],r=2.6),post(-12,36,-104),post(14,36,-104),post(14,36,-72),post(-12,36,-72),floor(-35,45,110)],yaw=-78,pitch=14)
def yanic():
    """alttaki düz bacak kalkar; üstteki ayak önde yerde"""
    A=yankol(yanyat(18,80,(0,4,-82),(34,7,-22),knR=(.6,1,0),headlean=-4));B=M(A,foot=[(0,28,-78),(34,7,-22)]);return Anim([A,B],[floor(-35,55,95)],yaw=-80,pitch=16)
def topsikma():
    k=yerkol(dict(hip=(0,10),torso=-90,foot=(38,AN,12)),16)
    def K(z):   # diz ekleminin yana uzaklığı
        a,b=0,1.2
        for _ in range(20):
            m=(a+b)/2
            if solve(M(k,knee=(.2,1,m)))['knL'][2]<z:a=m
            else:b=m
        return M(k,knee=(.2,1,m))
    return Anim([K(16.4),K(14.6)],[ball(r=9.6,at=lambda J:add(mid(J['knL'],J['knR']),(-3,-1,0))),floor(-85,60)],yaw=-52,pitch=18)
def ustswing():
    a=swing();a.keys=[a.keys[0],a.keys[1],M(a.keys[1],torso=0,arm=(174,-2,178,-12))];a.n=12;return a
def yildiz():
    A=dict(hip=(-18,62),torso=30,head=-10,foot=(0,AN,10),toe=0,knee=(1,0,.3),arm=(30,4,50,-10));P=dict(hip=(0,96),torso=4,foot=(0,16,11),toe=46,knee=(1,0,.2),arm=(20,50,20,50));U=dict(hip=(0,118),foot=(0,42,44),toe=40,tout=20,knee=(1,0,.4),arm=(178,42,178,40));return don_(Anim([A,P,U,P,A],[floor(-45,45,55)],yaw=68,n=20),1700)
def kurbagazip():
    A=dict(hip=(-16,36),torso=44,head=-18,foot=(0,AN+1,20),toe=4,tout=26,knee=(1,0,1),hand=(16,16,5),elbow=(0,-.4,1));P=dict(hip=(0,97),torso=8,foot=(0,16,18),toe=46,tout=20,knee=(1,0,.4),hand=(26,96,12),elbow=(-.4,-.6,1));U=dict(hip=(0,114),torso=2,foot=(0,34,16),toe=54,tout=16,knee=(1,0,.3),hand=(20,176,14),elbow=(.2,-.4,1));return don_(Anim([A,P,U,P,A],[floor()],yaw=42,n=24),1900)
# ---- karın ----
def ayiplank():return Anim([dict(hip=(-16,50),torso=80,head=-14,duz=1,hand=(31,5,16),elbow=(-1,0,.2),foot=(-50,14,9),toe=55,knee=(1,-.7,0))],[floor(-75,60)],yaw=30)
def plankjack():
    g,sx=duzgovde();k=M(g,hand=(sx+2,5,20),elbow=(-1,0,.1),duz=1);f=k['foot'];O=M(k,foot=(f[0],f[1]+5,20),hip=(k['hip'][0],k['hip'][1]+2.5));return don_(Anim([k,O,M(k,foot=(f[0]+3,f[1],36)),O,k],[floor(-95,75,45)],yaw=28,n=16),1100)
def dirsekel():
    """dirsek plankından yüksek planka, kollar sırayla"""
    P=onkolda(govde(7.6),20,head=-4);g,sx=duzgovde();e=P['hand'][0];lo,hi=(e,5,20),(sx+2,5,20);ara=((e+sx+2)/2,14,20);O=govde(9.8);n=yanlis;ke,kh=(-1,-1,.1),(-1,0,.2)
    A=M(P,hand=[lo,n(lo)],elbow=[ke,ke]);D_=M(g,hand=[hi,n(hi)],duz=1,elbow=[kh,kh],head=-4)
    U=M(P,hand=[ara,n(lo)],elbow=[kh,ke],twist=-5);B=M(O,hand=[hi,n(lo)],duz=1,elbow=[kh,ke],twist=-14,head=-4);V=M(O,hip=(O['hip'][0],O['hip'][1]+3),torso=O['torso']-1.4,hand=[hi,n(ara)],duz=1,elbow=[kh,kh],twist=-9,head=-4)
    return don_(Anim([A,U,B,V,D_,D_,cevir(V),cevir(B),cevir(U),A],[floor(-95,75)],yaw=30,n=36),5200)
def plankbacak():
    g,sx=duzgovde();k=M(g,hand=(sx+2,5,20),elbow=(-1,0,.1),duz=1);f=k['foot'];n=(f[0],f[1],-f[2]);u=(f[0]-3.4,f[1]+21,f[2]);A=M(k,foot=[f,n]);return don_(Anim([A,M(k,foot=[u,n],toe=[78,k['toe']]),A,M(k,foot=[f,yanlis(u)],toe=[k['toe'],78]),A],[floor(-95,75)],yaw=30,n=20),4200)
def topkaristir():
    """ön kollar topta, dirsekler küçük daire çizer"""
    K=[];B=(38,27)
    for i in range(9):
        b=2*math.pi*i/8;x,z=5*math.cos(b),5*math.sin(b);k=govde(27);S=ordan(k);K.append(M(k,foot=(k['foot'][0],k['foot'][1],14),hand=[(S[0]+25+x,60,6+z),(S[0]+25+x,60,-6+z)],elbow=(-1,-1,.4)))
    X=ordan(govde(27))[0]+12;return don_(Anim(K,[lambda J,t:[('arka',[(4,[((X+mid(J['haL'],J['haR'])[0]-ordan(govde(27))[0]-25,28,mid(J['haL'],J['haR'])[2]),27)])])],floor(-95,85)],yaw=30,n=16),3000)
def toprollout():
    """dizler yerde, ön kollar topta; gövde dizden omza düz uzar, top ön kolun altında yuvarlanır"""
    K=[];X=lambda t:66+28*t
    for t in(0,.5,1):
        w=-6+52*t;e=(36+56*t,58);a,b=20,88
        g=lambda m:dict(hip=(-14+42*math.sin(rad(w)),5.5+42*math.cos(rad(w))),torso=m,leg=(-w,4,-90,2,-10));r=lambda S:math.hypot(S[0]-e[0],S[1]-e[1])
        m=min((a+(b-a)*i/200 for i in range(201)),key=lambda m:abs(r(omuz_(g(m))['shL'])-25.6));K.append(M(g(m),head=-14,hand=(e[0]+31,57.5-1.5*t,6),elbow=(.2,-1,.35)))
    return Anim(K,[lambda J,t:[('arka',[(4,[((X(t),27,0),26)])])],floor(-60,130)],yaw=32,n=12)
def ayaktateker():
    """bacak hep düz; tekerlek ilerledikçe topuk kalkar, beden yere paralel uzanır"""
    K=[];xT=-46
    for a,t,c,p in((80,136,8,4),(62,122,8,18),(42,108,8,38),(24,92,4,58),(11,80,0,72)):
        f=ucta(xT,0,p);k=dict(hip=(f[0]+82.7*math.cos(rad(a)),f[1]+82.7*math.sin(rad(a))),torso=t,curl=c,head=-8,foot=(*f,9),toe=p,tout=0,knee=(.2,-1,0));S=solve(k)['shL'];k['hand']=(S[0]+math.sqrt(max(9,58.6**2-(S[1]-14)**2-(S[2]-10)**2)),14,10);k['elbow']=(-.2,-.6,.4);K.append(k)
    return Anim(K,teker().props[:1]+[floor(-85,150)],yaw=30,n=16)
def toppike():
    a=topcek();a.props=list(a.props);A=a.keys[0];S=ordan(A);K=[A]
    for q in(38,64):
        h=(S[0]-47*math.cos(rad(q)),S[1]+47*math.sin(rad(q)));x=h[0]-math.sqrt(82.4**2-(h[1]-57)**2);K.append(M(A,hip=h,torso=90-math.degrees(math.atan2(S[1]-h[1],S[0]-h[0])),head=-4,foot=(x,57,7),toe=150,bilekac=30,knee=(1,-.2,.05)))
    a.keys=K;a.n=14;a.props[0]=lambda J,t:[('arka',[(4,[((lerp(-58,-37.5,t),26,0),26)])])];return a
def silecek():
    """sırtüstü, dik bacaklar iki yana iner"""
    k=dict(hip=(0,12),torso=-90);K=[]
    for w in(-1,0,1):
        b=52*w;ax=(0,-math.sin(rad(b*.5)),math.cos(rad(b*.5)));K.append(M(k,hip=(0,10.5+3*abs(w)),hipaxis=ax,leg=[(172,b+3,172,b+2,250),(172,-b+3,172,-b+2,250)]))
    K=[yerkol(k,86) for k in K];return don_(Anim([K[0],K[1],K[2],K[1],K[0]],[floor(-80,55,75)],yaw=-30,pitch=30,n=20),4200)
def tuckup():
    return Anim([dict(hip=(0,10),torso=-90,curl=10,head=6,arm=(256,6,258,4),leg=(100,3,98,2,160)),dict(hip=(0,10),torso=-30,curl=14,head=6,arm=(92,14,96,10),leg=(146,4,50,2,130))],[floor(-95,95)],yaw=32)
def kelebekmekik():
    f=dict(foot=(32,5.2,3.5),tout=0,knee=(.1,.5,1));U=dict(f,hip=(0,10),torso=26,curl=16,head=8);U['arm']=kolaci(solve(M(U,hand=(43,12,5),elbow=(-.2,-.3,1))));return Anim([dict(f,hip=(0,10),torso=-90,curl=2,arm=(256,8,258,4)),dict(f,hip=(0,10),torso=-46,curl=22,head=6,arm=(120,6,116,4)),U],[floor(-95,60,55)],yaw=36,pitch=18,n=12)
def askicapraz():
    a=aski();A,B=a.keys;A=M(A,hipaxis=(0,0,1));c=lambda s:M(B,hipaxis=(-.55*s,.12*s,1),curl=16,leg=[(118,4+s*-12,20,2),(118,4+s*12,20,2)]);return don_(Anim([A,c(1),A,c(-1),A],a.props,yaw=38,n=24),5200)
def ayaktakablocrunch():
    def K(t,c,h):
        k=dict(hip=(-6-t*.12,87),torso=t,curl=c,head=h,knee=(1,0,.2),foot=(0,AN,13));J=solve(M(k,arm=(0,5,4,4)));H=J['he1'];k.update(hand=(H[0]+9,H[1]+5,13.5),elbow=(.6,-1,.5));return k
    return Anim([K(4,4,8),K(24,46,20)],[halatuc((44,222,0),20),floor(-55,60)],yaw=38)
def ayaktacapraz():
    k=dict(hip=(0,89.6));d=(0,3,0,2,90);y=(108,-4,10,2,95);e=kafael(M(k,arm=(0,5,4,4)),13);e={x:v for x,v in e.items() if x!='arm'}
    def Y(s):q=M(k,torso=8,curl=22,head=6,twist=-s*30,leg=[d,y] if s<0 else [y,d]);r=kafael(M(q,arm=(0,5,4,4)),13);return {x:v for x,v in r.items() if x!='arm'}
    A=M(e,leg=[d,d]);o=don_(Anim([A,Y(-1),A,Y(1),A],[floor()],yaw=-34,n=20),2600);o.bag=lambda q,t:kafael(q,13);return o
def vakum():return Anim([dict(hip=(0,88),torso=6,hand=(4,97,23),elbow=(-.6,.1,1)),dict(hip=(0,88),torso=8,curl=6,hand=(4,97,23),elbow=(-.6,.1,1))],[floor()],yaw=-40)
def sehpabacak():
    k=dict(hip=(6,53),torso=-90,hand=(1,44,17),elbow=(-1,-.2,.6));return Anim([M(k,leg=(84,3,84,2,140)),M(k,leg=(174,3,174,2,240))],[bench(-68,12,43),floor(-85,95)],yaw=-34)
def ayakdokun():
    k=dict(hip=(0,10),torso=-90,leg=(178,3,178,2,266));return Anim([M(k,arm=(178,6,180,2),head=2),M(k,curl=36,head=10,arm=(150,4,154,0))],[floor(-85,60)],yaw=32)
def toptadonus():
    a=don('yatay')
    for k in a.keys:h=mid(*k['hand']);d=nrm((h[0],0,h[2]));k['hand']=[(h[0]-9*d[2]*s,h[1],h[2]+9*d[0]*s) for s in(1,-1)]   # eller topun iki yanında
    return degis(a,ball(r=10))
def pelvik():
    k=dict(torso=-90,foot=(38,AN,11),knee=(.2,1,.1));return Anim([yerkol(M(k,hip=(0,11.5)),16),yerkol(M(k,hip=(0,14),torso=-95,curl=6,head=2),16)],[floor(-85,60)],yaw=32)
# ---- tüm vücut, kardiyo ----
def dbswing():
    a=swing();return degis(a,lambda J,t:(lambda h,d:[(12,[silindir(add(h,d,-1),add(h,d,3),6),(3,[(add(h,d,3),1.5),(add(h,d,14),1.5)]),silindir(add(h,d,13),add(h,d,17),6)])])(mid(J['haL'],J['haR']),nrm(sub(mid(J['haL'],J['haR']),mid(J['elL'],J['elR'])))))
def sumocek():
    a=dbsumo('kb');k=a.keys;X=lambda t:6+13*max(0,t*1.3-.3);B=k[-1];U=M(B,hip=(0,90),foot=(0,9,32),toe=16,hand=(20,130,4.5),elbow=(-.1,.5,1));KK=[*k,U];n=len(KK)-1;o=Anim(KK,[kb('mid',lambda J,q:(0,-1,0)),floor(-50,50)],yaw=-42,n=21);m=2/3
    o.bag=lambda q,t:M(sarkan(q,X(min(1,t/m))),elbow=(-.1,.2,1)) if t<=m+1e-6 else M(q,elbow=lerp((-.1,.2,1),(-.1,.5,1),(t-m)/(1-m)));return o
def ontasi(p='goblet'):
    a=tasi();K=[]
    for k in a.keys:
        k={x:v for x,v in k.items() if x!='arm'};S=ordan(k)
        K.append(M(k,hand=(S[0]+17,S[1]-14,5),elbow=(.2,-1,.35)) if p=='goblet' else M(k,hand=(S[0]+10,S[1]+2,14),elbow=(.5,-1,.35)) if p=='kb' else M(k,arm=(42,2,112,-22)))
    a.keys=K;q={'goblet':dikdb(4),'kb':kb('LR',lambda J,q:(add(nrm(sub(J['el'+q],J['ha'+q])),(-.35,0,1.1 if q=='L' else -1.1)),(1,0,0))),'zer':bar(r=14,at=lambda J:add(mid(J['elL'],J['elR']),(.5,6.4,0)))}[p];a.props=[q,floor(-45,45)];return a
def tekusttasi():
    a=tasi()
    for k in a.keys:k['arm']=[(178,7,180,3),(10,14,16,8)]
    return degis(a,kb('L',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.75,0,.55))))
def yengec():
    """eller arkada, kalça havada; karşı el ve ayak birlikte adım atar"""
    def K(a,b,c,d,e=0,g=0):return dict(hip=(0,34),torso=-38,head=20,duz=1,hand=[(a,5+e,20),(b,5+g,-20)],elbow=(-1,.1,.4),parmak=(.4,0,1),foot=[(c,AN+g,12),(d,AN+e,-12)],knee=(.2,1,.15))
    A,B=K(-32,-44,48,36),K(-44,-32,36,48);return don_(Anim([A,K(-38,-38,42,42,0,8),B,K(-38,-38,42,42,8,0),A],[floor(-75,70)],yaw=-36,n=16),1500)
def hizliayak():
    k=dict(hip=(-10,76),torso=24,head=-8,knee=(1,0,.3),arm=(36,10,96,-6));A,B=M(k,foot=[(0,17,17),(0,AN+3,-17)],toe=[20,14]),M(k,foot=[(0,AN+3,17),(0,17,-17)],toe=[14,20]);return don_(Anim([A,B,A],[floor()],yaw=40,n=10),420)
def yerindeyuru():
    """bir ayak hep yerde: diz iner, iki ayak yere basar, öbür diz kalkar"""
    d=(0,3,-2,2,90);u=(78,3,2,2,92);k=dict(torso=2,hip=(0,88));a,b=(30,6,100,-4),(-26,8,30,2);m=(2,8,64,0);n=(16,5,-34,2,56);K=[M(k,leg=[u,d],arm=[b,a]),M(k,leg=[n,d],arm=[lerp(b,m,.6),lerp(a,m,.6)]),M(k,leg=[d,d],arm=[m,m])];K=[yere(q) for q in K];K+=[cevir(q) for q in(K[1],K[0],K[1],K[2])]
    return don_(Anim([K[0],K[1],K[2],K[3],K[4],K[5],K[6],K[1],K[0]],[floor(-45,45)],yaw=30,n=24),1500)
def yuzme():
    """serbest stil: kollar sırayla döner, ayaklar çırpar"""
    K=[];n=8
    def kol(p):   # p: 0 önde uzanmış, .5 kalçada, sonra su üstünden öne
        p%=1;P=[(0,(92,5,94,2)),(.18,(60,10,20,-4)),(.36,(4,12,-20,-6)),(.5,(-62,8,-70,4)),(.66,(-84,44,-20,10)),(.84,(-250,30,60-360+0,8) if 0 else (150,34,80,6)),(1,(92,5,94,2))]
        for (a,u),(b,v) in zip(P,P[1:]):
            if a<=p<=b:return lerp(u,v,(p-a)/(b-a))
    def H(p):J=solve(dict(hip=(0,60),torso=88,arm=kol(p)));return J
    for i in range(n+1):
        p=i/n;f=7*math.sin(6*math.pi*p);A,B=H(p),H(p+.5);S=A['shL'];K.append(dict(hip=(0,60),torso=88,head=-6,hand=[A['haL'],B['haR']],elbow=[nrm(sub(A['elL'],mid(A['shL'],A['haL']))),(lambda v:(v[0],v[1],-v[2]))(nrm(sub(B['elR'],mid(B['shR'],B['haR']))))],leg=[(-88+f,3,-92+f*1.3,2,-14),(-88-f,3,-92-f*1.3,2,-14)]))
    return don_(Anim(K,[],yaw=30,n=32,pitch=20),2400)
def torba():
    a=boks()
    for k in a.keys:
        if isinstance(k.get('hand'),list):k['hand']=[(min(h[0],58),*h[1:]) for h in k['hand']]
    X=81;a.props=list(a.props)+[lambda J,t:[('arka',[silindir((X,70,0),(X,172,0),16)]),('arka',[(3,[((X,172,0),.7),((X,222,0),.7)])])],floor(-45,105)];return a
def onjack():
    a=jack();A,H,B=a.keys[:3];A,H,B=M(A,arm=(88,2,88,-8)),M(H,arm=(88,42,88,40)),M(B,arm=(88,82,88,82));a.keys=[A,H,B,H,A];return a
# ---- esneme ----
def esneme3(ad):
    F=floor;std=dict(hip=(0,89));r=(2,8,4,6)
    if ad=='yanlunge':
        a=kazak();A,B=a.keys;return esne(A,B,yaw=72,P=[F(-40,45,64)])
    if ad=='yanon':
        k=yankol(yanyat(18,80,(0,4,-82),(0,12.6,-82),headlean=-4));k=M(k,knee=[(1,0,0),(.3,0,1)],toe=[0,0],tout=[0,-84],duz=[1,0],elbow=[k['elbow'][0],(-1,.5,0)])   # sağ topuk kalçaya, sağ el ayağın üstünde
        def G(q,t):   # el ayağı sırtından kavrar
            J=solve(q);v=nrm(sub(J['toR'],J['hlR']));s=nrm(sub(J['anR'],J['knR']));n=nrm(sub(tuple(x*dot(s,v) for x in v),s));return M(q,hand=[k['hand'][0],add(add(J['anR'],v,6),n,4.4)])
        return esne(*[G(M(k,foot=[(0,4,-82),f]),0) for f in((-12,28,-26),(-29,27,-15))],yaw=100,pitch=16,P=[F(-55,45,95)],bag=G)
    if ad=='kanepe':
        k=dict(foot=[(-52,45.4,9),(26,AN,-9)],toe=[157,0],knee=[(1,-1.6,.05),(1,0,.05)],hand=[(20,52,-6),(22,52,-13)],elbow=(-.4,-.6,1));return esne(M(k,hip=(-27,44.7),torso=30,head=-10),M(k,hip=(-16,38.5),torso=8,curl=-8),yaw=35,P=[box([(-60,38.6,20),(-60,38.6,-20),(-94,38.6,20),(-94,38.6,-20),(-60,2,20),(-94,2,20),(-60,2,-20),(-94,2,-20)],r=2,z='arka'),F(-95,55)])
    if ad=='igne':
        k=dict(hip=(-14,48),leg=(0,3,-90,2,-10),duz=1,elyon=[(0,1,0),(0,-1,0)]);T=M(k,hip=(-20,47),torso=117,twist=58,head=8);S=omuz_(T)['shL']   # sol omuz ve kol, sağ kolun altından yere uzanır
        return esne(M(k,torso=84,head=-6,elyon=(0,-1,0),hand=[(34,5,16),(34,5,-16)],elbow=(-1,0,.2)),M(k,hip=(-17,48),torso=98,twist=24,head=0,elyon=[(-1,-.1,0),(0,-1,0)],hand=[(28,8,-8),(38,5,-18)],elbow=[(0,.3,1),(-.4,.6,-1)],parmak=[(.2,0,-1),(1,0,.1)]),M(T,hand=[(S[0]-3,5.4,S[2]-49),(S[0]+20,5,-30)],elbow=[(1,-.2,.2),(-.4,.5,-1)],parmak=[(0,0,-1),(1,0,.1)]),yaw=34,n=12,P=[F(-75,70,55)],pitch=14)
    if ad=='sfenks':
        def K(c,hd):   # dirsekler omuzların altında; göğüs öne ve yukarı açılır
            k=omuzy(dict(hip=(0,14.6),curl=c,head=hd,leg=(-79.5,4,-87,3,-10)),4.4+UA,30,120);return onkolda(M(k,hip=(44-omuz_(k)['shL'][0],14.6)),15)
        return esne(K(-6,10),K(-26,-10),yaw=-30,P=[F(-95,85)])
    if ad=='duvarbacak':
        k=dict(torso=-90,head=4);return esne(yerkol(M(k,hip=(14,10),foot=(30,50,9),toe=-90,knee=(-1,.5,.2)),34),yerkol(M(k,hip=(16,10),leg=(172,4,172,3,258)),34),yaw=58,P=[duvar_(33,42,150) if 0 else box([(38,2,42),(38,2,-42),(38,150,42),(38,150,-42)],r=1.5,z='arka'),F(-85,35)])
    if ad=='bilekduvar':
        k=dict(foot=[(18,AN,8),(-42,8,-10)],toe=[0,70],knee=(1,-.3,.05));W=box([(42,2,40),(42,2,-40),(42,150,40),(42,150,-40)],r=1.5,z='arka');h=dict(hand=(38,100,15),duz=1,avuc=(-.8,-3,0),parmak=(0,1,.1),elyon=(1,0,0),elbow=(-.3,-1,.5));return don_(esne(M(k,h,hip=(-14,45.6),torso=6),M(k,h,hip=(-3,47),torso=4),M(k,h,hip=(-14,45.6),torso=6),yaw=34,P=[W,F(-65,40)],n=12),3600)
    if ad=='tekuzan':
        k=dict(hip=(0,10),foot=[(82,5.7,10),(36,3.9,-7)],toe=[-80,0],tout=[0,0],knee=[(0,1,.1),(.1,.02,1)]);return esne(M(k,torso=2,arm=(50,8,70,2)),M(k,torso=32,curl=16,head=8,hand=[(72,22,14),(72,22,4)],elbow=(0,-.6,1)),yaw=36,P=[F(-35,105,50)])
    if ad=='savasci':
        k=dict(foot=[(42,AN,10),(-48,7.2,-14)],toe=0,tout=[0,62],knee=[(1,0,.05),(1,0,.3)]);return esne(M(k,hip=(-2,77),arm=(2,12,4,8)),M(k,hip=(1,71),arm=(2,92,4,90)),M(k,hip=(5,64),arm=(2,168,4,174)),yaw=-35,P=[F(-70,65)],n=12)   # arka topuk yerde, kollar yandan yukarı
    raise KeyError(ad)
