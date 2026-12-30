"""İkinci hareket kalıpları dosyası: anims.py'deki kalıpların yeni ekipman, duruş ve birleşimleri."""
from anims import *
import anims as _a
def degis(a,*p,yaw=None):
    """ilk aracı (yükü) değiştirir"""
    a.props=list(p)+list(a.props)[1:]
    if yaw is not None:a.yaw=yaw
    return a
def ekle(a,*p):a.props=list(a.props)+list(p);return a
def ayri(F):return cable([(F[0],F[1],F[2]),(F[0],F[1],-F[2])],to='LR')
def ordan(k):return mid(omuz_(k)['shL'],omuz_(k)['shR'])
def kafael(k,z=12):
    """eller başın yanında"""
    return elbasta(k,z,1.3)
def gogusel(k,ileri=15,asagi=12,z=9):
    """eller göğüs önünde (gövdeyle birlikte döner)"""
    J=omuz_(k);u=nrm(sub(J['nek'],J['wai']));f=cross(u,(0,0,1));f=(f[0],f[1],0);c=add(add(mid(J['shL'],J['shR']),f,ileri),u,-asagi);return M(k,hand=(c[0],c[1],z),elbow=(-u[0]*.9,-u[1]*.9,.8))
def gplaka(r=14):
    """göğse bastırılan plaka"""
    def f(J,t):
        u=nrm(sub(J['nek'],J['wai']));return [(12,[(4,ring(mid(J['haL'],J['haR']),r,cross(u,(0,0,1))))])]
    return f
yanlis=lambda p:(p[0],p[1],-p[2])
def cevir(k):
    """sağ sol değiştir"""
    o=dict(k)
    for n in('foot','hand','arm','leg','toe','knee','elbow','duz'):
        if isinstance(o.get(n),list):v=o[n][::-1];o[n]=[(q[0],q[1],-q[2]) for q in v] if n in('foot','hand') else v
    if 'twist' in o:o['twist']=-o['twist']
    return o
DIZ=dict(hip=(0,49),leg=(0,4,-90,2,-10))
# ---- göğüs ----
def tekkolsinav():
    a=pushup(w=6,el='dar',alt=30);S=a.keys[0]['hand']
    for k in a.keys:
        k.update(foot=[(k['foot'][0],k['foot'][1],24),(k['foot'][0],k['foot'][1],-24)],elbow=[(-1,.3,.5),(-1,.2,.4)],duz=[1,0]);J=omuz_(k);h=J['hiR'];k['hand']=[(S[0],S[1],9),(h[0]+7,h[1]+11,-7)]
    return a
def alkissinav():
    a=pushup(w=24);A,B=a.keys;h=A['hand'];g=omuz_(A)['shL'][1]
    yer=[(0,-1,0)]*2;U=M(govde(27.5,ayak=(-78,14.5)),hand=(h[0]+3,29,2.2),elbow=(-.6,-.2,1),duz=1,avuc=(0,0,0),parmak=(1,.1,0),elyon=[(0,0,-1),(0,0,1)]);A=M(A,elyon=yer,avuc=(-2,-1.7,0));B=M(B,elyon=yer,avuc=(-2,-1.7,0));A2=M(A);return don_(Anim([A,B,A2,U,A2],[floor(-95,75)],yaw=26,n=20),2400)
def kablogogus():
    k=dict(hip=(0,87),torso=10,foot=[(24,AN,9),(-24,AN+3,-9)],toe=[0,20]);S=ordan(k)
    return Anim([M(k,hand=(S[0]+10,S[1]-12,27),elbow=(-1,-.1,.9)),M(k,hand=(S[0]+56,S[1]-8,12),elbow=(-.3,-.4,1))],[cable([(-70,128,55),(-70,128,-55)],to='LR'),floor(-55,50)],yaw=45)
def svend():
    k=dict(hip=(0,89),duz=1,avuc=(0,0,0),parmak=(1,.12,0),elyon=[(0,0,-1),(0,0,1)]);return Anim([M(k,hand=(21,118,4.2),elbow=(-.4,-.3,1)),M(k,hand=(55,123,4.2),elbow=(0,-.4,1))],[lambda J,t:[(12,[silindir(add(mid(J['haL'],J['haR']),(3,0,-1.4)),add(mid(J['haL'],J['haR']),(3,0,1.4)),12)])],floor()],yaw=45)
def halkadips():
    a=dips()
    for k in a.keys:k['hand']=(2,96,24)
    n=lambda h,w:(h[0]+10*math.cos(w*math.pi/6),h[1]+10+10*math.sin(w*math.pi/6),h[2])
    a.props=[lambda J,t:[(4,[(3,[((J['ha'+q][0],230,J['ha'+q][2]),.7),(n(J['ha'+q],3),.7)])]+[(3,[(n(J['ha'+q],w),1.4),(n(J['ha'+q],w+1),1.4)]) for w in range(12)]) for q in 'LR'],floor()];return a
def askisinav():
    a=pushup(el_y=34,w=22);x=a.keys[0]['hand'][0]
    for k in a.keys:k['duz']=0;k['hand']=(k['hand'][0],36,k['hand'][2])
    a.props=[cable([(x,235,8),(x,235,-8)],to='LR'),floor(-95,75)];return a
# ---- sırt ----
def renegat():
    g,sx=duzgovde(13.5);g=M(g,foot=(g['foot'][0],g['foot'][1],17),head=-6);d=(sx+2,6,18);r=yanlis(d);u=(sx-26,36,20);k=dict(elbow=(-1,.5,.15))
    A=M(g,k,hand=[d,r]);return don_(Anim([A,M(g,k,hand=[u,r],twist=-8),A,M(g,k,hand=[d,yanlis(u)],twist=8),A],[db((1,0,0)),floor(-95,75)],yaw=30,n=24),4200)
def pendlay():
    k=dict(hip=(-28,73),torso=82,head=-18,knee=(1,0,.15));S=ordan(k);return Anim([M(k,hand=(S[0]+1,23,24),elbow=(-.6,.6,1)),M(k,hand=(S[0]-16,S[1]-17,27),elbow=(-.6,.6,1))],[bar(r=22),floor(-60,65)],yaw=42)
def dizrow():
    k=M(DIZ,torso=-4);F=(76,196,0);S=ordan(k);u=nrm(sub(F,S))
    return Anim([M(k,torso=6,hand=(*add(ordan(M(k,torso=6)),u,54)[:2],9),elbow=(-.2,-1,.4)),M(k,hand=(S[0]+12,S[1]-8,20),elbow=(-1,-.7,.7))],[halatuc(F),floor(-60,60)],yaw=-40)
def goril():
    k=dict(hip=(-28,68),torso=74,head=-16,foot=(0,AN,34),tout=24,knee=(1,0,.9),elbow=(-1,.5,.1));S=ordan(k);d=(S[0]+1,24,11);u=(S[0]-19,S[1]-25,11)
    A,B=M(k,hand=[u,yanlis(d)]),M(k,hand=[d,yanlis(u)]);O=M(k,hand=[d,yanlis(d)]);return don_(Anim([O,A,O,B,O],[kb('LR'),floor(-60,55)],yaw=45,n=24),4800)
def agirhiper():
    a=hiper()
    for i,k in enumerate(a.keys):a.keys[i]=gogusel(M(k,hand=None,elbow=None) if 0 else {x:y for x,y in k.items() if x not in('hand','elbow')},17,16,14)
    return degis(a,gplaka(),*a.props[:1])
def otugoodm():
    k=M(SEAT,hip=(0,51),foot=(36,AN,20),knee=(.3,1,.4));o=Anim([M(k,torso=4),M(k,torso=58,head=-18)],[bar(r=17,at=BACK),bench(-16,18),floor(-50,60)],yaw=40);return sirtbar(o)
def askirow():
    R=(78,6.7);F=(92,238)
    def G(th):t=rad(th);return dict(hip=(R[0]-83*math.cos(t),R[1]+83*math.sin(t)),torso=-(90-th),foot=(R[0],R[1],9),knee=(0,1,0),toe=-(90-th)*.55)
    A=G(38);S=ordan(A);u=nrm(sub((*F,0),S));L=math.dist((*F,0),S)-57;A=M(A,hand=(S[0]+u[0]*57,S[1]+u[1]*57,14),elbow=(-.2,-1,.4))
    def B_(th):
        B=G(th);S=ordan(B);t=rad(B['torso']);v=(math.sin(t),math.cos(t));f=(math.cos(t),-math.sin(t));return M(B,hand=(S[0]+f[0]*8-v[0]*20,S[1]+f[1]*8-v[1]*20,24),elbow=(-f[0]-v[0]*.5,-f[1]-v[1]*.5,.4))
    a,b=40,85
    for _ in range(20):
        m=(a+b)/2;h=B_(m)['hand']
        if math.dist(F,h[:2])>L:a=m
        else:b=m
    return Anim([A,B_(m)],[cable([(*F,6),(*F,-6)],to='LR'),floor(-55,100)],yaw=36)
def kurekbarfiks():
    y=205;k=dict(hand=(0,y,24),elbow=(0,-1,.4),leg=(8,3,-30,2,20));return Anim([M(k,hip=(0,y-116),shrug=8),M(k,hip=(-1,y-103),shrug=-5,torso=-4)],[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])])]],yaw=140)
# ---- omuz ----
def kablopress():return degis(press('db','otur'),cable([(-8,4,46),(-8,4,-46)],to='LR'))
def bantpress():return degis(press('db'),cable([(0,2,9),(0,2,-9)],to='LR'))
def skap():
    def K(e):e=rad(e);z=.866*math.sin(e);o=math.degrees(math.asin(z));a=math.degrees(math.atan2(.5*math.sin(e),math.cos(e)));return dict(hip=(0,89),arm=(a,o,a+2,o-1))
    return Anim([K(e) for e in(8,30,52,72,90)],[db((.866,0,-.5) if 0 else (lambda J,q,t:nrm((.6,1,0)) if 0 else (.5,0,.866 if q=='L' else -.866)) if 0 else neu),floor()],yaw=-50)
def dbpushpress():return pushpress('db')
def zpress():
    k=dict(hip=(0,10),leg=(86.8,20,86.8,16,170));return Anim([M(k,hand=(14,56,24),elbow=(.25,-1,.45)),M(k,hand=(-1,115,21),elbow=(.2,-.6,.7))],[bar(),floor(-40,100)],yaw=48)
def duvarkayma():
    k=dict(hip=(0,87),foot=(9,AN,10),knee=(1,0,.1));return Anim([M(k,arm=(178,88,178,3)),M(k,arm=(178,30,178,8))],[duvar_(-13,48),floor(-12,45)],yaw=-55)
def amutdur():
    a=pike(True);a.keys=a.keys[:1];return a
def arkaomuztek():
    k=dict(hip=(0,88));r=(4,10,10,6);return Anim([M(k,arm=[(88,-34,88,-38),r]),M(k,arm=[(88,82,88,78),r])],[cable((30,132,-105),to='L'),floor()],yaw=66)
# ---- kol ----
def dbbilek(ters=0):return degis(bilek(ters),db())
def arkabilek():
    k=dict(hip=(0,88),arm=(-15,7,-13,5));return Anim([M(k,wrist=14),M(k,wrist=-46)],[bar(r=14),floor()],yaw=142)
def rulo():
    k=dict(hip=(0,88),arm=(86,3,88,1));g=lambda s,i:M(k,wrist=[s*9,-s*9])
    def f(J,t):h=mid(J['haL'],J['haR']);y=22+62*t;return [(6,[(3,[(add(h,(0,0,-20)),1.9),(add(h,(0,0,20)),1.9)]),(6,[(h,.7),((h[0],y,0),.7)]),(4,ring((h[0],y-9,0),10,(0,0,1)))])]
    return Anim([g((-1)**i,i) for i in range(7)],[f,floor(-40,80)],yaw=40,n=24)
def plakatut():return Anim([dict(hip=(0,89),arm=(2,9,2,7))],[lambda J,t:[(4,[silindir(add(J['ha'+q],(0,-14,1.8 if q=='L' else -1.8)),add(J['ha'+q],(0,-14,-1.8 if q=='L' else 1.8)),15)]) for q in 'LR'],floor()],yaw=50)
def onkolcevir():
    k=uylukta(M(SEAT,hip=(-8,51),head=8));return Anim([k,M(k)],[db(lambda J,q,t:(0,math.sin(math.pi*t),math.cos(math.pi*t)),side='L'),bench(-24,10),floor()],yaw=-42)
def bantpushdown():return degis(pushdown(),cable([(34,195,3),(34,195,-3)],to='LR'))
# ---- bacak ----
def halterhack():
    k=dict(foot=(0,AN,13),knee=(1,0,.3),elbow=(-1,0,.1));A,B=M(k,hip=(-14,49.5),torso=40,head=-12),M(k,hip=(0,88),torso=2)
    def G(q,t):X=-17+5*t;return M(q,hand=(X,kolboyu(M(q,hand=None),X,26.5),26.5))
    o=Anim([G(A,0),G(B,1)],[bar(r=20),floor(-55,50)],yaw=48);o.bag=G;return o
def lminesquat():
    a=squat('goblet')
    def cub(J,t):
        h=add(mid(J['haL'],J['haR']),(0,3,0));p=(165,5,0);u=nrm(sub(p,h));return [('arka',[(3,[(p,1.6),(add(h,u,-5),1.6)]),(4,ring(add(h,u,22),14,u))])]
    a.keys[0]['torso']=7;a.keys[1]['torso']=24
    for k in a.keys:S=ordan(k);k['hand']=(S[0]+19,S[1]-12,4)
    return degis(a,cub)
def topuksquat():
    a=squat('goblet',d=46)
    for k in a.keys:k.update(foot=(0,AN+4,10),toe=16,hip=(k['hip'][0]+3,k['hip'][1]+4),torso=k['torso']*.7);S=ordan(k);k.update(hand=(S[0]+17,S[1]-14,5))
    return ekle(a,box([(-9,4.5,18),(-9,4.5,-18),(9,.8,18),(9,.8,-18),(-9,.8,18),(-9,.8,-18)],r=.8,z=-1200))
def smithlunge():
    a=lunge('bar','sabit');bx=lambda k:BACK(omuz_(k))[0];X=bx(a.keys[1])
    for i in range(2):
        for k in a.keys:k['hip']=(k['hip'][0]+X-bx(k),k['hip'][1])
    a.keys=[sirtel(k) for k in a.keys];a.props=[bar(r=16,L=60,at=lambda J:(X,BACK(J)[1],0)),rail(X)]+a.props[1:];return sirtbar(a)
def ziplunge():
    I=lunge('none').keys[-1];I=dict(hip=(0,50),torso=6,foot=[(40,AN,8),(-36,14,-8)],toe=[0,58],knee=(1,-.25,.05),arm=[(-30,14,40,8),(40,14,110,3)]);P=M(I,hip=(0,86),torso=3,toe=[16,64],foot=[(34,10,8),(-30,17,-8)],arm=[(10,8,60,0),(10,8,60,0)]);U=dict(hip=(0,112),torso=2,foot=[(6,31,8),(-6,31,-8)],toe=[50,50],knee=(1,-.1,.05),arm=[(30,8,90,0),(30,8,90,0)])
    return don_(Anim([I,P,U,cevir(P),cevir(I),cevir(P),cevir(U),P,I],[floor(-60,60)],yaw=38,n=32),3000)
def kazak():
    a=yanlunge();A,B=a.keys;A=M(A,toe=[0,0],arm=(60,6,90,-10));B=M(B,hip=(-27,39,36),torso=40,head=-18,toe=[0,-34],arm=(80,6,92,-10));return Anim([A,B],[floor(-40,45,64)],yaw=72)
def tersnordik():
    def K(t):return dict(hip=(42*math.sin(rad(t)),8+42*math.cos(rad(t))),torso=t,leg=(-t,5,-90,2,-10),hand=(42*math.sin(rad(t))+46*math.sin(rad(t))+14*math.cos(rad(t))+3,8+42*math.cos(rad(t))+34*math.cos(rad(t))-14*math.sin(rad(t)),4),elbow=(-.2,-1,1))
    return Anim([K(0),K(-22),K(-44)],[floor(-75,45)],yaw=38)
def topcurl():
    S=(-46,13)
    def K(fx,hy):
        a=math.asin((hy-S[1])/48);h=(S[0]+48*math.cos(a),hy);k=dict(hip=h,torso=-90-math.degrees(a),head=5+math.degrees(a),foot=(fx,56,8),toe=-60 if fx>60 else -20,knee=(.1,1,.1));return yerkol(k,24)
    A=K(77,23);return Anim([A,K(58,32),K(38,41)],[lambda J,t:[(('arka'),[(4,[((mid(J['anL'],J['anR'])[0]-3,26,0),26)])])],floor(-80,110)],yaw=32)
def deficit():
    a=deadlift();h=8
    for k,(hp,t) in zip(a.keys,(((-37,58),66),((-28,82),55),((0,88+h),0))):k.update(hip=hp,torso=t,foot=(0,AN+h,11))
    a.keys=[sarkan(k) for k in a.keys];return ekle(a,box([(-22,h-2,26),(-22,h-2,-26),(26,h-2,26),(26,h-2,-26),(-22,1.5,26),(26,1.5,26),(-22,1.5,-26),(26,1.5,-26)],r=1.5,z=-1200))
def catalrdl():
    a=rdl('db')
    for k in a.keys:k.update(foot=[(4,AN,9),(-20,AN+6,-9)],toe=[0,40])
    return a
def kurbagakopru():
    k=dict(torso=-90,foot=(33,5.4,6.5),tout=12,toe=0,knee=(.15,.6,1));return Anim([yerkol(M(k,hip=(0,10)),20),yerkol(M(k,hip=(5,31),torso=-113,head=29),20)],[floor(-85,60)],yaw=-120,pitch=20)
def tekcalf():
    """tek ayak ucunda; bir el direkte"""
    def K(t):f,q=topuk(t,13.5);return dict(hip=(0,f[1]+82,4),foot=[(*f,6),(f[0]-22,f[1]+20,-7)],toe=[q,70])
    H=solve(M(K(.5),arm=[(30,10,70,10),(4,10,8,6)]))['haL']
    def G(_,t):k=K(t);return M(k,hand=[H,solve(M(k,arm=(4,10,8,6)))['haR']],elbow=[(0,-1,.4),(-1,0,.2)])
    o=Anim([G(0,0),G(0,1)],[box([(6+i,j,s*18) for i in(4.4,20) for j in(1,5) for s in(1,-1)],r=1.5,z=-1200),floor(),direk(H[0],H[2])],yaw=42);o.bag=G;return o
def smiththrust():
    a=thrust('bar');X=3;a.keys[0]['hip']=(5,20);a.keys[1]['hip']=(2,47)
    for k in a.keys:k['hand']=(X,k['hand'][1]+2.5*(47-k['hip'][1])/27,k['hand'][2])
    a.props=[bar(r=18,L=60,at=lambda J:(X,J['pel'][1]+13+2.5*(47-J['pel'][1])/27,0)),rail(X,y=160)]+a.props[1:];return a
def dbthrust():
    a=thrust('bar')
    for k in a.keys:k['hand']=(k['hand'][0]-1,k['hand'][1]+2+4.5*(47-k['hip'][1])/27,7);k['elbow']=(-.5,-.2,1)
    def f(J,t):c=mid(J['haL'],J['haR']);c=(c[0],c[1],0);return [(20,[(3,[(add(c,(0,0,-16)),1.6),(add(c,(0,0,16)),1.6)]),silindir(add(c,(0,0,14)),add(c,(0,0,20)),7),silindir(add(c,(0,0,-14)),add(c,(0,0,-20)),7)])]
    return degis(a,f)
# ---- karın ----
def barteker():return degis(teker(),bar(r=14,L=30))
def topcrunch():
    k=dict(hip=(12,57),foot=(56,AN,15),knee=(.2,1,.25));return Anim([kafael(M(k,torso=-84,curl=-14,head=4)),kafael(M(k,torso=-80,curl=26,head=12))],[bigball(-8,27),floor(-60,75)],yaw=34)
def topcek(son=31.3,u0=21.3):
    """top yerde kaymadan yuvarlanır (bedenin yarısı kadar yol alır), kaval ve ayak sırtı topun üstünde kalır; omuz ellerin üstünde durur, kalça yükselir"""
    a=pushup(yuk=46,ball_=True);A=a.keys[0];S=ordan(A);c0=-77.9+u0;A=M(A,foot=(-78,57,7),bilekac=35);K=[A];C=[c0]
    for i in range(1,7):
        f=son*i/6;s=.384*math.sin(math.pi*i/12);u=u0-f+26*s;c=c0+f;an=(c+31*math.sin(s)-u*math.cos(s),26+31*math.cos(s)+u*math.sin(s));kn=(an[0]+41*math.cos(s),an[1]-41*math.sin(s));C.append(c)
        d=math.dist(kn,S[:2]);x=(TH*TH-47*47+d*d)/2/d;h=math.sqrt(max(0,TH*TH-x*x));e=((S[0]-kn[0])/d,(S[1]-kn[1])/d);p=(kn[0]+e[0]*x-e[1]*h,kn[1]+e[1]*x+e[0]*h)
        K.append(M(A,hip=p,torso=90-math.degrees(math.atan2(S[1]-p[1],S[0]-p[0])),head=-6,foot=(*an,7),toe=150,bilekac=35,knee=(.7,-1,.05)))
    top=lambda J,t:(lambda x:[('arka',[(4,[((lerp(C[min(5,int(x))],C[min(5,int(x))+1],x-min(5,int(x))),26,0),26)])])])(t*6)
    return Anim(K,[top,floor(-105,75)],yaw=28,n=12)
def sehpacek():
    k=dict(duz=1,hand=(-16,47,17),elbow=(-1,.1,.4),knee=(.2,1,.1),parmak=(.5,0,1));return Anim([M(k,hip=(0,52),torso=-44,foot=(76,46,7),toe=-30),M(k,hip=(0,52),torso=-20,curl=14,foot=(34,58,7),toe=-10)],[bench(-52,12),floor(-60,90)],yaw=-36)
def lmine180():
    """kollar uzun, bar göğüs hizasından iki yana kalçaya iner"""
    R,P=162,(155,5,0);K=[]
    for f in(-90,-45,0,45,90):
        z=40*math.sin(rad(f));y=134-38*(1-math.cos(rad(f)));x=P[0]-math.sqrt(R*R-(y-5)**2-z*z);w=-44*math.sin(rad(f));K.append(dict(hip=(-3,86),foot=(0,AN,19),knee=(1,0,.2),twist=w,torso=6,hand=[(x,y,z+4),(x,y,z-4)],elbow=(0,-.8,.6)))
    a=Anim(K,[lambda J,t:(lambda h,u:[('arka',[(3,[(P,1.6),(add(h,u,-6),1.6)]),(4,ring(add(h,u,24),13,u))])])(mid(J['haL'],J['haR']),nrm(sub(P,mid(J['haL'],J['haR'])))),floor(-45,160)],yaw=-34,n=12);a.el={'*':'kavra'};return a
def caprazcrunch():
    r=(145,3,20,2,110);k=dict(hip=(0,10),torso=-90);o=Anim([kafael(M(k,curl=2,head=6,leg=[r,r])),kafael(M(k,torso=-88,curl=32,head=10,twist=30,leg=[r,(158,2,52,2,130)]))],[floor(-85,60)],yaw=32);o.bag=lambda q,t:kafael(q);return o
def agirmekik(kind='situp'):
    a=crunch(kind);
    if kind=='situp':a.keys[1].update(torso=-30,curl=18)
    a.keys=[gogusel({x:y for x,y in k.items() if x not in('hand','elbow')},16,11,13.5) for k in a.keys];a.props=[gplaka(13)]+a.props;a.bag=lambda k,t:gogusel(k,16,11,13.5);return a
def omuzdokun():
    g,sx=duzgovde();g=M(g,foot=(g['foot'][0],g['foot'][1],20),head=-6);d=(sx+2,5,18);J=omuz_(g);t=add(J['shR'],(2,-9,3));B=M(g,hand=[d,yanlis(d)],duz=[1,1],elbow=(-1,0,.2));L=M(g,hand=[t,yanlis(d)],duz=[0,1],elbow=(-.2,-1,.5));R=cevir(L);R['foot']=g['foot']
    return don_(Anim([B,L,B,R,B],[floor(-95,75)],yaw=-30,n=20),2600)
def orumcek():
    g,sx=duzgovde();k=M(g,hand=(sx+2,5,20),elbow=(-1,0,.1),duz=1,bilekac=[92,92]);a=(-78,14.5,7);b=(-2,33,37);n=yanlis;D_=(0,-1,0);Y=(1,.2,.7)
    B=M(k,foot=[a,n(a)],knee=[D_,D_]);L=M(k,foot=[b,n(a)],knee=[Y,D_],toe=[40,72]);R=M(k,foot=[a,n(b)],knee=[D_,Y],toe=[72,40]);return don_(Anim([B,L,B,R,B],[floor(-95,75)],yaw=30,n=20),3000)
def kabloyan():
    a=yanbuk();return degis(a,cable((0,6,-85),to='R'))
def tersplank():
    for t in range(200,300,2):   # kollar düz, bilek omzun altında
        t/=10;h=(80-83*math.cos(rad(t)),6.7+83*math.sin(rad(t)));k=dict(hip=h,torso=-(90-t),head=12,foot=(80,6.7,8),knee=(0,1,0),toe=-55);S=ordan(k)
        if S[1]>54:break
    return Anim([M(k,duz=1,hand=(S[0]-1,5,20),elbow=(-1,.1,.3))],[floor(-70,100)],yaw=32)
# ---- tüm vücut ----
def omuzjerk(split=False):
    """bar ön omuzda başlar: diz kırma, itiş, kilitli kolla yakalama"""
    a=olimpik(jerk='split' if split else 'push');a.keys=a.keys[6:];a.n=4*(len(a.keys)-1);a.bag=None;return a
def yuksekcek():
    f=lambda **k:sarkan(M(dict(hand=(9,40,22)),k));K=[f(hip=(-34,58),torso=58,head=-18),f(hip=(-27,75),torso=52,head=-14),f(hip=(1,96),torso=-3,foot=(0,13,11),toe=36),dict(hip=(0,95),torso=-3,foot=(0,13,11),toe=36,hand=(15,122,22),elbow=(-.1,.6,1))];o=Anim(K,[bar(r=20),floor(-55,50)],yaw=42,n=9);o.bag=lambda k,t:sarkan(k) if t*3<=2+1e-6 else k;return o
def tekswing():
    k=dict(foot=(0,AN,25),tout=26,knee=(1,0,.9));return Anim([M(k,hip=(-28,72),torso=62,head=-24,arm=[(-40,-30,-44,-18),(-14,34,-6,20)]),M(k,hip=(0,87),torso=-2,arm=[(86,-10,88,-16),(20,16,34,8)])],[kb('L',lambda J,q:nrm(sub(J['ha'+q],J['el'+q]))),floor(-55,65)],yaw=38)
def _kbyon(w,son=(-.15,0,1)):
    """w: 0 sarkan (kulp yatay), 1 ön kola yaslı (son: güllenin yanı). gülle, ön kola dik kulbun çevresinde elin sırtından dolanır -> (yön, kulp ekseni)"""
    def f(J,q):
        a=nrm(sub(J['ha'+q],J['el'+q]));y=lambda v:nrm(sub(v,tuple(x*dot(v,a) for x in a)));n=y(lerp(nrm(cross((0,0,1),a)),y(son),w));p=rad(150*w)
        return add(tuple(x*math.cos(p) for x in a),n,math.sin(p)),cross(a,n)
    return f
def kbclean(snatch=False):
    k=dict(foot=(0,AN,24),tout=25);r=(-6,18,4,8);A=M(k,hip=(-28,72),torso=62,head=-24,hand=[(-24,58,1),(-14,78,-40)],elbow=(-1,0,.2),knee=(1,0,.9))
    M0=M(k,hip=(-13,82),torso=32,head=-12,hand=[(16,63,4),(-4,78,-37)],elbow=(-.8,0,.4),knee=(1,0,.8))
    M1=M(k,hip=(0,88),torso=0,hand=[(28,128,14) if snatch else (24,104,13),(6,74,-30)],elbow=(-.6,.5,1) if snatch else (-1,-.4,.6))
    S=(15,128,9) if not snatch else (-1,195,17);B=M(k,hip=(0,88),torso=0,hand=[S,(6,74,-30)],elbow=(0,-1,.1) if not snatch else (.2,-.4,1))
    w=lambda t:0 if t<2/3 else t*3-2
    return Anim([A,M0,M1,B],[lambda J,t:kb('L',_kbyon(w(t),(-.85,0,.5) if snatch else (-.15,0,1)))(J,t),floor(-55,50)],yaw=40 if snatch else -40,n=15)
def dbsnatch():
    k=dict(foot=(0,AN,17));R_=(-1,0,-.2)
    A=M(k,hip=(-30,54),torso=56,head=-20,hand=[(6,24,3),(-14,60,-34)],elbow=(-1,0,.1),knee=(1,0,.45));E=M(k,hip=(0,95),torso=-2,foot=(0,13,17),toe=34,hand=[(18,84,9),(6,80,-30)],elbow=[(-.9,.1,.5),R_]);H=M(E,hand=[(16,128,13),(6,80,-30)],elbow=[(-.2,.5,1),R_]);C=M(k,hip=(-10,76),torso=8,toe=0,hand=[(0,182,17),(8,72,-32)],elbow=[(.2,-.2,1),R_],knee=(1,0,.4));B=M(k,hip=(0,88),torso=0,toe=0,hand=[(-1,195,17),(6,76,-30)],elbow=[(.2,-.2,1),R_])
    return Anim([A,E,H,C,B],[db(side='L'),floor(-50,50)],yaw=42,n=16)
def kizakcek():
    def K(g):
        k=yere(dict(torso=-16,head=6,hip=(0,74),leg=g));S=ordan(k);return M(k,hand=(S[0]+56,S[1]-14,12),elbow=(0,-1,.4))
    l,r,m,n=(44,5,4,2,96),(16,5,-50,2,26),(34,5,-14,2,76),(38,5,-52,2,38);K_=[K(g) for g in([l,r],[n,m],[r,l],[m,n])]
    o=don_(Anim(K_+[K_[0]],[cable([(112,14,15),(112,14,-15)],to='LR'),box([(112,6,22),(112,6,-22),(160,6,22),(160,6,-22)],r=3),lambda J,t:[('arka',[(4,ring((136,14,0),13,(0,1,0))),(4,ring((136,18,0),13,(0,1,0)))])],floor(-60,170)],yaw=32,n=16),1300);o.bag=basma;return o
def ustasi():
    a=tasi()
    for k in a.keys:k['arm']=(178,7,180,3)
    return degis(a,db())
# ---- kardiyo ----
def kosu(sprint=False):
    if not sprint:a=kos();a.props=[floor(-45,45)];return a
    l,r,m,n=(42,3,6,2,104),(-32,3,-66,2,4),(10,3,-16,2,80),(56,3,-86,2,2);a1,a2=(52,6,140,-6),(-58,8,30,2);a0=(0,8,84,0);K=[dict(torso=16,hip=(0,88),leg=[l,r],arm=[a2,a1]),dict(torso=16,hip=(0,88),leg=[m,n],arm=[a0,a0])];K=[yere(k,AN+(7 if i==0 else 3)) for i,k in enumerate(K)];K+=[cevir(k) for k in K];return don_(Anim(K+[K[0]],[floor(-50,50)],yaw=30,n=16),620)
def topukvur():
    a=kos('diz');l,r=(-6,3,-128,2,-38),(4,3,-4,2,88);a.keys[0].update(leg=[l,r],torso=4);a.keys[1].update(leg=[r,l],torso=4);return a
def buzpaten():
    A=dict(hip=(-14,70,30),torso=36,head=-16,foot=[(0,AN,34),(-50,26,48)],toe=[0,46],knee=[(1,0,.1),(1,-.5,-.4)],arm=[(-40,14,-20,8),(50,-14,80,-40)],lean=0)
    U=dict(hip=(-4,100,0),torso=18,head=-8,foot=[(-4,34,16),(-4,34,-16)],toe=[40,40],knee=[(1,0,.1),(1,0,.1)],arm=[(10,20,30,8),(10,20,30,8)])
    m=lambda k:M(cevir(k),hip=(k['hip'][0],k['hip'][1],-k['hip'][2]));return don_(Anim([A,U,m(A),U,A],[floor(-55,40,72)],yaw=78,n=20),2200)
def dizcekzipla():
    a=squat('none',zipla=True);a.keys[3]=dict(hip=(0,122),torso=8,foot=(20,84,11),toe=10,knee=(1,.8,.2),arm=(70,10,92,-4));a.keys[0]=M(a.keys[0]);return a
def squatthrust():
    a=burpee();K=a.keys;d=K[2];g=K[5];return Anim([d,K[3],K[4],g],[floor(-95,75)],yaw=28,n=14)
def tirtil():
    g,sx=duzgovde();x=g['foot'][0];A=dict(hip=(x,88),foot=(x,AN,7),toe=0,duz=0,hand=(x+6,78,25),elbow=(-.6,0,1));B=dict(hip=(x-12,86),torso=128,curl=26,head=16,foot=(x,AN,7),toe=0,duz=1,hand=(x+26,5,17),elbow=(-.6,0,1),knee=(1,0,.1));C=dict(hip=(x+10,84),torso=132,head=4,foot=(x,AN+1,7),toe=8,duz=1,hand=(x+70,5,17),elbow=(-.6,0,1),knee=(1,0,.1));D_=dict(hip=(x+42,64),torso=106,head=-4,foot=(x,9,7),toe=50,duz=1,hand=(x+104,5,18),elbow=(-.6,0,1),knee=(1,0,.1));return Anim([A,B,C,D_,M(g,duz=1,hand=(sx+2,5,19),elbow=(-1,0,.2),toe=72)],[floor(-110,75)],yaw=30,n=20)
# ---- esneme ----
def esneme2(ad):
    std=dict(hip=(0,89));F=floor;r=(2,8,4,6);yat=dict(hip=(0,10),torso=-90)
    if ad=='yatarka':
        def K(a,b):
            k=M(yat,leg=[(a,2,b,2,b+84),(145,3,20,2,110)],head=6);J=omuz_(k);p=lerp(J['hiL'],J['knL'],.72);n=nrm(cross(nrm(sub(J['knL'],J['hiL'])),(0,0,1)));p=add(p,n,-14.5 if n[0]>0 else 14.5);return M(k,hand=[(p[0],p[1],p[2]+4),(p[0],p[1],p[2]-6)],elbow=(.2,-.6,1))
        return esne(K(148,116),K(174,168),yaw=-58,P=[F(-85,70)])
    if ad=='ayrik':
        k=dict(hip=(0,10),leg=(86.1,38,86.1,38,168),duz=1,elbow=(-.6,.2,1));return esne(M(k,torso=6,hand=(40,5,12)),M(k,torso=40,curl=16,head=6,hand=(68,5,12)),yaw=-48,P=[F(-35,95,75)],pitch=20)
    if ad=='gogusac':
        k=M(std,elbow=(-.2,0,1));return esne(M(k,hand=(-20,83,3.4)),M(k,torso=-4,shrug=-2,hand=(-42,93,3.4)),yaw=-125)
    if ad=='kanat':
        k=dict(leg=(0,4,-90,2,-10),duz=1,parmak=(1,0,.05));return esne(M(k,hip=(-6,49),torso=52,head=-6,hand=(76,47.6,15),elbow=(.1,-.6,.9)),M(k,hip=(-24,47),torso=91,head=8,hand=(76,47.6,15),elbow=(.1,-.1,1)),yaw=35,P=[box([(64,43,24),(64,43,-24),(96,43,24),(96,43,-24)],r=3),post(80,40),F(-85,110)])
    if ad=='bilekters':return bilekcek(-80)
    if ad=='cene':
        k=dict(hip=(0,89));G=lambda b,c:(lambda h,d:M(k,head=b,curl=c,hand=(h['he2'][0]-d[0]*9,h['he2'][1]-d[1]*9,4),elbow=(.7,-.2,1)))(solve(M(k,head=b,curl=c,arm=r)),(math.cos(rad(b+c)),-math.sin(rad(b+c))));return esne(G(0,0),G(22,2),G(44,5),yaw=48)
    if ad=='kalcacevir':
        def K(a):x,z=9*math.cos(a),11*math.sin(a);return dict(hip=(x-2,87,z),foot=(0,AN,19),torso=-x*.9,lean=-z*1.1,hand=[(x-3,99,z+17),(x-3,99,z-17)],elbow=(-.5,.1,1))
        return don_(esne(*[K(2*math.pi*i/8) for i in range(9)],yaw=-50,n=16),2600)
    if ad=='oturdon':
        k=dict(hip=(0,10),foot=[(82,5.7,5),(34,AN,27)],toe=[-80,0],knee=[(0,1,0),(.1,1,0)]);return esne(M(k,torso=4,hand=[(26,46,6),(-20,5,-20)],parmak=[(1,0,0),(-.6,0,1)],duz=[0,1],elbow=[(0,-1,.5),(-1,.2,.4)]),M(k,torso=2,twist=40,hand=[(34,34,-22) if 0 else (30,42,-14),(-26,5,-10)],parmak=[(1,0,0),(-.6,0,1)],duz=[0,1],elbow=[(.2,-1,.2),(-1,.2,.4)]),yaw=-40,P=[F(-50,105)])
    if ad=='mutlu':
        def K(x,y,z):return M(yat,head=4,foot=(x,y,z),toe=-90,tout=0,knee=(-1,0,.9),hand=(x-3,y+5,z+3),elbow=(.2,-.2,1))
        return esne(K(-2,56,22),K(-8,48,32),yaw=40,P=[F(-85,50,50)],pitch=20)
    if ad=='kurbaga':
        return esne(*[onkolda(omuzy(dict(hip=h,foot=f,knee=(1,-.5,.8),toe=0,tout=94),4.6+UA),16,head=-14) for h,f in(((0,30),(-36,5,44)),((-15,25),(-47,5,46)))],yaw=104,P=[F(-80,70,65)],pitch=10)
    if ad=='ayakyuksek':
        k=dict(foot=[(76,53.6,9),(0,AN,-9)],toe=[-62,0],knee=[(0,1,0),(1,0,.1)]);return esne(M(k,hip=(0,88),torso=4,arm=(30,8,50,2)),M(k,hip=(-4,87),torso=46,curl=8,head=-4,hand=(52,66,9),elbow=(-.4,-.4,1)),yaw=34,P=[box([(60,45,18),(60,45,-18),(98,45,18),(98,45,-18),(60,2,18),(98,2,18),(60,2,-18),(98,2,-18)],r=2,z='arka'),F(-45,105)])
    if ad=='doksan':
        k=dict(hip=(0,13),foot=[(36,5,-12),(-40,5,-50)],toe=[0,0],tout=[0,90],knee=[(.6,-0.08,1),(.6,-0.14,1)]);return esne(M(k,torso=16,duz=0,hand=[(34,14,15),(37,14,-6)],elbow=(-.6,0,1)),M(k,torso=48,curl=6,head=-6,duz=1,hand=[(58,5,18),(56,5,-14)],elbow=(-.4,0,1)),yaw=-50,pitch=24,P=[F(-65,75,75)])
    if ad=='kapi':raise KeyError
    raise KeyError(ad)
def rulo_(ad):
    """köpük rulo yerde yuvarlanır, gövde üstünde ileri geri kayar"""
    R=8;ru=lambda f:lambda J,t:[('arka' if ad!='sirt' else -5,[(4,[]) if 0 else silindir((f(t),R,-34),(f(t),R,34),R)])]
    if ad=='sirt':
        def K(u):
            k=dict(hip=(8+u,28),torso=-94,curl=4,head=12,foot=(46,AN,14),knee=(.2,1,.15));return kafael(k)
        return Anim([K(-7),K(13)],[ru(lambda t:-22+10*t),floor(-85,65)],yaw=34)
    if ad=='onbacak':
        def K(u):   # ön kollar yerde sabit, omuz dirseğin çevresinde ileri geri gider
            g=dict(hip=(u-4,31.4),head=-14,foot=(u-87,20.5,8),toe=80,knee=(0,-1,0))
            g=omuzy(g,30.6,50,110)
            return M(g,hand=(74,5,15),duz=1,elbow=(-1,-1,.1))
        return Anim([K(0),K(14)],[ru(lambda t:-28+7*t),floor(-110,75)],yaw=30)
    def sit(u,hy,**k):   # avuçlar kalçanın arkasında yerde sabit, kollar düz
        X=-36;a,b=-80,-10
        for _ in range(24):
            m=(a+b)/2;S=omuz_(dict(hip=(u,hy),torso=m))['shL']
            if math.dist(S,(X-2,3.3,21))<50.6:a=m
            else:b=m
        return M(dict(hip=(u,hy),torso=m,head=16,duz=1,hand=(X,5,21),parmak=(-.3,0,1),elbow=(-1,0,.4),knee=(0,1,0),toe=-60),k)
    if ad=='baldir':return Anim([sit(u,17,foot=(82+u,22.5,8)) for u in(0,16)],[ru(lambda t:62+8*t),floor(-60,115)],yaw=34)
    if ad=='arkabacak':return Anim([sit(u,25,foot=(82+u,20,8)) for u in(-2,14)],[ru(lambda t:28+8*t),floor(-60,110)],yaw=34)
    if ad=='kalca':return Anim([sit(u,25,foot=[(38+u*.3,AN,9),(30+u,50.5,17)],knee=[(.2,1,.1),(.2,.5,1.4)],toe=[0,-30],lean=0) for u in(-5,6)],[ru(lambda t:-1+5.5*t),floor(-65,60)],yaw=-38)
    raise KeyError(ad)
