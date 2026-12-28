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
    J=omuz_(k);c=J['he1'];d=nrm(sub(J['he2'],J['he1']));return M(k,hand=(c[0]+d[0]*2,c[1]+d[1]*2,z),elbow=(d[0],d[1],1.3))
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
def direk(x,z,y=150):
    """tutunulan dik boru"""
    return lambda J,t:[('arka',[(3,[((x,1,z),1.7),((x,y,z),1.7)]),(3,[((x-14,1.4,z),1.7),((x+14,1.4,z),1.7)]),(3,[((x,1.4,z-14),1.7),((x,1.4,z+14),1.7)])])]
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
def makpullover():
    k=M(SEAT,hip=(0,51),torso=-6);S=ordan(k);K=lambda a:M(k,arm=(a+8,7,a-12,-6));lev=lambda J,t:[('arka',[(3,[((S[0],S[1],s*29),1.8),(add(mid(J['haL'],J['haR']),(0,0,s*29)),1.8)]) for s in(1,-1)]),(4,[(3,[(add(mid(J['haL'],J['haR']),(0,0,-29)),1.5),(add(mid(J['haL'],J['haR']),(0,0,29)),1.5)])])]
    return Anim([K(168),K(100),K(56)],[lev,bench(-14,20,back=(58,86)),post(-30,96,29),post(-30,96,-29),lambda J,t:[('arka',[(3,[((-30,96,s*29),1.8),((S[0],S[1],s*29),1.8)]) for s in(1,-1)])],floor(-50,50)],yaw=40)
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
    R=(78,8);F=(92,238)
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
def dbpushpress():
    a=pushpress();y=[(11,146,25),(5,133,25),(0,194,16)]
    for k,h in zip(a.keys,y):k['hand']=h;k['elbow']=(.5,-1,.4)
    return degis(a,db(neu))
def zpress():
    k=dict(hip=(0,10),leg=(90,20,90,16,170));return Anim([M(k,hand=(14,56,24),elbow=(.25,-1,.45)),M(k,hand=(-1,115,21),elbow=(.2,-.6,.7))],[bar(),floor(-40,100)],yaw=48)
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
    k=M(SEAT,hip=(-8,51),torso=30,arm=[(28,4,86,2),(30,8,70,-6)]);return Anim([k,M(k)],[db(lambda J,q,t:(0,-math.sin(math.pi*t),math.cos(math.pi*t)),side='L'),bench(-24,10),floor()],yaw=-42)
def bantpushdown():return degis(pushdown(),cable([(34,195,3),(34,195,-3)],to='LR'))
def makext():
    a=curl('none','scott');a.keys=[M(a.keys[0],arm=(52,3,150,0)),M(a.keys[0],arm=(52,3,56,2))];lev=lambda J,t:[(3,[(3,[(add(J['ha'+q],(-1,-6,0)),1.7),(add(J['ha'+q],(1,6,0)),1.7)]),(3,[(add(J['ha'+q],(0,0,6 if q=='L' else -6)),1.4),((J['el'+q][0],J['el'+q][1],J['ha'+q][2]+(6 if q=='L' else -6)),1.4)])]) for q in 'LR'];a.props=[lev]+a.props;return a
# ---- bacak ----
def halterhack():
    k=dict(foot=(0,AN,13),knee=(1,0,.3),elbow=(-1,0,.1));A,B=M(k,hip=(-12,48),torso=38,head=-12),M(k,hip=(0,88),torso=2)
    def G(q,t):X=-17+5*t;return M(q,hand=(X,kolboyu(M(q,hand=None),X,23),23))
    o=Anim([G(A,0),G(B,1)],[bar(r=20),floor(-55,50)],yaw=48);o.bag=G;return o
def kemersquat():
    a=squat('none',w=20,tout=22,d=52)
    for k in a.keys:k.pop('arm',None);k.update(torso=(k.get('torso') or 0)*.5,hand=(44,96,15),elbow=(0,-1,.4))
    def kol(J,t):
        c=add(J['pel'],(17,-7+3*t,0));y=c[1]-34;P=(74,14,0);e=(P[0]-math.sqrt(66**2-(y-14)**2),y,0);u=nrm(sub(e,P));w=add(P,u,24)
        return [(20,[*[(3,[(add(J['pel'],a),1.5),(add(J['pel'],b),1.5)]) for s in(1,-1) for a,b in(((-2,7,s*18),(11.5,4+7*t,s*11)),((11.5,4+7*t,s*11),(17,-7+3*t,0)))]]),('arka',[(3,[(c,.7),(e,.7)]),(3,[(P,2),(e,2)]),(3,[((74,2,0),2),(P,2)]),(3,[((74,2,-20),2),((74,2,20),2)]),(3,[(add(w,(0,0,-9)),1.6),(add(w,(0,0,9)),1.6)])]),(5,[(4,ring(add(w,(0,0,8)),11))]),(-5,[(4,ring(add(w,(0,0,-8)),11))])]
    def tut(J,t):return [('arka',[(3,[((44,96,s*9),1.6),((44,96,s*26),1.6)]) for s in(1,-1)]+[(3,[((44,2,s*26),1.8),((44,96,s*26),1.8)]) for s in(1,-1)]+[(3,[((44,2,s*26),1.8),((74,2,s*20),1.8)]) for s in(1,-1)])]
    return ekle(a,kol,tut)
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
    a.keys=[sirtel(k) for k in a.keys];a.props=[bar(r=16,at=lambda J:(X,BACK(J)[1],0)),rail(X)]+a.props[1:];return sirtbar(a)
def ziplunge():
    I=lunge('none').keys[-1];I=dict(hip=(0,50),torso=6,foot=[(40,AN,8),(-36,14,-8)],toe=[0,58],knee=(1,-.25,.05),arm=[(-30,8,40,0),(40,8,110,-6)]);P=M(I,hip=(0,86),torso=3,toe=[16,64],foot=[(34,10,8),(-30,17,-8)],arm=[(10,8,60,0),(10,8,60,0)]);U=dict(hip=(0,112),torso=2,foot=[(6,31,8),(-6,31,-8)],toe=[50,50],knee=(1,-.1,.05),arm=[(30,8,90,0),(30,8,90,0)])
    return don_(Anim([I,P,U,cevir(P),cevir(I),cevir(P),cevir(U),P,I],[floor(-60,60)],yaw=38,n=32),3000)
def kazak():
    a=yanlunge();A,B=a.keys;A=M(A,arm=(60,6,90,-10));B=M(B,hip=(-22,36,36),torso=40,head=-18,toe=[0,-34],arm=(80,6,92,-10));return Anim([A,B],[floor(-40,45,64)],yaw=72)
def tersnordik():
    def K(t):return dict(hip=(42*math.sin(rad(t)),8+42*math.cos(rad(t))),torso=t,leg=(-t,5,-90,2,-10),hand=(42*math.sin(rad(t))+46*math.sin(rad(t))+14*math.cos(rad(t))+3,8+42*math.cos(rad(t))+34*math.cos(rad(t))-14*math.sin(rad(t)),4),elbow=(-.2,-1,1))
    return Anim([K(0),K(-22),K(-44)],[floor(-75,45)],yaw=38)
def ghr():
    def K(t,h=0):return dict(hip=(42*math.sin(rad(t)),62+42*math.cos(rad(t))),torso=t,head=h,leg=(-t,4,-90,2,0))
    return Anim([gogusel(K(*q),13,13,5) for q in((90,-8),(64,0),(38,0),(12,0))],[box([(2,50,17),(2,50,-17),(-8,52,17),(-8,52,-17)],r=5),post(-3,48),lambda J,t:[('arka',[(3,[((-44,51,-15),3.6),((-44,51,15),3.6)]),(3,[((-44,73,-15),3.6),((-44,73,15),3.6)]),(4,[((-58,48,17),1.5),((-58,48,-17),1.5),((-58,78,17),1.5),((-58,78,-17),1.5)]),(3,[((-58,62,0),2),((-58,2,0),2)]),(3,[((-58,2,0),2),((-3,2,0),2)])])],floor(-80,95)],yaw=35)
def topcurl():
    S=(-46,13)
    def K(fx,hy):
        a=math.asin((hy-S[1])/48);h=(S[0]+48*math.cos(a),hy);return dict(hip=h,torso=-90-math.degrees(a),head=22+math.degrees(a)*.6,foot=(fx,56,8),toe=-60 if fx>60 else -20,knee=(.1,1,.1),arm=(80,26,90,20))
    A=K(77,23);return Anim([A,K(58,32),K(38,41)],[lambda J,t:[(('arka'),[(4,[((mid(J['anL'],J['anR'])[0]-3,26,0),26)])])],floor(-80,110)],yaw=32)
def tekcurl(pos='yat'):
    a=legcurl(pos);p,q=a.keys[0]['leg'],a.keys[1]['leg'];a.keys=[M(a.keys[0],leg=[p,p]),M(a.keys[1],leg=[q,p])];return degis(a,rulolu('L'))
def deficit():
    a=deadlift();h=8
    for k,(hp,t) in zip(a.keys,(((-37,58),66),((-28,82),55),((0,88+h),0))):k.update(hip=hp,torso=t,foot=(0,AN+h,11))
    a.keys=[sarkan(k) for k in a.keys];return ekle(a,box([(-22,h-2,26),(-22,h-2,-26),(26,h-2,26),(26,h-2,-26),(-22,1.5,26),(26,1.5,26),(-22,1.5,-26),(26,1.5,-26)],r=1.5,z=-1200))
def catalrdl():
    a=rdl('db')
    for k in a.keys:k.update(foot=[(4,AN,9),(-20,AN+6,-9)],toe=[0,40])
    return a
def kurbagakopru():
    k=dict(torso=-90,foot=(33,7,6.5),tout=12,toe=0,knee=(.15,.6,1),arm=(84,20,88,10));return Anim([M(k,hip=(0,10)),M(k,hip=(5,31),torso=-116,head=24)],[floor(-85,60)],yaw=-120,pitch=20)
def tekcalf():
    a=calf('none')
    for k in a.keys:f=k['foot'];k.update(foot=[(0,f[1],5),(-22,f[1]+20,-9)],toe=[k['toe'],70],arm=[(30,10,70,10),(4,10,8,6)])
    H=[solve(k) for k in a.keys];y=mid(H[0]['haL'],H[1]['haL']);x,z=y[0],y[2]
    for k,J in zip(a.keys,H):k.pop('arm');k.update(hand=[(x,y[1],z),J['haR']],elbow=[(0,-1,.4),(-1,0,.2)])
    return ekle(a,direk(x,z))
def smiththrust():
    a=thrust('bar');X=3;a.keys[0]['hip']=(5,20);a.keys[1]['hip']=(2,47)
    for k in a.keys:k['hand']=(X,k['hand'][1]+2.5*(47-k['hip'][1])/27,k['hand'][2])
    a.props=[bar(r=18,at=lambda J:(X,J['pel'][1]+13+2.5*(47-J['pel'][1])/27,0)),rail(X,62,120)]+a.props[1:];return a
def dbthrust():
    a=thrust('bar')
    for k in a.keys:k['hand']=(k['hand'][0]-1,k['hand'][1]+1+3*(47-k['hip'][1])/27,7);k['elbow']=(-.5,-.2,1)
    def f(J,t):c=mid(J['haL'],J['haR']);c=(c[0],c[1],0);return [(20,[(3,[(add(c,(0,0,-16)),1.6),(add(c,(0,0,16)),1.6)]),silindir(add(c,(0,0,14)),add(c,(0,0,20)),7),silindir(add(c,(0,0,-14)),add(c,(0,0,-20)),7)])]
    return degis(a,f)
# ---- karın ----
def barteker():return degis(teker(),bar(r=14,L=30))
def topcrunch():
    k=dict(hip=(12,57),foot=(56,AN,15),knee=(.2,1,.25));return Anim([kafael(M(k,torso=-84,curl=-14,head=4)),kafael(M(k,torso=-80,curl=26,head=12))],[bigball(-8,27),floor(-60,75)],yaw=34)
def topcek():
    a=pushup(yuk=46,ball_=True);A=a.keys[0];S=ordan(A);A=M(A,foot=(-78,57,7),bilekac=35);d=lambda h:M(A,hip=h,torso=90-math.degrees(math.atan2(S[1]-h[1],S[0]-h[0])),knee=(.7,-1,.05))
    def K(h,x):k=d(h);return M(k,foot=(x,57,7),toe=70)
    B=K((-13,70),-34);C=K((-6,64),-56)
    return Anim([A,C,B],[lambda J,t:[('arka',[(4,[((mid(J['anL'],J['anR'])[0]+5,26,0),26)])])],floor(-105,75)],yaw=28)
def sehpacek():
    k=dict(duz=1,hand=(-16,47,17),elbow=(-1,.1,.4),knee=(.2,1,.1),parmak=(1,0,.3));return Anim([M(k,hip=(0,52),torso=-44,foot=(76,46,7),toe=-30),M(k,hip=(0,52),torso=-20,curl=14,foot=(34,58,7),toe=-10)],[bench(-52,12),floor(-60,90)],yaw=-36)
def lmine180():
    R,P=168,(155,5,0);K=[]
    for f in(-90,-45,0,45,90):
        z=27*math.sin(rad(f));y=134-32*(1-math.cos(rad(f)));x=P[0]-math.sqrt(R*R-(y-5)**2-z*z);w=-40*math.sin(rad(f));K.append(dict(hip=(-3,86),foot=(0,AN,19),knee=(1,0,.2),twist=w,torso=6,hand=[(x,y,z+4),(x,y,z-4)],elbow=(0,-.8,.6)))
    return Anim(K,[lambda J,t:(lambda h,u:[('arka',[(3,[(P,1.6),(add(h,u,-6),1.6)]),(4,ring(add(h,u,24),13,u))])])(mid(J['haL'],J['haR']),nrm(sub(P,mid(J['haL'],J['haR'])))),floor(-45,160)],yaw=-34,n=12)
def caprazcrunch():
    r=(145,3,20,2,110);k=dict(hip=(0,10),torso=-90);return Anim([kafael(M(k,curl=2,head=6,leg=[r,r])),kafael(M(k,torso=-88,curl=32,head=10,twist=30,leg=[r,(158,2,52,2,130)]))],[floor(-85,60)],yaw=32)
def agirmekik(kind='situp'):
    a=crunch(kind);
    if kind=='situp':a.keys[1].update(torso=-30,curl=18)
    a.keys=[gogusel({x:y for x,y in k.items() if x not in('hand','elbow')},16,11,13.5) for k in a.keys];a.props=[gplaka(13)]+a.props;return a
def omuzdokun():
    g,sx=duzgovde();g=M(g,foot=(g['foot'][0],g['foot'][1],20),head=-6);d=(sx+2,5,18);J=omuz_(g);t=add(J['shR'],(2,-9,3));B=M(g,hand=[d,yanlis(d)],duz=[1,1],elbow=(-1,0,.2));L=M(g,hand=[t,yanlis(d)],duz=[0,1],elbow=(-.2,-1,.5));R=cevir(L);R['foot']=g['foot']
    return don_(Anim([B,L,B,R,B],[floor(-95,75)],yaw=-30,n=20),2600)
def orumcek():
    g,sx=duzgovde();k=M(g,hand=(sx+2,5,20),elbow=(-1,0,.1),duz=1,bilekac=[92,92]);a=(-78,14.5,7);b=(-2,33,37);n=yanlis;D_=(0,-1,0);Y=(1,.2,.7)
    B=M(k,foot=[a,n(a)],knee=[D_,D_]);L=M(k,foot=[b,n(a)],knee=[Y,D_],toe=[40,72]);R=M(k,foot=[a,n(b)],knee=[D_,Y],toe=[72,40]);return don_(Anim([B,L,B,R,B],[floor(-95,75)],yaw=30,n=20),3000)
def kabloyan():
    a=yanbuk();return degis(a,cable((0,6,-85),to='R'))
def tersplank():
    t=20;h=(80-83*math.cos(rad(t)),8+83*math.sin(rad(t)));k=dict(hip=h,torso=-(90-t),head=12,foot=(80,8,8),knee=(0,1,0),toe=-55);S=ordan(k);return Anim([M(k,duz=1,hand=(S[0]-1,5,20),elbow=(-1,.1,.3))],[floor(-70,100)],yaw=32)
def govdemak():
    def K(w):
        k=M(SEAT,hip=(0,51),twist=w,foot=(38,AN,14));J=omuz_(k);o=[]
        for q,s in(('L',1),('R',-1)):
            c=J['sh'+q];f=(math.cos(rad(w)),0,-math.sin(rad(w)) );o.append((c[0]+f[0]*24,c[1]-16,c[2]+f[2]*24+s*3))
        return M(k,hand=o,elbow=(0,-1,.6))
    pad=lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-7,0)),1.8),(add(J['ha'+q],(0,7,0)),1.8)])]) for q in 'LR']+[('arka',[(3,[(add(J['haL'],(0,-7,0)),1.6),(add(J['haR'],(0,-7,0)),1.6)]),(3,[(add(mid(J['haL'],J['haR']),(0,-7,0)),1.8),((30,60,0),1.8)])])]
    return Anim([K(-34),K(34)],[pad,bench(-15,18),floor()],yaw=-50,pitch=22)
# ---- tüm vücut ----
def olimpik(kop=False,bas='yer',tam=False,jerk=None,p='bar'):
    """silkme ve koparma çeşitleri. bas: yer/aski, tam: derin squatta yakalama, jerk: 'split'/'push', ardından omuzdan yukarı"""
    z=36 if kop else 22.5;f=lambda **k:sarkan(M(dict(hand=(9,40,z)),k))
    kilit=lambda k,zz=z:(lambda S:M(k,hand=(S[0]-1,kolboyu(k,S[0]-1,zz,1),zz),elbow=(0,.2,1)))(omuz_(k)['shL'])
    son=kilit if kop else onraf;ay=dict(foot=(0,AN,14),toe=0)
    bas_=[f(hip=(-34,58 if not kop else 52),torso=58 if not kop else 60,head=-18),f(hip=(-27,75),torso=52,head=-14)] if bas=='yer' else [f(hip=(0,88),torso=0),f(hip=(-22,80),torso=44,head=-12)]
    E=f(hip=(1,96),torso=-3,foot=(0,13,11),toe=36);H=dict(hip=(0,95),torso=-3,foot=(0,13,11),toe=36,hand=(13,106 if not kop else 118,z),elbow=(-.3,.4,1))
    C=son(M(ay,hip=(-15,68),torso=14,knee=(1,0,.4)) if not tam else M(ay,hip=(-20,48),torso=20,head=-6,knee=(1,0,.45)));D_=son(M(ay,hip=(0,88),torso=0));K=[*bas_,E,H,C,D_];W=[0,0,0,0,1,1]
    if not kop:K.insert(4,donus(z));W.insert(4,.3)
    if jerk:
        K.append(onraf(M(ay,hip=(-5,78),torso=2,knee=(1,0,.3))));W.append(1)
        if jerk=='split':X=kilit(dict(hip=(0,72),torso=2,foot=[(30,AN,9),(-38,13,-9)],toe=[0,52],knee=(1,-.1,.1)),24);K+=[X,kilit(dict(hip=(0,88),torso=0,foot=[(0,AN,12),(0,AN,-12)],toe=[0,0]),24)]
        else:K+=[kilit(M(ay,hip=(-6,80),torso=3,knee=(1,0,.3)),24),kilit(M(ay,hip=(0,88),torso=0),24)]
        W+=[0,0]
    return seri(K,W,3)
def seri(K,W,s,yaw=42,sark=2):
    """halter anahtarları; W: barın ön omuzda durduğu anahtarlar"""
    m=len(K)-1
    o=Anim(K,[lambda J,t:bar(r=20,at=rafta(W,t))(J,t),floor(-55,50)],yaw=yaw,n=s*m);o.bag=lambda k,t:sarkan(k) if t*m<=sark+1e-6 else k;return o
def omuzjerk(split=False):
    o=olimpik(jerk='split' if split else 'push');K=o.keys[6:];return seri(K,[1,1,0,0],4,sark=-1)
def yuksekcek():
    f=lambda **k:sarkan(M(dict(hand=(9,40,22)),k));K=[f(hip=(-34,58),torso=58,head=-18),f(hip=(-27,75),torso=52,head=-14),f(hip=(1,96),torso=-3,foot=(0,13,11),toe=36),dict(hip=(0,95),torso=-3,foot=(0,13,11),toe=36,hand=(15,122,22),elbow=(-.1,.6,1))];return seri(K,[0]*4,3)
def tekswing():
    k=dict(foot=(0,AN,25),tout=26,knee=(1,0,.9));return Anim([M(k,hip=(-28,72),torso=62,head=-24,arm=[(-40,-30,-44,-18),(-14,34,-6,20)]),M(k,hip=(0,87),torso=-2,arm=[(86,-10,88,-16),(20,16,34,8)])],[kb('L',lambda J,q:nrm(sub(J['ha'+q],J['el'+q]))),floor(-55,65)],yaw=38)
def _kbyon(w):
    """w: 0 sarkan, 1 ön kolun dışına yaslı. gülle, ön kola dik kulbun çevresinde elin sırtından dolanır -> (yön, kulp ekseni)"""
    def f(J,q):
        a=nrm(sub(J['ha'+q],J['el'+q]));y=lambda v:nrm(sub(v,tuple(x*dot(v,a) for x in a)));n=y(lerp(y((.5,1,0)),y((-.15,0,1)),w));p=rad(150*w)
        return add(tuple(x*math.cos(p) for x in a),n,math.sin(p)),cross(a,n)
    return f
def kbclean(snatch=False):
    k=dict(foot=(0,AN,24),tout=25);r=(-6,18,4,8);A=M(k,hip=(-28,72),torso=62,head=-24,hand=[(-24,58,1),(-14,78,-40)],elbow=(-1,0,.2),knee=(1,0,.9))
    M0=M(k,hip=(-13,82),torso=32,head=-12,hand=[(16,63,4),(-4,78,-37)],elbow=(-.8,0,.4),knee=(1,0,.8))
    M1=M(k,hip=(0,88),torso=0,hand=[(28,104 if not snatch else 128,14),(6,74,-30)],elbow=(-.6,-.4 if not snatch else .5,1))
    S=(15,128,9) if not snatch else (-1,195,17);B=M(k,hip=(0,88),torso=0,hand=[S,(6,74,-30)],elbow=(0,-1,.1) if not snatch else (.2,-.4,1))
    w=lambda t:0 if t<2/3 else t*3-2
    return Anim([A,M0,M1,B],[lambda J,t:kb('L',_kbyon(w(t)))(J,t),floor(-55,50)],yaw=40,n=15)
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
def egimyuru(g=9):
    a=kos('yuru');s=math.tan(rad(g))
    def B(k,t):
        J=solve(k);F=[];T=[];P=[]
        for q,z in(('L',1),('R',-1)):
            p=J['an'+q];v=sub(J['to'+q],J['hl'+q]);F.append((p[0],p[1]+p[0]*s,p[2]));T.append(-math.degrees(math.atan2(v[1],v[0]))-g);kv=sub(J['kn'+q],mid(J['hi'+q],p));P.append((kv[0]+.6,kv[1],.02))
        o={x:y for x,y in k.items() if x!='leg'};return M(o,foot=F,toe=T,knee=P,torso=8)
    a.bag=B;y=lambda x:x*s;a.props=[box([(-60,y(-60)-1.5,22),(-60,y(-60)-1.5,-22),(60,y(60)-1.5,22),(60,y(60)-1.5,-22)],r=2,z=-1500),lambda J,t:[('arka',[(3,[((56,2,e*24),1.7),((66,118,e*24),1.7)]),(3,[((66,118,e*24),1.7),((36,106,e*24),1.7)])]) for e in(1,-1)]+[('arka',[(4,[((64,116,18),2.5),((64,116,-18),2.5),((69,130,18),2.5),((69,130,-18),2.5)])])],floor(-70,75)];return a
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
def kayak():
    k=dict(foot=(0,AN,11));return Anim([M(k,hip=(0,89),torso=4,arm=(146,5,158,0)),M(k,hip=(-12,82),torso=30,head=-10,arm=(70,5,96,2)),M(k,hip=(-24,76),torso=52,head=-20,arm=(-18,7,-22,5),knee=(1,0,.15))],[cable([(46,205,9),(46,205,-9)],to='LR'),box([(50,2,10),(50,2,-10),(50,208,10),(50,208,-10)],r=3,z='arka'),floor(-50,70)],yaw=36,n=10)
def tirtil():
    g,sx=duzgovde();x=g['foot'][0];A=dict(hip=(x,88),foot=(x,AN,7),toe=0,duz=0,hand=(x+6,78,25),elbow=(-.6,0,1));B=dict(hip=(x-12,86),torso=128,curl=26,head=16,foot=(x,AN,7),toe=0,duz=1,hand=(x+26,5,17),elbow=(-.6,0,1),knee=(1,0,.1));C=dict(hip=(x+10,84),torso=132,head=4,foot=(x,AN+1,7),toe=8,duz=1,hand=(x+70,5,17),elbow=(-.6,0,1),knee=(1,0,.1));D_=dict(hip=(x+42,64),torso=106,head=-4,foot=(x,9,7),toe=50,duz=1,hand=(x+104,5,18),elbow=(-.6,0,1),knee=(1,0,.1));return Anim([A,B,C,D_,M(g,duz=1,hand=(sx+2,5,19),elbow=(-1,0,.2),toe=72)],[floor(-110,75)],yaw=30,n=20)
def yatikbisiklet():
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(52+s*15*math.cos(a),44+s*15*math.sin(a));return dict(hip=(-16,46),torso=-22,head=10,hand=(-10,40,21),elbow=(-1,0,.4),foot=[(*p(1),9),(*p(-1),-9)],toe=-50,knee=(.2,1,.05))
    ped=lambda J,t:[('arka',[(3,[((58,44,0),1.8),(add(J['anR'],(8,-4,0)),1.8)])]),('on',[(3,[((58,44,9),1.8),(add(J['anL'],(8,-4,3)),1.8)])])]
    return don_(Anim([K(i) for i in range(9)],[ped,bench(-30,-2,36,back=(56,74)),lambda J,t:[('arka',[(4,ring((60,40,0),20)),(3,[((60,40,0),1.8),((66,104,0),1.8)]),(4,[((64,102,10),2.5),((64,102,-10),2.5),((68,116,10),2.5),((68,116,-10),2.5)]),(3,[((-14,8,0),2),((60,16,0),2)])])]+[('arka',[(3,[((-17,36,s*21),1.6),((-3,40,s*21),1.6)])]) for s in(1,-1)],floor(-60,85)],yaw=32,n=16),1100)
# ---- esneme ----
def esneme2(ad):
    std=dict(hip=(0,89));F=floor;r=(2,8,4,6);yat=dict(hip=(0,10),torso=-90)
    if ad=='yatarka':
        def K(a,b):
            k=M(yat,leg=[(a,2,b,2,b+84),(145,3,20,2,110)],head=6);J=omuz_(k);p=lerp(J['hiL'],J['knL'],.72);n=nrm(cross(nrm(sub(J['knL'],J['hiL'])),(0,0,1)));p=add(p,n,-14.5 if n[0]>0 else 14.5);return M(k,hand=[(p[0],p[1],p[2]+4),(p[0],p[1],p[2]-6)],elbow=(.2,-.6,1))
        return esne(K(148,116),K(174,168),yaw=-58,P=[F(-85,70)])
    if ad=='ayrik':
        k=dict(hip=(0,10),leg=(90,38,90,38,168),duz=1,elbow=(-.6,.2,1));return esne(M(k,torso=6,hand=(40,5,12)),M(k,torso=40,curl=16,head=6,hand=(68,5,12)),yaw=-48,P=[F(-35,95,75)],pitch=20)
    if ad=='gogusac':
        k=M(std,elbow=(-.2,0,1));return esne(M(k,hand=(-20,83,3.4)),M(k,torso=-4,shrug=-2,hand=(-42,93,3.4)),yaw=-125)
    if ad=='kanat':
        k=dict(leg=(0,4,-90,2,-10),duz=1,parmak=(1,0,.05));return esne(M(k,hip=(-6,49),torso=52,head=-6,hand=(76,47.6,15),elbow=(.1,-1,.6)),M(k,hip=(-24,47),torso=93,head=8,hand=(76,47.6,15),elbow=(.1,-1,.6)),yaw=35,P=[box([(64,43,24),(64,43,-24),(96,43,24),(96,43,-24)],r=3),post(80,40),F(-85,110)])
    if ad=='bilekters':return bilekcek(-80)
    if ad=='cene':
        k=dict(hip=(0,89));G=lambda b,c:(lambda h,d:M(k,head=b,curl=c,hand=(h['he2'][0]-d[0]*9,h['he2'][1]-d[1]*9,4),elbow=(.7,-.2,1)))(solve(M(k,head=b,curl=c,arm=r)),(math.cos(rad(b+c)),-math.sin(rad(b+c))));return esne(G(0,0),G(22,2),G(44,5),yaw=48)
    if ad=='kalcacevir':
        def K(a):x,z=9*math.cos(a),11*math.sin(a);return dict(hip=(x-2,87,z),foot=(0,AN,19),torso=-x*.9,lean=-z*1.1,hand=[(x-3,99,z+17),(x-3,99,z-17)],elbow=(-.5,.1,1))
        return don_(esne(*[K(2*math.pi*i/8) for i in range(9)],yaw=-50,n=16),2600)
    if ad=='oturdon':
        k=dict(hip=(0,10),foot=[(82,9,5),(34,AN,27)],toe=[-80,0],knee=[(0,1,0),(.1,1,0)]);return esne(M(k,torso=4,hand=[(26,46,6),(-20,5,-20)],duz=[0,1],elbow=[(0,-1,.5),(-1,.2,.4)]),M(k,torso=2,twist=40,hand=[(34,34,-22) if 0 else (30,42,-14),(-26,5,-10)],duz=[0,1],elbow=[(.2,-1,.2),(-1,.2,.4)]),yaw=-40,P=[F(-50,105)])
    if ad=='mutlu':
        def K(x,y,z):return M(yat,head=4,foot=(x,y,z),toe=-90,tout=0,knee=(-1,0,.9),hand=(x-3,y+5,z+3),elbow=(.2,-.2,1))
        return esne(K(-2,56,22),K(-8,48,32),yaw=40,P=[F(-85,50,50)],pitch=20)
    if ad=='kurbaga':
        k=dict(leg=(18,58,-90,2,-10));return esne(M(k,hip=(-4,32),torso=80,head=-14,hand=(48,13,16),elbow=(-1,-.4,.2)),M(k,leg=(18,65,-90,2,-10),hip=(-20,28),torso=84,head=-12,hand=(38,8,16),elbow=(-1,-.2,.4)),yaw=104,P=[F(-80,70,65)],pitch=10)
    if ad=='ayakyuksek':
        k=dict(foot=[(76,56,9),(0,AN,-9)],toe=[-62,0],knee=[(0,1,0),(1,0,.1)]);return esne(M(k,hip=(0,88),torso=4,arm=(30,8,50,2)),M(k,hip=(-4,87),torso=46,curl=8,head=-4,hand=(52,66,9),elbow=(-.4,-.4,1)),yaw=34,P=[box([(60,45,18),(60,45,-18),(98,45,18),(98,45,-18),(60,2,18),(98,2,18),(60,2,-18),(98,2,-18)],r=2,z='arka'),F(-45,105)])
    if ad=='doksan':
        k=dict(hip=(0,13),foot=[(36,8,-12),(-40,8,-50)],toe=[60,60],tout=[-70,60],knee=[(.6,.05,1),(.6,.05,1)]);return esne(M(k,torso=8,duz=0,hand=[(30,34,14),(26,34,-14)],elbow=(-.6,0,1)),M(k,torso=48,curl=6,head=-6,duz=1,hand=[(58,5,18),(56,5,-14)],elbow=(-.4,0,1)),yaw=-50,pitch=24,P=[F(-65,75,75)])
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
        def K(u):
            g=dict(hip=(u-4,28),torso=80,head=-14,foot=(u-87,19,8),toe=80,knee=(0,-1,0));S=ordan(g);return M(g,hand=(62,6,14),elbow=(-1,-.6,.2))
        return Anim([K(0),K(14)],[ru(lambda t:-28+7*t),floor(-110,75)],yaw=30)
    sit=lambda u,hy,**k:M(dict(hip=(u,hy),torso=-22,head=10,duz=1,hand=(-30,5,21),elbow=(-1,0,.4),knee=(0,1,0),toe=-60),k)
    if ad=='baldir':return Anim([sit(u,20,foot=(82+u,23,8)) for u in(0,16)],[ru(lambda t:62+8*t),floor(-60,115)],yaw=34)
    if ad=='arkabacak':return Anim([sit(u,25,foot=(82+u,20,8)) for u in(-2,14)],[ru(lambda t:28+8*t),floor(-60,110)],yaw=34)
    if ad=='kalca':return Anim([sit(u,25,foot=[(38+u*.3,AN,9),(30+u,48,17)],knee=[(.2,1,.1),(.2,.5,1.4)],toe=[0,-30],lean=0) for u in(-5,6)],[ru(lambda t:-1+5.5*t),floor(-65,60)],yaw=-38)
    raise KeyError(ad)
