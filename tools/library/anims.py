"""Hareket kalıpları. Her işlev bir Anim döndürür; duruşlar body.solve ile çözülür."""
from body import *
FL=(0,AN,11);SEAT=dict(foot=(40,AN,13),knee=(.3,1,.2))
neu=lambda J,q,t:cross((0,0,1),nrm(sub(J['ha'+q],J['el'+q])))
fw=(1,0,0)
def M(*a,**k):
    o={}
    for x in a:o.update(x)
    o.update(k);return o
def grip(p,**k):
    """yük: bar, ez, db, notr (nötr tutuş dambıl), kb, plate, none"""
    return {'bar':lambda:[bar(**k)],'kisa':lambda:[bar(r=11,L=34)],'ez':lambda:[bar(r=12,L=36,ez=1)],'db':lambda:[db()],'notr':lambda:[db(neu)],'none':lambda:[],'plaka':lambda:[plate()],'kb':lambda:[kb()],'top':lambda:[ball(r=11)],'mak':lambda:[lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,0,-6)),1.8),(add(J['ha'+q],(0,0,6)),1.8)])]) for q in 'LR']]}[p]()
def plate(r=13,kol=False):
    """iki yanından tutulan plaka; kol: düzlemi ön kollarla birlikte döner"""
    return lambda J,t:[(12,[(4,ring(mid(J['haL'],J['haR']),r,nrm(cross((0,0,1),nrm(sub(mid(J['haL'],J['haR']),mid(J['elL'],J['elR']))))) if kol else (1,0,0)))])]
def ball(r=10,off=(0,0,0),at=None):return lambda J,t:[(4,[(4,[(add(at(J) if at else mid(J['haL'],J['haR']),off),r)])])]
def kb(side='mid',yon=None):
    """kettlebell: yatay kulp, iki kol, gövde. yon(J,q): kulptan gövdeye yön ya da (yön, kulp ekseni)"""
    def f(J,t):
        o=[]
        for q in(['mid'] if side=='mid' else side):
            h=mid(J['haL'],J['haR']) if q=='mid' else J['ha'+q];d=yon(J,q) if yon else nrm(sub(h,mid(J['elL'],J['elR']))) if q=='mid' else (0,-1,0)
            d,a=(nrm(d[0]),d[1]) if yon and isinstance(d[0],tuple) else (nrm(d),None);a=a or (0,0,1) if q=='mid' or a else cross(d,(1,0,0)) if abs(d[0])<.8 else (0,0,1);a=nrm(sub(a,tuple(x*dot(a,d) for x in d)));g=5.6 if q!='mid' else 7;c=add(h,d,14)
            o.append((10,[(3,[(add(h,a,-g),1.5),(add(h,a,g),1.5)]),(3,[(add(h,a,-g),1.5),(add(add(h,d,8),a,-g*.75),1.7)]),(3,[(add(h,a,g),1.5),(add(add(h,d,8),a,g*.75),1.7)]),(4,[(c,8.6)])]))
        return o
    return f
def dikdb(ust=0,L=14,r=6):
    """iki elle dik tutulan dambıl; ust: üst başın ele göre yeri"""
    def f(J,t):
        h=mid(J['haL'],J['haR']);d=(0,-1,0);a=add(h,(0,1,0),ust);return [(12,[silindir(add(a,(0,1,0),2.4),add(a,(0,1,0),-2.4),r),(3,[(a,1.5),(add(a,d,L),1.5)]),silindir(add(a,d,L-2.4),add(a,d,L+2.4),r)])]
    return f
def halat_(p,q,n=9,dalga=None):
    """iki nokta arasında kıvrımlı halat"""
    N=[add(lerp(p,q,i/n),dalga(i/n) if dalga else (0,0,0)) for i in range(n+1)];return ('arka',[(6,[(a,1.5),(b,1.5)]) for a,b in zip(N,N[1:])])
def rail(x=0,z=62,y=190):return lambda J,t:[('arka',[(3,[((x,0,s*z),1),((x,y,s*z),1)])]) for s in(1,-1)]
def post(x,y,z=0,r=2):return lambda J,t:[('arka',[(3,[((x,0,z),r),((x,y,z),r)])])]
def bigball(x,y,r=27,z='arka'):return lambda J,t:[(z,[(4,[((x,y,0),r)])])]
def on(a):a.yaw=-abs(a.yaw);return a
def don_(a,sure):a.dongu=True;a.sure=sure;return a
def yere(k,y=AN):
    J=solve(k);h=k['hip'];return M(k,hip=(h[0],h[1]-min(tabanalt(J,'L'),tabanalt(J,'R'))+y-AN))
def basma(k,t=0):
    """açıyla yazılmış adımlarda ayak, bilek ya da diz yere batıyorsa kalça o kadar yükselir"""
    J=solve(k);e=max(max(0,-tabanalt(J,q)) for q in 'LR');e=max(e,*(6-J['kn'+q][1] for q in 'LR'))
    if e<.05:return k
    h=k['hip'];return M(k,hip=(h[0],h[1]+e,*h[2:]))
KOL=58.85
def omuz_(k):return solve({a:b for a,b in k.items() if a not in('hand','elbow')})
def kolboyu(k,x,z,yon=-1):
    """kol dümdüzken elin yüksekliği: yon -1 aşağı, 1 yukarı"""
    S=omuz_(k)['shL'];return S[1]+yon*math.sqrt(max(1,KOL**2-(x-S[0])**2-(z-S[2])**2))
def bacakon(J,y):
    """bu yükseklikte bacağın ön yüzü"""
    o=[]
    for q in 'LR':
        for a,ra,b,rb in(('an'+q,3.7,'kn'+q,5.8),('kn'+q,6.2,'hi'+q,8.6)):
            A,B=J[a],J[b]
            if min(A[1],B[1])<=y<=max(A[1],B[1])+3:t=min(1,(y-A[1])/((B[1]-A[1]) or 1));o.append(A[0]+(B[0]-A[0])*t+ra+(rb-ra)*t)
    if y>70:o.append(J['pel'][0]+10.5)
    return max(o or [0])
def sarkan(k,x=None):
    """yük düz kollardan sarkar, bar bacağın önünden kayar; x verilirse hat sabit"""
    z=k['hand'][2];J=omuz_(k);X=x if x is not None else k['hand'][0]
    for _ in range(4):
        y=kolboyu(k,X,z)
        if x is None:X=bacakon(J,y)+2.8
    return M(k,hand=(X,y,z),elbow=(-1,0,.1))
def onraf(k):
    """ön omuz rafı: üst kol yere yakın paralel"""
    J=omuz_(k);S=mid(J['shL'],J['shR']);return M(k,hand=(S[0]+8.5,S[1]+7,20),elbow=(.65,-.6,-.5))
def duzgovde(y=5):
    """kollar düzken omzun el üstünde kaldığı düz gövde"""
    a,b=8,45
    for _ in range(24):
        m=(a+b)/2;J=omuz_(govde(m))
        if J['shL'][1]>y+49.1:b=m
        else:a=m
    J=omuz_(govde(m));return govde(m),J['shL'][0]
# ---- kol: biceps ----
def curl(p='db',pos='ayak',side=None,rev=False,wide=0,drag=False,yaw=48):
    a,b=((7,4+wide,17,3+wide) if p in('bar','ez','cable','plaka') else (6,8,15,7) if p=='db' else (2,4+wide,8,3+wide)),(12,4+wide,148,3+wide);k=dict(hip=(0,89));pr_=[floor()]
    if wide<0:a,b=(11,1,24,3+2.5*wide),(12,1,148,3+2.5*wide)
    if p=='plaka':a,b=(7,-1,17,-5),(12,-1,146,-6)
    if drag:b=(-42,6,112,3)
    if pos=='otur':k=M(SEAT,hip=(0,51));pr_=[bench(-14,20),floor()];a,b=((2,15,8,17),(12,12,148,8)) if p in('db','notr') else (a,b)
    if pos=='egik':k=M(SEAT,hip=(0,51),torso=-38);a,b=(-6,6,-2,4),(4,6,138,4);pr_=[bench(-12,20,back=(62,52)),floor()]
    if pos=='scott':k=M(SEAT,hip=(-8,51),torso=16);a,b=(52,3,48,2),(52,3,158,2);pr_=[bench(-22,10),box([(13,81,25),(13,81,-25),(39,60.5,25),(39,60.5,-25)]),post(26,68),floor()]
    if pos=='orumcek':k=dict(hip=(-30,74),torso=48,foot=(-50,AN,12));a,b=(0,3,4,2),(0,3,140,2);pr_=[box([(-14,72,13),(-14,72,-13),(16,102,13),(16,102,-13)]),post(0,84),floor(-60,45)]
    if pos=='kons':k=M(SEAT,hip=(-6,51),torso=42,foot=(28,AN,24),knee=(.4,1,.5));a,b=(12,4,6,-2),(16,4,138,-14);pr_=[bench(-22,14),floor()]
    if pos=='yat':k=dict(hip=(0,8),torso=-90,foot=(80,7,8),knee=(0,1,0));a,b=(90,5,117,3),(90,5,230,4);pr_=[floor(-80,95)]
    A,B=M(k,arm=a),M(k,arm=b)
    if side=='alt':A,B=M(k,arm=[a,b]),M(k,arm=[b,a])
    if side=='tek':
        rest=(60,20,-20,-40) if pos=='kons' else (4,8,10,6);A,B=M(k,arm=[a,rest]),M(k,arm=[b,rest])
    q=[]
    if p in('cable','rope'):q=[cable((70,6,0) if pos!='yat' else (150,27,0),grip=9) if p=='cable' else halatuc((70,6,0))]
    elif p=='cable1':q=[cable((70,6,17),to='L')]
    elif p=='band':q=[cable([(0,2,8),(0,2,-8)],to='LR')]
    elif side=='tek' and p in('db','notr'):q=[db(neu if p=='notr' else None,side='L')]
    elif p=='plaka':
        o=Anim([A,B],[plate(kol=True)]+pr_,yaw=yaw);o.el={'*':-25};return o
    else:q=grip(p) if not(p=='ez' and rev) else [bar(r=12,L=36,ez=-1)]
    return Anim([A,B],q+pr_,yaw=yaw)
def zottman():
    a=curl();A,B=a.keys;w=lambda t:0 if t<.25 else (t-.25)*4 if t<.5 else 1 if t<.75 else 1+(t-.75)*4
    return don_(Anim([A,B,B,A,A],[db(lambda J,q,t:(math.sin(math.pi*w(t)),0,math.cos(math.pi*w(t)))),floor()],yaw=48,n=24),5200)
def bayes():
    k=dict(hip=(4,88),torso=4,foot=[(-14,AN,9),(20,AN,-9)],knee=(1,0,.1));r=(4,8,8,6);return Anim([M(k,arm=[(-34,6,-30,4),r]),M(k,arm=[(-22,6,118,4),r])],[cable((-78,8,14),to='L'),floor(-85,45)],yaw=40)
def hicurl():return Anim([dict(arm=(0,92,0,96)),dict(arm=(4,92,4,232))],[cable([(0,170,120),(0,170,-120)],to='LR'),floor()],yaw=-80)
def makinecurl():
    a=curl('none','scott');a.props=[bar(plate=False,L=18)]+a.props[0:];return a
def bilek(ters=0):
    k=M(SEAT,hip=(-8,51),torso=34,arm=(28,4,86,2));w=(50,-45) if not ters else (-50,45)
    return Anim([M(k,wrist=-abs(w[0])),M(k,wrist=48)],[bar(r=9,L=26),bench(-24,10),floor()],yaw=38)
def caprazcurl():
    k=dict(hip=(0,89));r=(2,6,6,4);return Anim([M(k,arm=[(2,6,6,2),r]),M(k,arm=[(16,2,140,-34),r])],[db(neu),floor()],yaw=48)
# ---- omuz ----
def press(p='bar',pos='ayak',w=24,back=False,arnold=False,one=False,yaw=48):
    y=0 if pos=='ayak' else -38;k=dict(hip=(0,89)) if pos=='ayak' else M(SEAT,hip=(0,51));P=[floor()]
    if pos!='ayak':P=[bench(-12,20,back=(60,86)),floor()]
    if pos=='diz':k=dict(hip=(0,50),foot=[(28,AN,11),(-34,8,-11)],knee=(1,-.2,.1),toe=[0,55]);y=-39;P=[floor()]
    a=(-7 if back else 13,136+y,w+9 if back else w);b=(-2,194+y,w+6 if back else w-3);el=(.25,-1,.45) if not back else (-.12,-1,1.1)
    if p in('db','notr','kb1'):a=(3,144+y,31);b=(0,195+y,15);el=(.1,-1,.5)
    if p=='smith':a=(11,136+y,w);b=(11,192+y,w-3)
    if arnold:a=(26,136+y,10);el=(.6,-1,.1)
    A,B=M(k,hand=a,elbow=el),M(k,hand=b,elbow=(.2,-.6,.7))
    if one:
        r=(4,79+y,-22);A,B=M(k,hand=[a,r],elbow=(0,-1,.4)),M(k,hand=[(b[0],b[1],17),r],elbow=(0,-1,.5))
    q=[db(lambda J,q_,t:(math.sin(math.pi*t)*.95,0,math.cos(math.pi*t)))] if arnold else [db(neu if p=='notr' else None,side='L' if one else 'LR')] if p in('db','notr') else [kb('L',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.75,0,.55 if q=='L' else -.55)))] if p=='kb1' else grip(p) if p!='smith' else [bar(),rail(11)]
    return Anim([A,B],q+P,yaw=yaw)
def pushpress(jerk=False):return Anim([dict(hip=(0,89),hand=(13,136,22),elbow=(.5,-1,.3)),dict(hip=(-6,76),hand=(8,123,22),elbow=(.5,-1,.3),knee=(1,0,.3)),dict(hip=(0,89),hand=(0,194,22),elbow=(.2,-.6,.7))],[bar(),floor()],yaw=48)
def disa(J,q):
    """üst kolun dış yüzü"""
    u=nrm(sub(J['el'+q],J['sh'+q]));s=1 if q=='L' else -1;return nrm((0,abs(u[2]),-u[1]*s))
def raise_(dir='yan',p='db',pos='ayak',one=False,yaw=62,top=88):
    k=dict(hip=(0,89));P=[floor()]
    if pos=='otur':k=M(SEAT,hip=(0,51));P=[bench(-14,20),floor()]
    a,b=((3,8,6,6),(12,top,14,top-7)) if dir=='yan' else ((11,4,19,3),(top,4,top+2,3)) if dir=='on' else ((8,8,10,6),(150,28,152,24))
    if dir=='on':yaw=42
    if dir=='on' and pos=='otur':a,b=(2,17,6,15),(top,9,top+2,7)
    if p=='plaka':a,b=(15,-3.4,19,-4),(top,-3.4,top+2,-4)
    A,B=M(k,arm=a),M(k,arm=b)
    if one=='alt':A,B=M(k,arm=[a,b]),M(k,arm=[b,a])
    elif one:A,B=M(k,arm=[a,(2,8,4,6)]),M(k,arm=[b,(2,8,4,6)])
    if p=='db':q=[db((1,0,0) if dir=='yan' else None,side='L' if one is True else 'LR')]
    elif p=='cable':q=[cable((6,4,-48) if dir=='yan' else (-60,6,0),to='L' if one else 'mid')]
    elif p=='band':q=[cable([(0,2,8),(0,2,-8)],to='LR')]
    elif p=='mak':
        A,B=[M(k,arm=x) for x in((6,10,92,6),(14,88,92,20))];P=[bench(-14,20,back=(58,90)),floor()]
        q=[lambda J,t:[(3,[(4,[(add(lerp(J['sh'+q_],J['el'+q_],.55),disa(J,q_),7.2),4.5),(add(J['el'+q_],disa(J,q_),6.4),4.5)])]) for q_ in 'LR']]
    else:q=grip(p)
    return Anim([A,B],q+P,yaw=yaw)
def upright(p='bar',yaw=55):
    q=[cable((64,4,0))] if p=='cable' else [cable([(0,2,8),(0,2,-8)],to='LR')] if p=='band' else grip(p) if p!='smith' else [bar(),rail(14)]
    return Anim([dict(hip=(0,89),hand=(13,78,15),elbow=(-.2,0,1)),dict(hip=(0,89),hand=(15,122,14),elbow=(0,.5,1))],q+[floor()],yaw=yaw)
def shrug(p='bar',yaw=50):
    q=[cable((64,4,0))] if p=='cable' else grip(p) if p!='smith' else [bar(),rail(12)]
    a=(10,5,12,4) if p not in('db','notr') else (2,7,4,5);return Anim([dict(arm=a,shrug=-1),dict(arm=a,shrug=9)],q+[floor()],yaw=yaw)
def rear(p='db',pos='egil',one=False,yaw=66):
    a,b=(2,6,2,3),(2,84,2,76)
    if pos=='egil':k=dict(hip=(-20,82),torso=72,head=-20,knee=(1,0,.1));P=[floor(-50,55)]
    if pos=='yuzustu':k=dict(hip=(-20,57),torso=86,foot=(-99,38,10),knee=(0,-1,0),toe=60);P=[bench(-26,38,46),floor(-80,60)]
    if pos=='otur':k=M(SEAT,hip=(0,51),torso=66,foot=(34,AN,9));P=[bench(-20,16),floor()]
    if pos=='pec':k=M(SEAT,hip=(0,51));a,b=(88,4,88,2),(88,84,88,76);P=[bench(-14,20),box([(12,62,9),(12,62,-9),(12,92,9),(12,92,-9)]),floor()];yaw=45
    if pos=='bant':k=dict(hip=(0,89));a,b=(88,4,88,2),(88,82,88,78);P=[floor()];yaw=-15
    if pos=='yuz':k=dict(hip=(0,89),torso=-4);a,b=(88,4,88,-6),(94,82,152,-32);P=[floor()];yaw=48
    A,B=M(k,arm=a),M(k,arm=b)
    if one:A,B=M(k,arm=[a,(2,6,2,3)]),M(k,arm=[b,(2,6,2,3)])
    q={'db':lambda:[db((1,0,0),side='L' if one else 'LR')],'cable':lambda:[cable([(6,20,-70),(6,20,70)],to='LR')],'band':lambda:[(lambda J,t:[(2,[(3,[(p,.7) for p in(J['haL'],*[(max(mid(J['haL'],J['haR'])[0],J['nek'][0]+17),J['haL'][1],z) for z in((15,-15) if mid(J['haL'],J['haR'])[0]<J['nek'][0]+34 else ())],J['haR'])])])])],'pec':lambda:[lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-7,0)),1.6),(add(J['ha'+q],(0,9,0)),1.6)])]) for q in 'LR']],'face':lambda:[halatuc((110,136,0),30)]}[p]()
    return Anim([A,B],q+P,yaw=yaw)
def rotasyon(ic=False):
    k=dict(hip=(0,89));a,b=(2,4,88,-38),(2,4,88,56)
    K=[M(k,arm=[a,(2,8,4,6)]),M(k,arm=[b,(2,8,4,6)])];return Anim(K[::-1] if ic else K,[cable((6,108,90 if ic else -80),to='L'),floor()],yaw=62)
def kuban():return Anim([dict(arm=(4,8,6,4)),dict(arm=(4,86,4,4)),dict(arm=(4,88,176,4)),dict(arm=(4,168,178,4))],[db(),floor()],yaw=66)
# ---- göğüs ----
def yatpoz(ac):
    """sırtlık açısı: 0 düz, + eğimli, - ters eğimli"""
    if ac>=0:return dict(hip=(0,52),torso=-(90-ac),foot=(44,AN,20),knee=(.2,1,.25)),[bench(-70 if ac==0 else -6,14,43,back=(72,ac) if ac else None),floor(-85,65)]
    return dict(hip=(0,60),torso=-(90-ac),foot=(48,30,9),toe=10,knee=(.3,1,.1)),[bench(-70,14,43,legs=True) if 0 else box([(8,50,13),(8,50,-13),(-64,50+math.tan(rad(ac))*64,13),(-64,50+math.tan(rad(ac))*64,-13)]),post(-28,34),post(4,48),box([(31,57,15),(31,57,-15)],r=4,z=-40),box([(56,37,15),(56,37,-15)],r=4,z=12),lambda J,t:[('arka',[(3,[((6,46,0),1.8),((44,44,0),1.8)]),(3,[((31,57,0),1.8),((31,45,0),1.8)]),(3,[((44,44,0),1.8),((56,37,0),1.8)])])],floor(-85,75)]
def altlastik(S):
    """sehpanın altından geçen lastik"""
    x,y=S['shL'][0]-3,S['hiL'][1]-14
    def f(J,t):
        a,b=(x,37.5,15.5),(x,37.5,-15.5);return [('arka',[(3,[(J['haL'],.7),(a,.7)]),(3,[(a,.7),(b,.7)]),(3,[(b,.7),(J['haR'],.7)])])]
    return f
def bench_(p='bar',ac=0,w=31,one=False,yaw=38,boyun=False):
    k,P=yatpoz(ac);J=solve(k);t=rad(k['torso']);u=(math.sin(t),math.cos(t));f=(math.cos(t),-math.sin(t));S=mid(J['shL'],J['shR']);e=44 if boyun else 35 if ac>=0 else 33
    lo=(u[0]*e+f[0]*15+k['hip'][0],k['hip'][1]+u[1]*e+f[1]*15);hi=(S[0]+(2 if ac<=0 else 3),S[1]+56)
    wl,wh=(w,w-1) if p not in('db','notr') else (33,15);el=(-u[0]*.8,-1,.75) if w>18 else (-u[0]*1.6,-1,.15)
    if p=='notr':el=(-u[0]*2,-1,.3);wl=24
    A,B=M(k,hand=(*lo,wl),elbow=el),M(k,hand=(*hi,wh),elbow=el)
    if p=='smith':hi=(lo[0],hi[1]);A,B=M(k,hand=(*lo,wl),elbow=el),M(k,hand=(*hi,wh),elbow=el)
    if one:r=(k['hip'][0]+u[0]*17+f[0]*15,k['hip'][1]+u[1]*17+f[1]*15,-7);A,B=M(k,hand=[(*lo,wl),r],elbow=el),M(k,hand=[(*hi,16),r],elbow=el)
    q=[bar(r=17),rail(lo[0])] if p=='smith' else [db(neu if p=='notr' else None,side='L' if one else 'LR')] if p in('db','notr') else [cable([(-10,0,70),(-10,0,-70)],to='LR')] if p=='cable' else [altlastik(J)] if p=='band' else [bar(r=17)]
    return Anim([A,B],q+P,yaw=yaw)
def yerpress(p='db',one=False):
    a=bench_(p,0,one=one);
    for k in a.keys:
        k.update(hip=(0,9),foot=(46,AN,14),knee=(0,1,.1));k['hand']=[(h[0],h[1]-43,h[2]) for h in k['hand']] if isinstance(k['hand'],list) else (k['hand'][0],k['hand'][1]-43,k['hand'][2])
    a.keys[0]['hand']=(lambda h:[(h[0][0],37,h[0][2]),h[1]] if isinstance(h,list) else (h[0],37,h[2]))(a.keys[0]['hand']);a.props=a.props[:1]+[floor(-85,65)];return a
def fly(p='db',ac=0,one=False,yaw=52):
    k,P=yatpoz(ac);a,b=(180,84,180,60),(180,4,180,-20)
    A,B=M(k,arm=a),M(k,arm=b)
    if one:A,B=M(k,arm=[a,(60,10,40,-20)]),M(k,arm=[b,(60,10,40,-20)])
    q=[db((1,0,0),side='L' if one else 'LR')] if p=='db' else [cable([(-30,8,115),(-30,8,-115)],to='LR')]
    return Anim([A,B],q+P,yaw=yaw)
def cross_(yer='ust',yaw=52):
    y,a,b={'ust':(185,(66,82,70,58),(38,4,44,-21)),'orta':(125,(82,84,84,60),(84,4,86,-21)),'alt':(8,(28,58,34,34),(100,4,104,-21)),'bant':(125,(82,84,84,60),(84,4,86,-21))}[yer]
    return Anim([dict(hip=(0,88),torso=14,foot=[(22,AN,9),(-22,AN,-9)],arm=a),dict(hip=(0,88),torso=14,foot=[(22,AN,9),(-22,AN,-9)],arm=b)],[cable([(-26,y,105),(-26,y,-105)],to='LR'),floor()],yaw=yaw)
def pec():return Anim([M(SEAT,hip=(0,51),arm=(80,82,86,60)),M(SEAT,hip=(0,51),arm=(86,3,88,-19))],[lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-7,0)),1.6),(add(J['ha'+q],(0,9,0)),1.6)])]) for q in 'LR'],bench(-12,20,back=(60,88)),floor()],yaw=48)
def makpress(ac=0):
    y={0:86,1:92,-1:80}[ac];y2={0:88,1:116,-1:66}[ac]
    return Anim([M(SEAT,hip=(0,51),torso=-8,hand=(14,y,28),elbow=(-.8,-.5,.9)),M(SEAT,hip=(0,51),torso=-8,hand=(48,y2 if ac>=0 else 72,20),elbow=(-.4,-.6,1))],[lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-6,0)),1.8),(add(J['ha'+q],(0,6,0)),1.8)])]) for q in 'LR'],bench(-12,20,back=(62,82)),floor()],yaw=45)
def govde(th,yh=5,ayak=(-78,14.5)):
    """topuktan omuza düz gövde: ayak parmağı sabit, kalça ve omuz aynı doğruda"""
    L=83;t=rad(th);hip=(ayak[0]+L*math.cos(t),ayak[1]+L*math.sin(t));return dict(hip=hip,torso=90-th,foot=(ayak[0],ayak[1],7),knee=(0,-1,0),toe=66+th*.5,tout=0)
def pushup(w=25,el='ac',yuk=0,el_y=0,diz=False,ball_=False,yaw=26,one=False,alt=27,ust=None):
    """yuk: ayak yüksekliği, el_y: el yüksekliği"""
    ay=(-78,(10 if ball_ else 14.5)+yuk);J0=None
    def th(sy):  # omuz yüksekliği -> gövde açısı
        return math.degrees(math.asin(max(-.6,min(.95,(sy-ay[1])/(83+46)))))
    if diz:
        def G(sy):
            t=math.degrees(math.asin((sy-7)/(42+46)));h=(-42+42*math.cos(rad(t)),7+42*math.sin(rad(t)));return dict(hip=h,torso=90-t,leg=(t-90,3,-90-40,3,-40))
    else:G=lambda sy:govde(th(sy),ayak=ay)
    u,v=el_y+40,el_y+90
    for _ in range(24):
        m=(u+v)/2
        if omuz_(G(m))['shL'][1]>el_y+3.3+math.sqrt(50.9**2-(w-18)**2-4):v=m
        else:u=m
    hi,lo=G(m),G(el_y+alt);S=solve(hi);hx=S['shL'][0]+(2 if el!='pike' else 0);ho=(hx+2,el_y+5,w);po={'ac':(-.9,.3,.9),'dar':(-1,.2,.15)}[el]
    A,B=M(hi,hand=ho,elbow=po,duz=1),M(lo,hand=ho,elbow=po,duz=1);P=[floor(-95,75)]
    if yuk:P.insert(0,bigball(-74,yuk-19) if ball_ else box([(-98,yuk-1,16),(-98,yuk-1,-16),(-70,yuk-1,16),(-70,yuk-1,-16),(-98,2,16),(-98,2,-16),(-70,2,16),(-70,2,-16)],r=2,z='arka'))
    if el_y:P.insert(0,box([(hx-14,el_y-3,30),(hx-14,el_y-3,-30),(hx+16,el_y-3,30),(hx+16,el_y-3,-30),(hx-14,2,30),(hx+16,2,30),(hx-14,2,-30),(hx+16,2,-30)],r=2,z='arka') if not ball_ else bigball(hx,el_y-27))
    return Anim([A,B],P,yaw=yaw)
def pike(duvar=False):
    if duvar:return Anim([dict(hip=(-4,99.5),torso=180,head=-14,duz=1,hand=(2,5,24),elbow=(.7,.2,.6),leg=(186,2,186,2,150)),dict(hip=(-6,84),torso=182,head=-24,duz=1,hand=(2,5,24),elbow=(.7,.2,.6),leg=(186,2,186,2,150))],[box([(-19,2,40),(-19,2,-40),(-19,200,40),(-19,200,-40)],r=1.5,z=-1500),floor(-17,60)],yaw=48)
    return Anim([dict(hip=(-2,83),torso=134,duz=1,hand=(50,5,24),elbow=(-.2,.3,1),foot=(-28,10,8),toe=45),dict(hip=(19,63),torso=138,head=-4,duz=1,hand=(50,5,24),elbow=(-.8,.4,.8),foot=(-28,13,8),toe=62)],[floor(-50,85)],yaw=28)
def dips(dik=False,yaw=52):
    t=15 if dik else 30
    return Anim([dict(hip=(0,110),torso=4,hand=(2,96,25),elbow=(-1,0,.2),leg=(0,3,-70,2)),dict(hip=(-3 if dik else -14,78 if dik else 81),torso=t,hand=(2,96,25),elbow=(-1,.2,.2 if dik else .5),leg=(8,3,-70,2))],[lambda J,t:[(-30*s,[(3,[((-34,96,s*25),1.6),((34,96,s*25),1.6)]),(3,[((-30,0,s*25),1.4),((-30,96,s*25),1.4)]),(3,[((30,0,s*25),1.4),((30,96,s*25),1.4)])]) for s in(1,-1)],floor()],yaw=yaw)
def dipsmak():
    k=M(SEAT,hip=(0,51));return Anim([M(k,torso=4,hand=(7,82,23),elbow=(-1,.1,.2)),M(k,torso=6,hand=(7,41,23),elbow=(-1,.1,.2))],[lambda J,t:[((9 if q=='L' else -30),[(3,[(add(J['ha'+q],(-9,0,0)),1.8),(add(J['ha'+q],(10,0,0)),1.8)]),(3,[(add(J['ha'+q],(-9,0,0)),1.4),((-40,66,23 if q=='L' else -23),1.4)])]) for q in 'LR'],bench(-14,20,back=(50,92)),post(-40,68,23),post(-40,68,-23),floor(-55,45)],yaw=46)
def benchdip():return Anim([dict(hip=(16,52),torso=-2,duz=1,hand=(-4,51,20),elbow=(-1,0,.1),foot=(92,AN,8),knee=(0,1,0),toe=-60),dict(hip=(18,28),torso=2,duz=1,hand=(-4,51,20),elbow=(-1,.2,.1),foot=(92,AN,8),knee=(0,1,0),toe=-60)],[box([(-26,43,26),(-26,43,-26),(-2,43,26),(-2,43,-26)]),post(-22,40,20),post(-22,40,-20),floor(-40,105)],yaw=35)
def pullover(duz=False,p='db1'):
    k,P=yatpoz(0);d=0 if duz else 14
    q=[bar(r=12,L=30)] if p=='bar' else [cable((-120,60,0))] if p=='cable' else [dikdb(3,15)]
    return Anim([M(k,arm=(176,0,182+d,-14)),M(k,arm=(262-d,0,268+d,-14))],q+P,yaw=35)
# ---- sırt ----
def tbar(J,t):
    """bir ucu yerde duran bar; plakalar ellerin önünde, V tutamak barın altında"""
    h=mid(J['haL'],J['haR']);h=(h[0],h[1],0);a=(-70,6,0);u=nrm(sub(h,a));return [('arka',[(3,[(a,1.6),(add(h,u,27),1.6)])]),(5,[(4,silindir(add(h,u,20),add(h,u,24),12)[1])])]
def row(p='bar',torso=58,w=20,one=False,yaw=42,yer=False,ters=False):
    k=dict(hip=(-24,80),torso=torso,head=-18,knee=(1,0,.1));S=mid(solve(k)['shL'],solve(k)['shR']);lo=(S[0]+1,S[1]-58,w);up_=(S[0]-22,S[1]-19,w+3);t=rad(torso);ust_=lambda a,b:(S[0]-a*math.sin(t)+b*math.cos(t),S[1]-a*math.cos(t)-b*math.sin(t),w+3)
    if p in('bar','ez','cable','tbar'):up_=ust_(27,15.5 if p!='tbar' else 18)
    if p=='smith':lo=(S[0]-6,S[1]-57,w);up_=(S[0]-6,S[1]-22,w+3)
    if yer:up_=(*ust_(13,16)[:2],w+6)
    el=(-1,.4,.15) if w<24 else (-.6,.6,1)
    if one:
        k=dict(hip=(-34,84),torso=72,head=-14,foot=[(-38,AN,14),(-46.5,51,-8)],toe=[0,170],knee=[(1,0,.1),(1,-.35,.05)]);S=solve(k)['shL'];r=(26,50,-15);A,B=M(k,hand=[(S[0],S[1]-58,19),r],elbow=(-1,.6,.1)),M(k,hand=[(S[0]-28,S[1]-10,20),r],elbow=(-1,.8,.1))
        return Anim([A,B],[db(neu if p!='kb' else None,side='L') if p!='kb' else kb('L'),box([(-72,44,-24),(-72,44,2),(36,44,-24),(36,44,2)]),post(-62,42,-12),post(26,42,-12),floor(-80,55)],yaw=yaw)
    A,B=M(k,hand=lo,elbow=el),M(k,hand=up_,elbow=el)
    q=[bar(r=18),rail(S[0]-6)] if p=='smith' else [tbar] if p=='tbar' else [cable((78,8,0))] if p=='cable' else grip(p) if p!='bar' else [bar(r=18)]
    return Anim([A,B],q+[floor(-60,55)],yaw=yaw)
def sealrow():
    k=dict(hip=(-20,72),torso=88,foot=(-102,71,8),knee=(0,-1,0),toe=80);S=mid(solve(k)['shL'],solve(k)['shR']);return Anim([M(k,hand=(S[0],S[1]-58,24),elbow=(-.6,.6,1)),M(k,hand=(S[0]-14,S[1]-14,30),elbow=(-.6,.6,1))],[bar(r=11),bench(-70,40,62),floor(-95,60)],yaw=35)
def gogusdestek(p='db'):
    def tkol(J,t):
        n=(.69,-.72,0);H=[J['haL'],J['haR']];A=[add(h,n,23) for h in H];c=mid(*A);P=(-78,8,0);u=nrm(sub(c,P));g=nrm(cross(n,(0,0,1)));e=add(c,u,16)
        return [(8,[(3,[(add(h,g,-6),1.5),(add(h,g,6),1.5)]) for h in H]+[(3,[(h,1.4),(a,1.4)]) for h,a in zip(H,A)]+[(3,[(A[0],1.6),(A[1],1.6)]),(3,[(P,2),(e,2)])]),(-8,[(4,ring(add(c,u,11),14,u))])]
    k=dict(hip=(-34,72),torso=48,foot=(-60,AN,14),knee=(1,-.1,.1));S=mid(solve(k)['shL'],solve(k)['shR']);return Anim([M(k,hand=(S[0]+2,S[1]-58,18 if p=='db' else 24),elbow=(-1,.3,.3 if p=='db' else .9)),M(k,hand=(S[0]-22,S[1]-24,24 if p=='db' else 28),elbow=(-1,.3,.3 if p=='db' else .9))],[db(neu) if p=='db' else tkol,box([(-22,68,13),(-22,68,-13),(14,101,13),(14,101,-13)]),*([post(0,84)] if p=='db' else [post(0,84,10),post(0,84,-10)]),floor(-75,45)],yaw=40)
def tekcablerow():
    k=dict(hip=(-12,24),foot=(62,22,10),knee=(.2,1,.1),toe=-50);r=(30,42,-15)
    return Anim([M(k,torso=6,hand=[(50,60,12),r],elbow=[(-1,-.3,.1),(-.3,-1,.2)]),M(k,torso=-4,hand=[(0,48,21),r],elbow=[(-1,-.1,.1),(-.3,-1,.2)])],[cable((130,50,8),to='L'),box([(-30,13,15),(-30,13,-15),(6,13,15),(6,13,-15)]),box([(72,6,18),(72,6,-18),(80,34,18),(80,34,-18)],r=2),floor(-35,90)],yaw=36)
def cablerow(w=8,yaw=36,makine=False):
    k=dict(hip=(-12,24),foot=(62,22,10),knee=(.2,1,.1),toe=-50);q=[cable((130,50,0))] if not makine else [lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-7,0)),1.8),(add(J['ha'+q],(0,7,0)),1.8)])]) for q in 'LR'],box([(15,46,15),(15,46,-15),(15,76,15),(15,76,-15)],z=-60),lambda J,t:[('arka',[(3,[((17,60,0),2),((40,8,0),2)])])]]
    el=(-1,-.3,.1) if w<18 else (-.8,.2,1)
    return Anim([M(k,torso=8 if not makine else 0,hand=(50 if not makine else 54,60 if not makine else 56,w),elbow=el),M(k,torso=-6 if not makine else 0,hand=((5,47,w+3) if w<18 else (6,58,w+2)),elbow=el)],q+[box([(-30,13,15),(-30,13,-15),(6,13,15),(6,13,-15)]),box([(72,6,18),(72,6,-18),(80,34,18),(80,34,-18)],r=2),floor(-35,90)],yaw=yaw)
def lastikrow():
    k=dict(hip=(-12,10),foot=(66,12,10),knee=(.2,1,.1),toe=8)
    def bant(J,t):
        o=[]
        for q,s in(('L',1),('R',-1)):f=add(J['an'+q],(9,-1,0));o.append((3,[(J['ha'+q],.7),(f,.7)]))
        o.append((3,[(add(J['anL'],(9,-1,0)),.7),(add(J['anR'],(9,-1,0)),.7)]));return [(2,o)]
    return Anim([M(k,torso=8,hand=(46,42,11),elbow=(-1,-.3,.2)),M(k,torso=-5,hand=(6,36,17),elbow=(-1,-.1,.3))],[bant,floor(-45,95)],yaw=40)
def makinerow():
    k=M(SEAT,hip=(-4,51),torso=2)
    return Anim([M(k,hand=(56,97,18),elbow=(-.4,-1,.4)),M(k,torso=0,hand=(20,86,24),elbow=(-1,-.4,.6))],[lambda J,t:[(3,[(3,[(add(J['ha'+q],(0,-8,0)),1.8),(add(J['ha'+q],(0,8,0)),1.8)]),(3,[(add(J['ha'+q],(0,-8,0)),1.4),((66,58,14 if q=='L' else -14),1.4)])]) for q in 'LR'],box([(13,72,12),(13,72,-12),(13,98,12),(13,98,-12)],z=-60),lambda J,t:[('arka',[(3,[((15,84,0),2),((60,70,0),2)]),(3,[((66,58,-14),2),((66,58,14),2)]),(3,[((66,58,0),2.4),((66,2,0),2.4)])])],bench(-20,14),floor(-40,80)],yaw=36)
def pulldown(w=34,p='bar',tek=False,yaw=142,arka=False,notr=False):
    k=M(SEAT,hip=(0,50),foot=(36,AN,12));y=101
    top=(14,152,w);bot=(16,92,w-1) if not arka else (-8,104,w)
    A,B=M(k,torso=-2,hand=top,elbow=(-.1,-1,.7)),M(k,torso=-12 if not arka else 8,hand=bot,elbow=(-.3,-1,.6))
    if tek:yaw=48;r=(30,62,-14);A,B=M(k,torso=-2,hand=[(14,152,12),r],elbow=(-.1,-1,.3)),M(k,torso=-6,hand=[(10,94,18),r],elbow=(-.4,-1,.2))
    q=[lambda J,t:[('arka',[(3,[((14,205,0),.5),(mid(J['haL'],J['haR']),.5)])]),(4,[(3,[(add(mid(J['haL'],J['haR']),(0,0,1),-w-9),1.4),(add(mid(J['haL'],J['haR']),(0,0,1),w+9),1.4)])])]] if not tek else [cable((14,205,14),to='L')]
    if notr:q=[lambda J,t:(lambda c:[('arka',[(3,[((14,205,0),.5),(add(c,(0,12,0)),.5)])]),(4,[(3,[(add(c,(0,12,0)),1.3),(add(c,(0,0,s*w)),1.3)]) for s in(1,-1)]+[(3,[(add(c,(-7,0,s*w)),1.7),(add(c,(7,0,s*w)),1.7)]) for s in(1,-1)])])(mid(J['haL'],J['haR']))]
    return Anim([A,B],q+[bench(-16,18,41),box([(24,62,15),(24,62,-15)],r=5),floor()],yaw=yaw)
def duzkol(p='cable'):return Anim([dict(hip=(-6,87),torso=20,arm=(128,4,132,2)),dict(hip=(-4,88),torso=14,arm=(16,4,22,2))],[cable((74,190,0)),floor()],yaw=42)
def pullup(w=26,yaw=140,notr=False,one=False,hedef=None,p=[],arka=0):
    y=205;k=dict(leg=(10,3,-62,2));top=(0,y,w);el=(.25,-1,.5) if w<20 else (-.05,-1,.7)
    A,B=M(k,hip=(-2,y-106),hand=top,elbow=el),M(k,hip=(-11,y-55),torso=-10,hand=top,elbow=el)
    bars=[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])])]] if not notr else [lambda J,t:[(-8*s,[(3,[((-14,y,s*w),1.7),((22,y,s*w),1.7)])]) for s in(1,-1)]+[('arka',[(3,[((22,y,-52),1.7),((22,y,52),1.7)])])]]
    return Anim([A,B],bars+list(p),yaw=yaw)
def aski(kind='diz',yaw=35):
    y=205;k=dict(hip=(0,y-107),hand=(0,y,24),elbow=(0,-1,.4),**(dict(bilekac=50) if kind=='bar' else {}));B={'diz':dict(leg=(122,4,18,3),torso=-14,curl=20,hip=(-8,y-104)),'bacak':dict(leg=(92,3,92,2,170),curl=10),'bar':dict(foot=(3,y-13,8),toe=-122,knee=(1,-.3,.1),torso=-46,curl=16,hip=(-4,y-88)),'dur':None}[kind]
    P=[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])])]];A=M(k,leg=(2,3,0,2,60)) if kind!='bar' else M(k,foot=(1,y-189,10),toe=40,knee=(1,-.3,.1))
    if kind!='bar':return Anim([A] if B is None else [A,M(k,B)],P,yaw=yaw)
    o=Anim([A,M(k,hip=(-6,y-101),torso=-22,curl=10,foot=(74,y-80,9),toe=-62,knee=(1,.2,.1)),M(k,B)],P,yaw=yaw)
    def uzun(q,t):  # bacak yol boyunca neredeyse düz
        h=(*q['hip'][:2],9);d=sub(q['foot'],h);L=math.dist(q['foot'],h);return M(q,foot=add(h,d,max(L,82-7*max(0,t*2-1))/L))
    o.bag=uzun;return o
def muscleup():
    y=205;return Anim([dict(hip=(0,y-107),hand=(0,y,24),elbow=(0,-1,.5),leg=(8,3,-20,2)),dict(hip=(-22,y-62),torso=-10,hand=(0,y,24),elbow=(-.6,-1,.4),leg=(18,3,-10,2)),dict(hip=(-35,y-24),torso=34,hand=(0,y,24),elbow=(-1,.4,.3),leg=(30,3,4,2)),dict(hip=(-13.5,y+8),torso=8,hand=(0,y,24),elbow=(-1,0,.2),leg=(4,3,0,2))],[lambda J,t:[('arka',[(3,[((0,y,-60),1.7),((0,y,60),1.7)])])]],yaw=38)
def tersrow():
    y=88;return Anim([dict(hip=(-28+10,24),torso=-72,hand=(-62,y,28),elbow=(.3,-1,.8),foot=(62,8,8),knee=(0,1,0),toe=-60),dict(hip=(-20,50),torso=-60,hand=(-62,y,28),elbow=(.4,-1,.9),foot=(62,8,8),knee=(0,1,0),toe=-60)],[lambda J,t:[('arka',[(3,[((-62,y,-60),1.7),((-62,y,60),1.7)])])],rail(-62,58,y+20),floor(-85,80)],yaw=40)
# ---- triceps ----
def halatuc(F,L=26):
    """iki uçlu halat: uçlar ellerde, makaraya giden kablo ortada"""
    def f(J,t):
        c=mid(J['haL'],J['haR']);w=math.dist(J['haL'],J['haR'])/2;u=nrm(sub(F,c));d=add(c,u,math.sqrt(max(16,L*L-w*w)));return [('arka',[(3,[(F,.5),(d,.5)])]),(4,[(6,[(d,1.3),(add(J['ha'+q],nrm(sub(J['ha'+q],d)),6),1.3)]) for q in 'LR'])]
    return f
def vkulp(F):
    """kısa V bar: iki kol ortadaki halkadan aşağı ve dışa iner"""
    def f(J,t):
        c=mid(J['haL'],J['haR']);u=nrm(sub(F,c));d=add(c,u,4.5);return [('arka',[(3,[(F,.5),(d,.5)])]),(6,[(6,[(d,1.4),(add(J['ha'+q],nrm(sub(J['ha'+q],d)),5),1.4)]) for q in 'LR'])]
    return f
def pushdown(p='bar',one=False,yaw=48,diz=False):
    if p=='rope':yaw=-50
    k=dict(hip=(0,88),torso=8);a,b=((6,4,118,-18),(2,5,8,3)) if p=='rope' else ((6,3,118,-12),(8,3,16,-7)) if p=='v' else ((6,4,118,2),(2,4,8,3))
    if diz:k=dict(hip=(0,50),torso=10,foot=[(28,AN,11),(-34,8,-11)],knee=(1,-.2,.1));
    A,B=M(k,arm=a),M(k,arm=b)
    if one:A,B=M(k,arm=[a,(4,8,30,-10)]),M(k,arm=[b,(4,8,30,-10)])
    y=195 if not diz else 165
    q=[cable((34,y,17),to='L')] if one else [halatuc((34,y,0))] if p=='rope' else [vkulp((34,y,0))] if p=='v' else [cable((34,y,0),grip=10)]
    return Anim([A,B],q+[floor()],yaw=yaw)
def ustext(p='db1',pos='ayak',one=False,yaw=42):
    k=dict(hip=(0,89));P=[floor()]
    if pos=='otur':k=M(SEAT,hip=(0,51));P=[bench(-14,20),floor()]
    if pos=='egik':k=M(SEAT,hip=(0,51),torso=-42);P=[bench(-12,20,back=(62,48)),floor()]
    a,b=(168,8,306,-10),(174,6,182,-8)
    if p=='band':k=dict(hip=(-9,86),foot=[(12,AN,10),(-34,AN+4,-9)],toe=[0,30])
    if pos=='egik':a,b=(186,6,292,-4),(186,6,184,-4)
    A,B=M(k,arm=a),M(k,arm=b)
    if one:r=(4,8,8,6);A,B=M(k,arm=[(168,6,306,-6),r]),M(k,arm=[(174,4,182,0),r])
    H=lambda J:mid(J['haL'],J['haR'])
    q=[db(side='L')] if one and p!='cable' else [cable((-40,4,16),to='L')] if one else [cable((-46,5,0),grip=3)] if p=='cable' else [bar(r=12,L=32,ez=-1 if p=='ez' else 0)] if p in('bar','ez') else [db()] if p=='db' else [cable((-31,2,-9),grip=3)] if p=='band' else [dikdb(0,15)]
    return Anim([A,B],q+P,yaw=yaw)
def skull(p='ez',ac=0,one=False,alin=True,yaw=38):
    k,P=yatpoz(ac);a,b=(186 if alin else 200,5,292,2),(186 if alin else 196,5,184,2)
    A,B=M(k,arm=a),M(k,arm=b)
    if one:
        J=solve(A);d=lerp(J['shL'],J['elL'],.72);d=(d[0]+4,d[1],d[2]-9)
        def G(_,t):
            j=solve(M(k,arm=lerp(a,b,t)));return M(k,hand=[j['haL'],d],elbow=[nrm(sub(j['elL'],j['shL'])),(.6,.4,1)])
    q=[cable((-130,30,0))] if p=='cable' else [db(neu,side='L' if one else 'LR')] if p=='db' else [bar(r=12,L=34,ez=-1)]
    o=Anim([A,B],q+P,yaw=yaw)
    if one:o.bag=G
    return o
def jm():
    a=bench_('bar',0,w=17);k,_=yatpoz(0);J=solve(k);S=mid(J['shL'],J['shR']);B=dict(a.keys[1]);A=M(k,hand=(S[0]-11,S[1]+22,17),elbow=(1,.5,.12));a.keys=[A,B];return a
def tate():
    k,P=yatpoz(0);return Anim([M(k,arm=(178,58,176,-70)),M(k,arm=(180,12,180,4))],[db(),]+P,yaw=62)
def kick(iki=False,yaw=38):
    k=dict(hip=(-22,80),torso=66,head=-14,knee=(1,0,.1));a,b=(-62,4,6,3),(-68,4,-68,3)
    if iki:return Anim([M(k,arm=a),M(k,arm=b)],[db(neu),floor(-60,50)],yaw=yaw)
    k=dict(hip=(-34,84),torso=70,head=-14,foot=[(-38,AN,14),(-46.5,51,-8)],toe=[0,170],knee=[(1,0,.1),(1,-.35,.05)]);r=(26,50,-15)
    A=solve(M(k,arm=a));B=solve(M(k,arm=b));return Anim([M(k,hand=[A['haL'],r],elbow=(-1,.5,0)),M(k,hand=[mid(A['haL'],B['haL']),r],elbow=(-1,.6,0)),M(k,hand=[B['haL'],r],elbow=(-1,.7,0))],[db(neu,side='L'),box([(-72,44,-24),(-72,44,2),(36,44,-24),(36,44,2)]),post(-62,42,-12),post(26,42,-12),floor(-85,50)],yaw=yaw)
# ---- bacak ----
def BACK(J):
    """barın sırttaki yeri: trapezin üstü, gövdeyle birlikte eğilir"""
    u=nrm(sub(J['nek'],J['wai']));return add(add(mid(J['shL'],J['shR']),u,3.4),cross(u,(0,0,1)),-9.4)
def sirtel(k,z=30):
    """eller sırttaki barı tutar"""
    b=BACK(omuz_(k));return M(k,hand=[(b[0],b[1],b[2]+z),(b[0],b[1],b[2]-z)],elbow=(-.6,-1,.25))
def sirtbar(o):o.bag=lambda k,t:sirtel(k);return o
def squat(p='bar',w=12,d=50,kutu=False,torso=None,yaw=42,tout=14,zipla=False,topuk=0):
    dw=(-27,d);t=36 if torso is None else torso
    if p=='onbar':t=20 if torso is None else torso;dw=(-20,d)
    if p in('goblet','top','zer','kbg'):t=22 if torso is None else torso;dw=(-22,d)
    if p=='ust':t=24;dw=(-22,d)
    if p=='none':t=38
    A=dict(hip=(0,88),torso=3,foot=(0,AN,w),tout=tout,knee=(1,0,.25 if w<20 else .7));B=dict(hip=dw,torso=t,foot=(0,AN,w),tout=tout,knee=(1,0,.4 if w<20 else 1.1),head=-t*.35)
    if zipla:C=dict(hip=(0,112),torso=0,foot=(0,30,w),toe=55,knee=(1,0,.2),arm=(-20,8,-10,6));
    P=[floor()];hb=None
    def arms(k):
        J=solve(k);S=mid(J['shL'],J['shR'])
        if p in('bar','smith','band'):k.update(sirtel(k))
        elif p=='onbar':k.update(onraf(k))
        elif p in('goblet','top','kbg'):k.update(hand=(S[0]+17,S[1]-14,5),elbow=(.2,-1,.35))
        elif p=='zer':k.update(arm=(42,2,112,-22))
        elif p=='ust':k.update(hand=(S[0]-1,S[1]+54,38),elbow=(0,.2,1))
        elif p=='none':k.update(arm=(86 if k is not A or zipla else 8,16 if w>30 and k is A else 4,88 if k is not A or zipla else 10,14 if w>30 and k is A else 2))
        elif p in('db','notr'):k.update(arm=(2,8,2,6) if k is A else (4,20,2,14))
        elif p=='sumo':x=S[0]+(12 if k is A else 11);k.update(hand=(x,kolboyu(k,x,5.5)+1.5,5.5),elbow=(-.4,0,1))
    if p=='smith':
        sx=lambda k:BACK(solve(M(k,arm=(0,5,4,4))))[0]
        A['hip']=(-6-sx(M(A,hip=(0,88))),88);B['hip']=(-6-sx(M(B,hip=(0,d))),d)
    arms(A);arms(B)
    q={'bar':lambda:[bar(r=18,at=BACK)],'smith':lambda:[bar(r=18,at=lambda J:(-6,BACK(J)[1],0)),rail(-6)],'onbar':lambda:[bar(r=18,at=lambda J:add(mid(J['shL'],J['shR']),(8.5,5.5,0)))],'zer':lambda:[bar(r=18,at=lambda J:add(mid(J['elL'],J['elR']),(.5,6.4,0)))],'goblet':lambda:[dikdb(4)],'kbg':lambda:[kb()],'top':lambda:[ball(r=12)],'ust':lambda:[bar(r=14)],'none':lambda:[],'db':lambda:[db((1,0,0))],'notr':lambda:[db((1,0,0))],'sumo':lambda:[dikdb(3.4,17)],'band':lambda:[cable([(0,2,12),(0,2,-12)],to='LR')]}[p]()
    if kutu:P=[box([(-48,40,16),(-48,40,-16),(-20,40,16),(-20,40,-16),(-48,2,16),(-20,2,16),(-48,2,-16),(-20,2,-16)],r=2,z='arka')]+P
    if zipla:
        E=dict(hip=(0,97),torso=4,foot=(0,16,w),toe=46,knee=(1,0,.2),arm=(-14,8,-6,6));F_=dict(hip=(-3,88),torso=6,foot=(0,12,w),toe=26,knee=(1,0,.3),arm=(4,8,10,4));G=dict(hip=(-17,68),torso=26,head=-8,foot=(0,AN,w),toe=0,knee=(1,0,.4),arm=(50,6,60,2));return don_(Anim([A,B,E,C,F_,G,A],q+P,yaw=yaw,n=24),3300)
    o=Anim([A,B],q+P,yaw=yaw)
    if p in('bar','smith'):sirtbar(o)
    if p=='ust':
        def dik(k,t):
            S=omuz_(k)['shL'];return M(k,hand=(S[0]-1,kolboyu(k,S[0]-1,38,1),38),elbow=(0,.2,1))
        o.bag=dik
    return o
def duvarotur():return Anim([dict(hip=(0,48),foot=(40,AN,11),arm=(4,16,6,10))],[box([(-13,2,34),(-13,2,-34),(-13,150,34),(-13,150,-34)],r=1.5,z=-1500),floor(-12,65)],yaw=42)
def pistol():return Anim([dict(hip=(0,88),leg=None,foot=[(0,AN,6),(34,16,-9)],arm=(80,4,84,2)),dict(hip=(-20,34),torso=44,foot=[(0,AN,6),(58,28,-9)],toe=[0,-40],arm=(88,4,90,2),head=-14)],[floor(-45,70)],yaw=38)
def sissy():return Anim([dict(hip=(0,88),torso=0,hand=(33,106,3),elbow=(0,-1,.5),foot=(0,AN,9)),dict(hip=(12,62),torso=-28,foot=(-7,13,9),toe=48,hand=(33,106,3),elbow=(0,-1,.4),knee=(1,0,.1))],[post(36,150),floor(-45,60)],yaw=35)
def hack(dar=11):
    a=rad(52);u=(-math.cos(a),math.sin(a));f0=(62,14)
    def K(L):h=(f0[0]+u[0]*L-4,f0[1]+u[1]*L);return dict(hip=h,torso=-38,foot=(f0[0],f0[1],dar),toe=-30,knee=(1,.4,.25))
    A,B=K(82),K(46)
    for k in(A,B):
        J=solve(k);S=mid(J['shL'],J['shR']);k.update(hand=(S[0]+14,S[1]+6,17),elbow=(.4,-1,.3))
    pad=lambda J,t:[(-15,[(4,[(add(J['hiL'],(-10,-8,4)),3),(add(J['hiR'],(-10,-8,-4)),3),(add(J['shL'],(-9,-3,0)),3),(add(J['shR'],(-9,-3,0)),3)])])]
    return Anim([A,B],[pad,box([(56,4,34),(56,4,-34),(80,22,34),(80,22,-34)],r=2),lambda J,t:[('arka',[(3,[((66,2,s*32),1.5),((-50,150,s*32),1.5)])]) for s in(1,-1)]+[(6,[(3,[(add(J['ha'+q],(0,0,-6)),1.5),(add(J['ha'+q],(0,0,6)),1.5)]),(3,[(add(J['ha'+q],(0,0,6 if q=='L' else -6)),1.5),(add(J['sh'+q],(-9,-3,8 if q=='L' else -8)),1.5)])]) for q in 'LR'],floor(-60,80)],yaw=38)
def legpress(dar=12,baldir=False,yaw=35,tek=False):
    k=dict(hip=(0,26),torso=-48,arm=(30,10,50,4));u=(math.cos(rad(45)),math.sin(rad(45)))
    def F(L,toe):return dict(foot=(u[0]*L,26+u[1]*L,dar),toe=toe,knee=(-.6,1,.25))
    A,B=M(k,F(80,-135)),M(k,F(58,-135))
    if tek:
        for q in(A,B):f=q['foot'];q['foot']=[(f[0],f[1],9),(44,AN,-20)];q['toe']=[-135,0];q['knee']=[(-.6,1,.2),(.2,1,.1)]
    if baldir:A,B=M(k,F(81,-160)),M(k,F(81,-98))
    pl=lambda J,t:[(-10,[(4,[(add(p,(u[0]*4-u[1]*e,u[1]*4+u[0]*e,o)),2) for q in('LR' if not tek else 'L') for p,e in((J['to'+q],8),(J['hl'+q],-6)) for o in((8 if q=='L' else -8,) if not tek else (8,-26))])])]
    if baldir:pl=lambda J,t:[(-10,[(4,[(add(J['to'+q],(u[0]*4+d*-u[1],u[1]*4+d*u[0],6 if q=='L' else -6)),2) for q in 'LR' for d in(-5,26)])])]
    return Anim([A,B],[pl,box([(-10,14,15),(-10,14,-15),(12,12,15),(12,12,-15)]),box([(-14,16,15),(-14,16,-15),(-56,62,15),(-56,62,-15)]),lambda J,t:[('arka',[(3,[((20,8,s*24),1.5),((100,96,s*24),1.5)])]) for s in(1,-1)],floor(-60,85)],yaw=yaw)
def lunge(p='none',yon='on',yaw=38):
    ft=[(34,AN,8),(-42,14,-8)];A=dict(hip=(0,88),foot=[(0,AN,9),(0,AN,-9)],toe=[0,0]);B=dict(hip=(-8,50),torso=6,foot=ft,toe=[0,58],knee=(1,-.25,.05))
    if yon=='sabit':A=dict(hip=(-6,78),torso=4,foot=ft,toe=[0,50],knee=(1,-.1,.05))
    if yon=='arka':ft=[(0,AN,8),(-76,14,-8)];A=dict(hip=(0,88),foot=[(0,AN,9),(0,AN,-9)],toe=[0,0]);B=dict(hip=(-42,50),torso=8,foot=ft,toe=[0,58],knee=(1,-.25,.05))
    P=[floor(-80 if yon=='arka' else -60,55)];ara=[]
    if yon=='on':
        A=dict(hip=(0,88),foot=[(0,AN,9),(0,AN,-9)],toe=[0,0]);B=dict(hip=(34,50),torso=6,foot=[(75,AN,8),(0,14,-8)],toe=[0,58],knee=(1,-.25,.05));P=[floor(-35,100)]
        ara=[M(A,hip=(12,86),foot=[(38,20,9),(0,8,-9)],toe=[-6,12]),M(B,hip=(31,74),torso=5,foot=[(75,AN,8),(0,13,-8)],toe=[0,48],knee=(1,-.1,.05))]
    if yon=='arka':ara=[M(A,hip=(-10,86),foot=[(0,AN,9),(-38,20,-9)],toe=[0,40]),M(B,hip=(-44,74),torso=6,toe=[0,50],knee=(1,-.1,.05))]
    if yon=='yuru':
        tr=lambda k:M(k,foot=[(q[0],q[1],-q[2]) for q in k['foot'][::-1]],toe=k['toe'][::-1]);kn=dict(knee=(1,-.25,.05));I=M(kn,hip=(0,50),torso=6,foot=[(40,AN,8),(-36,14,-8)],toe=[0,58]);U_=dict(hip=(0,88),torso=4,foot=[(2,AN,8),(14,32,-8)],toe=[0,14],knee=(1,-.1,.05));Y=tr(M(kn,hip=(0,74),torso=5,foot=[(44,AN,8),(-32,14,-8)],toe=[0,48]))
        A,ara,B=I,[U_,Y,tr(I),tr(U_),tr(Y)],I;P=[floor(-60,60)]
    if yon=='bulgar':
        ft=[(32,AN,8),(-56,52,-8)];A=dict(hip=(4,82),torso=8,foot=ft,toe=[0,110],knee=(1,-.3,.05));B=dict(hip=(-4,50),torso=16,foot=ft,toe=[0,110],knee=(1,-.5,.05));P=[box([(-74,40,22),(-74,40,-22),(-48,40,22),(-48,40,-22)]),post(-61,38),floor(-80,55)]
    KK=[A,*ara,B]
    for k in KK:
        if p=='bar':S=mid(*[solve(k)[q] for q in('shL','shR')]);k.update(sirtel(k))
        elif p=='db':k.update(arm=(2,8,2,6))
        else:k.update(arm=(30,14,120,-20))
    q=[bar(r=16,at=BACK)] if p=='bar' else [db((1,0,0))] if p=='db' else [];o=Anim(KK,q+P,yaw=yaw,n=24 if yon=='yuru' else 12 if ara else 8);o=sirtbar(o) if p=='bar' else o;return don_(o,4200) if yon=='yuru' else o
def yanlunge(p='none',yaw=72):
    A=dict(hip=(0,88,0),foot=[(0,AN,10),(0,AN,-10)]);A=dict(hip=(0,76,0),foot=[(0,AN,40),(0,AN,-40)],tout=16);B=dict(hip=(-22,52,26),torso=36,head=-14,foot=[(0,AN,40),(0,AN,-40)],tout=16,knee=(1,0,.4))
    for k in(A,B):
        if p=='bar':S=mid(*[solve(k)[q] for q in('shL','shR')]);k.update(sirtel(k))
        elif p=='db':k.update(arm=(2,8,2,6)) if k is A else k.update(hand=[(12,38,58),(12,38,14)],elbow=(-1,0,.1))
        else:k.update(arm=(60,8,110,-20))
    ara=[M(A,hip=(-11,65,13),torso=18,head=-7,arm=None,hand=[(20,54,52),(22,54,-12)],elbow=(-1,0,.1))] if p=='db' else []   # dambıllar uyluğun önünden geçer
    o=Anim([A,*ara,B],([bar(r=16,at=BACK)] if p=='bar' else [db((1,0,0))] if p=='db' else [])+[floor(-35,35,62)],yaw=yaw);return sirtbar(o) if p=='bar' else o
def stepup(p='none',yaw=35):
    h=36;A=dict(hip=(-8,86),torso=6,foot=[(26,h+AN,8),(-14,AN,-8)],toe=[0,0]);B=dict(hip=(22,h+88),foot=[(26,h+AN,8),(20,h+AN,-8)],toe=[0,0]);C=dict(hip=(10,h+70),torso=10,foot=[(26,h+AN,8),(-13,h-4,-8)],toe=[0,42]);D_=dict(hip=(19,h+84),torso=5,foot=[(26,h+AN,8),(-1,h+AN+9,-8)],toe=[0,22])
    for k in(A,C,D_,B):
        if p=='bar':S=mid(*[solve(k)[q] for q in('shL','shR')]);k.update(sirtel(k))
        else:k.update(arm=(2,8,2 if p=='db' else 10,6))
    o=Anim([A,C,D_,B],([bar(r=16,at=BACK)] if p=='bar' else [db((1,0,0))] if p=='db' else [])+[box([(8,h-3,22),(8,h-3,-22),(52,h-3,22),(52,h-3,-22),(8,2,22),(8,2,-22),(52,2,22),(52,2,-22)],r=2,z='arka'),floor(-45,65)],yaw=yaw,n=12);return sirtbar(o) if p=='bar' else o
def deadlift(p='bar',w=11,sumo=False,rack=False,yaw=42,trap=False):
    y=23 if p in('bar','smith') else 26;g=22.5
    if sumo:A=dict(hip=(-22,51),torso=47,hand=(4,y,14),foot=(0,AN,32),tout=35,knee=(1,0,1.1))
    elif trap:A=dict(hip=(-26,53),torso=48,hand=(0,28,25),foot=(0,AN,10))
    elif rack:A=dict(hip=(-25,76),torso=44,hand=(8,50,19),foot=(0,AN,11))
    else:A=dict(hip=(-34,58),torso=58,hand=(6 if p!='db' else 2,y,g),foot=(0,AN,w),knee=(1,0,.2))
    B=dict(hip=(0,88),torso=0,hand=((9,77,14 if sumo else g) if not trap else (0,76,25)),foot=A['foot'],tout=A.get('tout',8),knee=A.get('knee',(1,0,.2)))
    for k in(A,B):k.update(elbow=(-1,0,.1));A['head']=-18
    X=0 if trap else 15 if p=='smith' else None;C=M(A,hip=(-27,75) if not sumo else (-19,69),torso=52 if not sumo else 40,head=-14)
    if p=='kb':
        for k in(A,B,C):k.update(foot=(0,AN,17),knee=(1,0,.4),tout=16,hand=(6,30,4.5));k['tout']=22;k['foot']=(0,AN,20)
    if p=='smith':A['hip']=(-36,60);C['hip']=(-32,75);B['hip']=(2,88)
    KK=[A,B] if rack else [A,C,B];Xt=(lambda t:6+14.5*max(0,t*1.3-.3)) if p=='kb' else (lambda t:X);KK=[sarkan(k,Xt(i/(len(KK)-1))) for i,k in enumerate(KK)]
    q=[bar(r=22),rail(X)] if p=='smith' else [db()] if p=='db' else [kb()] if p=='kb' else [bar(r=22)] if not trap else [lambda J,t:[(-30*s,[(4,ring((J['haL'][0],J['haL'][1],s*48),20))]) for s in(1,-1)]+[(-s*4,[(3,[((J['haL'][0]+a,J['haL'][1]-2,b),1.4),((J['haL'][0]+c,J['haL'][1]-2,e),1.4)]) for a,b,c,e in((38,s*13,0,s*34),(0,s*34,-38,s*13),(0,s*34,0,s*58),(12,s*25,-12,s*25),(38,13,38,-13) if s>0 else (-38,13,-38,-13))]) for s in(1,-1)]]
    if rack:q=q+[lambda J,t:[('arka',[(3,[((-14,0,s*33),1.8),((-14,130,s*33),1.8)]),(3,[((-14,46,s*33),1.6),((26,46,s*33),1.6)])]) for s in(1,-1)]]
    o=Anim(KK,q+[floor(-50,50)],yaw=yaw,n=8 if rack else 12);o.bag=lambda k,t:sarkan(k,Xt(t));return o
def rdl(p='bar',yaw=38,duz=False,torso=70):
    if duz:torso=84
    A=dict(hip=(0,88),torso=0,hand=(9,77,19),elbow=(-1,0,.1));B=dict(hip=(-24,83 if not duz else 84.4),torso=torso,head=-20,hand=(6,44 if not duz else 34,19),elbow=(-1,0,.1),knee=(1,0,.1))
    X=12 if p=='smith' else None;A,B=sarkan(A,X),sarkan(B,X)
    q=[bar(r=18),rail(12)] if p=='smith' else [db()] if p=='db' else [bar(r=18)]
    o=Anim([A,B],q+[floor(-50,50)],yaw=yaw);o.bag=lambda k,t:sarkan(k,X);return o
def capraz(p='none'):
    A=dict(hip=(0,88,0),foot=[(0,AN,9),(0,AN,-9)],toe=[0,0]);B=dict(hip=(-16,52,2),torso=20,head=-8,foot=[(0,AN,9),(-50,14,30)],toe=[0,58],knee=[(1,0,.1),(1,-.6,-.3)])
    C=dict(hip=(-6,84,1),torso=8,foot=[(0,AN,9),(-26,22,6)],toe=[0,34],knee=[(1,0,.1),(1,-.4,-.1)])
    for k in(A,B,C):k.update(arm=(30,14,120,-20) if p=='none' else (2,8,2,6))
    return Anim([A,C,B],([db((1,0,0))] if p=='db' else [])+[floor(-65,45,42)],yaw=-55)
def tekrdl(p='db',yaw=35):
    r=(4,8,6,6);A=dict(hip=(0,88),foot=None,leg=[(0,3,0,2),(-6,3,-24,2)],arm=[(4,6,6,4),(4,6,6,4)]);B=dict(hip=(-6,87),torso=78,head=-20,leg=[(14,2,-6,2,90),(-82,3,-86,2,-10)],arm=[(4,4,6,2),(4,4,6,2)])
    A['leg'][0]=(1,2,-3,2,90);A['leg'][1]=(-2,3,-52,2,10);A['hip']=(0,89.6);return Anim([A,B],[db()]+[floor(-45,45)] if p=='db' else [floor(-45,45)],yaw=yaw)
def goodm(p='bar',yaw=40):
    A=dict(hip=(0,88),torso=2);B=dict(hip=(-26,83) if p!='smith' else (-43,75),torso=72,head=-16,knee=(1,0,.1))
    def el(k):
        u=cross(nrm(sub((J:=omuz_(k))['nek'],J['wai'])),(0,0,1));v=nrm(sub(J['nek'],J['wai']));return M(sirtel(k),elbow=(-.6*u[0]-v[0],-.6*u[1]-v[1],.25))
    at=BACK
    rx=at(solve(A))[0];a2=at if p!='smith' else lambda J:(rx,at(J)[1],0);o=Anim([A,B],[bar(r=17,at=a2)]+([rail(rx)] if p=='smith' else [])+[floor(-50,55)],yaw=yaw);o.bag=lambda k,t:el(k);return o
def swing(yaw=38):return Anim([dict(hip=(-28,72),torso=62,head=-24,arm=(-40,-20,-44,-10),knee=(1,0,.9),foot=(0,AN,25),tout=26),dict(hip=(0,87),torso=-2,arm=(86,0,88,-12),knee=(1,0,.9),foot=(0,AN,25),tout=26)],[kb(),floor(-55,65)],yaw=yaw)
def yuk(a,p='LR'):
    """bele asılı ağırlık"""
    a.props=list(a.props)+[lambda J,t:[(20,[(3,[(add(J['pel'],(6,-2,0)),.7),(add(J['pel'],(9,-26,0)),.7)]),(4,ring(add(J['pel'],(9,-33,0)),12,(1,0,.2)))])]];return a
def destek(a):
    """dizin altında yükselen destek platformu"""
    a.props=list(a.props)+[lambda J,t:[(-30,[(4,[(add(J[k],(x,-8,z)),2.5) for k,z in(('knL',6),('knR',-6)) for x in(-14,10)])]),('arka',[(3,[(add(mid(J['knL'],J['knR']),(0,-9,0)),2),((0,4,0),2)])])],floor()];return a
def yanyuru():
    k=lambda z,a,b,c=0,d=0:dict(hip=(-12,74,z),torso=26,head=-8,foot=[(0,AN+c,a),(0,AN+d,b)],tout=4,knee=(1,0,.3),hand=[(26,104,z+6),(26,104,z-6)],elbow=(0,-1,.7))
    return Anim([k(-14,0,-28),k(-4,16,-28,5),k(8,30,-28),k(14,30,-14,0,5),k(16,30,2)],[cable([(0,14,0)],to='L',grip=0) if 0 else (lambda J,t:[(1,[(3,[(add(J['anL'],(0,6,0)),.72),(add(J['anR'],(0,6,0)),.72)])])]),floor(-35,35,60)],yaw=-78,n=16)
def kablokick():
    k=dict(hip=(-22,80),torso=62,head=-14,knee=(1,0,.1));a,b=(-60,4,10,3),(-64,4,-64,3);r=(26,6,60,-30);return Anim([M(k,arm=[a,r]),M(k,arm=[b,r])],[cable((78,40,14),to='L'),floor(-60,85)],yaw=38)
def valiz():
    a=tasi();
    for k in a.keys:k['arm']=[(0,8,2,6),(10,16,20,6)]
    a.props=[db((1,0,0),side='L'),floor(-45,45)];return a
def pullthrough():return Anim([dict(hip=(-26,78),torso=66,head=-22,arm=(-18,-14,-24,-10),knee=(1,0,.7),foot=(0,AN,19)),dict(hip=(2,87),torso=-2,arm=(16,-2,26,-13),knee=(1,0,.6),foot=(0,AN,19))],[cable((-95,16,0),grip=2),floor(-60,45)],yaw=36)
def thrust(p='bar',bench__=True,tek=False,yaw=35):
    if bench__:
        A=dict(hip=(0,20),torso=-56,foot=(46,AN,13),knee=(.2,1,.15));B=dict(hip=(6,47),torso=-90,head=24,foot=(46,AN,13),knee=(.2,1,.15));P=[box([(-66,33,42),(-66,33,-42),(-38,33,42),(-38,33,-42),(-66,2,42),(-38,2,42),(-66,2,-42),(-38,2,-42)],r=2,z='arka'),floor(-70,70)]
    else:A=dict(hip=(0,10),torso=-90,foot=(40,AN,11),knee=(.2,1,.1));B=dict(hip=(4,36),torso=-122,head=30,foot=(40,AN,11),knee=(.2,1,.1));P=[floor(-85,60)]
    for k in(A,B):
        h=k['hip']
        if p=='bar':k.update(hand=(h[0]+(2 if bench__ or k is B else -4),h[1]+(13 if bench__ or k is B else 14),27),elbow=(-.2,-1,.9) if not bench__ else (-.6,-.3,1))
        elif bench__:J_=omuz_(k);u_=nrm(sub(J_['nek'],J_['wai']));c_=add(add(mid(J_['shL'],J_['shR']),cross(u_,(0,0,1)),17.5),u_,-17);k.update(hand=[(c_[0],c_[1],3),(c_[0]+u_[0]*5,c_[1]+u_[1]*5,-3)],elbow=(-u_[0]*.6,-u_[1]*.6-.2,1))
        else:k.update(arm=(84,14,88,8))
        if p=='mak':k.update(hand=(h[0]+(3 if k is B else -2),h[1]+(17 if k is B else 23),30),elbow=(-.6,-.3,1))
        if tek:k.update(foot=[(k['foot'][0],AN,8),(h[0]+72,h[1]+36,-8)],toe=[0,-60])
    return Anim([A,B],([bar(r=18,at=lambda J:add(J['pel'],(2,13,0) if bench__ else lerp((-4,14,0),(2,13,0),min(1,max(0,(J['pel'][1]-10)/26)))))] if p=='bar' else [lambda J,t:(lambda o:[(30,[(4,[(add(J['pel'],(*o,s*20)),5) for s in(1,-1)])]),('arka',[(3,[(add(J['pel'],(*o,s*30)),1.8),((-60,30,s*34),1.8)]) for s in(1,-1)]),('arka',[(3,[(add(J['pel'],(*o,30)),1.6),(add(J['pel'],(*o,-30)),1.6)])])])(lerp((-2,20),(3,14),t))] if p=='mak' else [])+P,yaw=yaw)
def legext(tek=False,yaw=42):
    a,b=(86,4,-6,2,80),(86,4,82,2,170);rp=(86,4,-6,2,80);A,B=dict(leg=a),dict(leg=b if not tek else [b,rp])
    k=dict(hip=(0,55),torso=-12,hand=(-6,42,19),elbow=(-1,0,.3));
    def kaval(J,q,z=0):  # bileğin 9 cm üstü, kaval kemiğinin önü
        u=nrm(sub(J['kn'+q],J['an'+q]));f=sub(J['to'+q],J['hl'+q]);f=nrm(sub(f,tuple(x*dot(f,u) for x in u)));return add(add(J['an'+q],u,9),add((0,0,z),f,8.2))
    pd=lambda J,t:[(5,[(4,[(kaval(J,q),4.5) for q in 'LR'] if not tek else [(kaval(J,'L',z),4.5) for z in(5,-5)])])]
    return Anim([M(k,A),M(k,B)],[pd,bench(-12,29,43,back=(60,78)),floor()],yaw=yaw)
def rulolu(yan):
    """baldırın arkasındaki rulo ve onu diz hizasındaki mile bağlayan kollar"""
    def f(J,t):
        R={q:add(J['an'+q],nrm(sub(J['to'+q],J['hl'+q])),-7) for q in yan};o=[(5,[(4,[(R[q],4.5) for q in yan])])] if len(yan)>1 else [(5,[(4,[(add(R[yan],(0,0,-5)),4.5),(add(R[yan],(0,0,5)),4.5)])])]
        for q in yan:s=1 if q=='L' else -1;z=s*21;k=J['kn'+q];o.append(('arka',[(3,[((R[q][0],R[q][1],R[q][2]),1.5),((R[q][0],R[q][1],z),1.5)]),(3,[((R[q][0],R[q][1],z),1.7),((k[0],k[1],z),1.7)])]))
        return o
    return f
def legcurl(pos='yat',tek=False,yaw=38):
    if pos=='yat':k=dict(hip=(0,54),torso=90,head=-22,hand=(58,40,18),elbow=(.2,-1,.3));a,b=(-90,3,-86,2,-20),(-90,3,-196,2,-130);P=[bench(-34,56,43),floor(-85,75)]
    if pos=='otur':k=dict(hip=(0,55),torso=-12,hand=(-6,42,19),elbow=(-1,0,.3));a,b=(86,4,80,2,170),(86,4,-18,2,70);P=[bench(-12,24,43,back=(60,78)),box([(30,68,15),(30,68,-15)],r=4.5),lambda J,t:[('arka',[(3,[((30,43,s*20),1.6),((30,68,s*20),1.6)]) for s in(1,-1)])],floor()]
    if pos=='ayak':k=dict(hip=(0,89.6),torso=10,hand=(34,104,18),elbow=(0,-1,.4));a,b=[(0,3,0,2,90),(0,3,0,2,90)],[(-2,3,-98,2,-8),(0,3,0,2,90)];P=[box([(38,20,12),(38,20,-12),(38,120,12),(38,120,-12)]),floor(-45,55)]
    pd=rulolu('LR' if pos!='ayak' else 'L')
    return Anim([M(k,leg=a),M(k,leg=b)],[pd]+P,yaw=yaw)
def nordik():
    def K(t):
        h=(42*math.sin(rad(t)),8+42*math.cos(rad(t)));return dict(hip=h,torso=t,leg=(t+0-2*t if 0 else -t,4,-90,2,-10),arm=(40+t*.3,10,110,-20))
    S=solve(K(76));return Anim([K(0),K(50),M(K(76),arm=None,duz=1,hand=(S['shL'][0]+4,5,24),elbow=(-.5,.4,1))],[box([(-37,15,17),(-37,15,-17)],r=4.5,z=60),post(-37,14,17),post(-37,14,-17),floor(-60,95)],yaw=32,n=12)
def calf(p='bar',pos='ayak',yaw=42):
    st=box([(6,5,18),(6,5,-18),(26,5,18),(26,5,-18),(6,1,18),(26,1,18),(6,1,-18),(26,1,-18)],r=1.5,z=-1200)
    if pos=='ayak':
        def K(dy,toe):
            k=dict(hip=(0,88+8+dy),foot=(0,AN+8+dy,10),toe=toe,tout=4);J=solve(M(k,arm=(0,5,4,4)));S=mid(J['shL'],J['shR'])
            if p in('bar','smith','mak'):k.update(sirtel(k) if p!='mak' else dict(hand=(S[0]+10,S[1]+6,20),elbow=(-.5,-1,.2)))
            elif p=='none':k.update(arm=(60,6,70,2))
            else:k.update(arm=(2,8,2,6))
            return k
        q=[bar(r=16,at=BACK)] if p in('bar','smith') else [db((1,0,0))] if p=='db' else [lambda J,t:[(9,[(4,[(add(J['sh'+q],(12,8,0)),4),(add(J['sh'+q],(-10,8,0)),4)])]) for q in 'LR']] if p=='mak' else []
        o=Anim([K(-5,-20),K(13,46)],q+([rail(-9.4)] if p=='smith' else [])+[st,floor()],yaw=yaw);return sirtbar(o) if p in('bar','smith') else o
    def K(dy,toe):
        k=dict(hip=(0,50),foot=(38,AN+8+dy,11),toe=toe,knee=(.3,1,.05),tout=0);J=solve(M(k,arm=(0,5,4,4)));kn=mid(J['knL'],J['knR']);k.update(hand=(kn[0]-9,kn[1]+(11.6 if p=='db' else 13),13),elbow=(-.4,-1,.6));return k
    q=[lambda J,t:[(9,[(4,[(add(J['kn'+q],(-6,9,0)),4) for q in 'LR'])])]] if p=='mak' else [bar(r=13,L=34)] if p=='bar' else [db()]
    st=box([(44,5,18),(44,5,-18),(64,5,18),(64,5,-18),(44,1,18),(64,1,18),(44,1,-18),(64,1,-18)],r=1.5,z=-1200)
    return Anim([K(-5,-20),K(10,40)],q+[bench(-16,16,41),st,floor(-35,70)],yaw=yaw)
def esekcalf():
    st=box([(6,5,18),(6,5,-18),(26,5,18),(26,5,-18),(6,1,18),(26,1,18),(6,1,-18),(26,1,-18)],r=1.5,z=-1200);k=dict(torso=82,head=-10,tout=4,elbow=(0,-1,.3))
    return Anim([M(k,hip=(-10,89),foot=(0,9,10),toe=-20,hand=(58,68,16)),M(k,hip=(-10,106),foot=(0,27,10),toe=46,hand=(58,68,16))],[box([(48,60,22),(48,60,-22),(74,60,22),(74,60,-22)]),post(61,58),st,floor(-40,80)],yaw=35)
def yanyuz(J,q,s):
    """uyluğun yatay düzlemde dış (s=1) ya da iç (-1) yüzü"""
    u=nrm(sub(J['kn'+q],J['hi'+q]));n=nrm((-u[2],0,u[0]));return tuple(x*s*(1 if q=='L' else -1) for x in n)
def acma(ac=True):
    a,b=(82,5,-4,2,80),(82,38,-4,4,80);k=dict(hip=(0,53),torso=-8,hand=(-4,44,20),elbow=(-1,0,.4));K=[M(k,leg=a),M(k,leg=b)];s=1 if ac else -1
    pd=lambda J,t:[(4,[(4,[(add(add(lerp(J['kn'+q],J['hi'+q],.42),yanyuz(J,q,s),11.2),(0,2,0)),4),(add(add(J['kn'+q],yanyuz(J,q,s),9.6),(0,2,0)),4)])]) for q in 'LR']
    return Anim(K if ac else K[::-1],[pd,bench(-12,22,41,back=(60,82)),floor()],yaw=62)
def ayaklateral(yon='dis',yaw=80,p='cable'):
    s=(0,3,0,3,90);b={'dis':(0,34,0,36,90),'ic':(8,-22,8,-20,96),'arka':(-32,3,-36,2,40)}[yon];A=dict(hip=(0,89.6),leg=[(0,10,0,12,90) if yon=='ic' else s,s],arm=[(4,14,6,12),(30,24,80,20)]);B=dict(hip=(0,89.6),torso=0 if yon!='arka' else 14,leg=[b,s],arm=A['arm'])
    if yon=='arka':yaw=35;A['arm']=B['arm']=(56,6,84,4);A['torso']=6
    q=[cable({'dis':(4,8,-70),'ic':(4,8,85),'arka':(75,8,9)}[yon],to='anL')] if p=='cable' else [cable({'arka':(0,8,-9)}.get(yon,(0,8,-9)),to='anL')] if p=='band' else []
    if yon=='arka':H=solve(A);x,y,z=H['haL'];A['el_']=0;q=q+[lambda J,t:[('arka',[(3,[((x,y,-30),1.5),((x,y,30),1.5)])])],post(x,y,30,1.7),post(x,y,-30,1.7)]
    if yon!='arka':
        h=solve(A)['haR'];q=q+[lambda J,t:[('arka',[(3,[((h[0],1,h[2]),1.7),((h[0],150,h[2]),1.7)]),(3,[((h[0]-14,1.4,h[2]),1.7),((h[0]+14,1.4,h[2]),1.7)]),(3,[((h[0],1.4,h[2]-14),1.7),((h[0],1.4,h[2]+14),1.7)])])]]
    return Anim([A,B],q+[floor(-60,75)],yaw=yaw)
def dort(kind,yaw=32):
    k=dict(hip=(-14,49),torso=83,head=-12,duz=1,hand=(33,5,16),elbow=(-1,0,.2));L0=(0,2,-90,2,-10);A,B={'esek':(M(k,leg=[L0,L0]),M(k,leg=[(-88,3,-178,2,-100),L0])),'yangin':(M(k,leg=[L0,L0]),M(k,leg=[(0,72,-88,30,-10),L0])),'kopek':(M(k,leg=[L0,L0],duz=[1,1],hand=[(32,5,16),(32,5,-16)]),M(k,leg=[L0,(-90,2,-88,2,0)],duz=[0,1],hand=[(90,58,17),(32,5,-16)])),'kedi':(M(k,torso=66,curl=46,head=34,leg=L0,hip=(-14,49)),M(k,torso=104,curl=-32,head=-44,leg=L0,hip=(-14,48)))}[kind]
    return Anim([A,B],[floor(-75,60)],yaw=yaw)
def yanyat(hip,l,sol,sag,kn=(1,0,0),knR=None,**k):
    """sol yanına yatık: baş +z, ayaklar -z; sol alt, sağ üst taraf"""
    r=rad(l);return M(dict(hip=(0,hip,0),lean=l,lean0=l,hipaxis=(0,-math.sin(r),math.cos(r)),foot=[sol,sag],knee=[(*kn[:2],kn[2]),(*(knR or kn)[:2],-(knR or kn)[2])],tout=0),k)
def yankol(k):
    """yan yatışta alttaki kol başın altında yere uzanır, üstteki el göğsün önünde yere basar"""
    S=omuz_(k);return M(k,hand=[(6,5,S['shL'][2]+53),(34,5,S['shL'][2]-22)],duz=1,elbow=[(1,.2,0),(.2,1,-.3)],parmak=[(.1,0,1),(1,0,.3)])
def yanbacak(kind='kaldir'):
    if kind=='kaldir':A=yankol(yanyat(18,79,(0,8,-82),(0,24,-82),headlean=-4));B=M(A,foot=[(0,8,-82),(0,66,-68)]);P=[floor(-35,45,95)]
    if kind=='midye':A=yankol(yanyat(18,79,(-14,8,-36),(-14,20,-36),headlean=-4,bilekac=85));B=M(A,knee=[(1,0,0),(.45,1,0)]);P=[floor(-40,55,75)]
    return Anim([A,B],P,yaw=-80,pitch=16)
def yanplank(dirsek=True):
    h=30 if dirsek else 50;l=72 if dirsek else 53;A=yanyat(h,l,(0,7,-80),(2,17,-80),hand=[(26,5,46),(0,h+8,6)] if dirsek else [(2,5,52),(0,h+8,6)],elbow=[(-.3,-1,0),(0,.2,-1)]);S=solve(A)['shL']
    A['hand']=[(24,5,S[2]) if dirsek else (1,5,S[2]),0];A['duz']=[0 if dirsek else 1,0];A['elbow']=[A['elbow'][0],(-1,0,0)];K_=[M(A,hip=(0,h-13,0),lean0=l+4,lean=l-10),A]
    for i,q in enumerate(K_):R_=omuz_(q)['shR'];K_[i]=M(q,hand=[q['hand'][0],(R_[0]+1,R_[1]+57,R_[2]-3)])
    return Anim(K_,[floor(-35,45,100)],yaw=-78,pitch=14)
# ---- karın ----
def crunch(kind='crunch',yaw=32):
    y=10;f=dict(foot=(38,AN,11),knee=(.2,1,.1));hd=(190,34,60,-46)
    def H(k):  # eller başın yanında
        J=solve(M(k,arm=(0,5,4,4)));c=J['he1'];d=nrm(sub(J['he2'],J['he1']));k.update(hand=(c[0]+d[0]*2,c[1]+d[1]*2,12),elbow=(d[0],d[1],1.3));return k
    A=dict(hip=(0,y),torso=-90,curl=2,head=6)
    B={'crunch':dict(hip=(0,y),torso=-90,curl=34,head=14),'situp':dict(hip=(0,y),torso=-18,curl=24,head=8),'bisiklet':None}.get(kind)
    P=[floor(-85,60)]
    if kind in('crunch','situp'):return Anim([H(M(A,f)),H(M(B,f))],P,yaw=yaw)
    if kind=='bisiklet':
        a,b=(163,3,78,2,140),(101,3,98,2,160);return Anim([H(dict(hip=(0,y),torso=-88,curl=32,head=10,twist=-32,leg=[a,b])),H(dict(hip=(0,y),torso=-88,curl=32,head=10,twist=32,leg=[b,a]))],[floor(-80,90)],yaw=yaw)
    if kind=='kalkik':return Anim([H(M(A,leg=(170,5,92,3,170))),H(M(A,curl=34,head=14,leg=(170,5,92,3,170)))],P,yaw=yaw)
    if kind=='tersmekik':return Anim([dict(hip=(0,y),torso=-90,arm=(86,14,88,8),leg=(170,4,70,2,150)),dict(hip=(-6,22),torso=-112,curl=22,arm=(78,14,84,8),leg=(212,4,110,2,190))],P,yaw=yaw)
    if kind=='bacak':return Anim([dict(hip=(0,y),torso=-90,arm=(86,14,88,8),leg=(96,3,94,2,150)),dict(hip=(0,y),torso=-90,arm=(86,14,88,8),leg=(178,3,178,2,250))],[floor(-85,95)],yaw=yaw)
    if kind=='v':return Anim([dict(hip=(0,y),torso=-90,arm=(262,6,264,4),leg=(94,3,93,2,150)),dict(hip=(0,y),torso=-42,curl=12,arm=(116,4,118,2),leg=(142,3,142,2,212))],[floor(-95,95)],yaw=yaw)
    if kind=='hollow':return Anim([dict(hip=(0,y),torso=-92,curl=20,head=10,arm=(250,8,250,6),leg=(108,3,108,2,165))],[floor(-95,95)],yaw=yaw)
    if kind in('makas','cirpma'):
        k=dict(hip=(0,y),torso=-90,curl=14,head=8,arm=(86,14,88,8));a,b=(100,3,99,2,150),(122,3,121,2,170)
        if kind=='cirpma':return Anim([M(k,leg=[a,b]),M(k,leg=[b,a])],[floor(-85,95)],yaw=yaw)
        o=M(k,leg=(108,19,108,19,150));u,d=(117,-9,117,-9,160),(100,-9,100,-9,145);return don_(Anim([o,M(k,leg=[u,d]),o,M(k,leg=[d,u]),o],[floor(-85,95)],yaw=50,n=16),3200)
    if kind=='rus':
        def K(s):return dict(hip=(0,y),torso=-38,twist=s*-42,foot=(46,16,10),knee=(.2,1,.1),hand=[(2+6*(1-s*s),25+31*(1-s*s),s*36+4),(2+6*(1-s*s),25+31*(1-s*s),s*36-4)],elbow=(-.4,-.2,1))
        return Anim([K(-1),K(-.55),K(0),K(.55),K(1)],[ball(r=9),floor(-60,75)],yaw=-68,pitch=24)
    if kind=='bocek':
        a,b=(176,4,90,2,165),(100,3,99,2,165);u,d=(180,4,180,2),(262,4,264,2);return Anim([dict(hip=(0,y),torso=-90,leg=[a,a],arm=[u,u]),dict(hip=(0,y),torso=-90,leg=[b,a],arm=[u,d])],[floor(-95,95)],yaw=yaw)
    if kind=='topuk':
        def K(s):return dict(hip=(0,y),torso=-90,curl=28,head=10,lean=s*24,lean0=s*8,foot=(27,AN,15),knee=(.2,1,.1),hand=[(22 if s>0 else -6,8,24),(22 if s<0 else -6,8,-24)],elbow=(-.3,0,1))
        return Anim([K(-1),K(1)],P,yaw=50)
def crunchmak():
    def K(t,c):
        k=M(SEAT,hip=(0,51),torso=t,curl=c,head=c*.3);J=solve(M(k,arm=(0,5,4,4)));H=J['he1'];d=nrm(sub(J['he2'],J['he1']));k.update(hand=(H[0]+d[1]*6,H[1]-d[0]*6+2,16),elbow=(.7,-1,.4));return k
    return Anim([K(-6,2),K(22,46)],[lambda J,t:[(4,[(3,[(add(J['ha'+q],(0,0,-6)),1.6),(add(J['ha'+q],(0,0,6)),1.6)]) for q in 'LR'])],bench(-14,20,back=(62,84)),lambda J,t:[('arka',[(3,[((-24,2,0),2),((-24,150,0),2)]),(3,[((-24,150,-19),2),((-24,150,19),2)]),*[(3,[((-24,150,s*22),1.8),(add(J['ha'+q],(0,0,s*6)),1.6)]) for q,s in(('L',1),('R',-1))]])],floor(-45,50)],yaw=44)
def kablocrunch():
    def K(t,c,h):
        k=dict(hip=(-16,50),torso=t,curl=c,head=h,leg=(20,4,-90,2,-10));J=solve(M(k,arm=(0,5,4,4)));H=J['he1'];k.update(hand=(H[0]+9,H[1]+5,13.5),elbow=(.6,-1,.5));return k
    return Anim([K(12,8,10),K(38,64,24)],[halatuc((44,190,0),20),floor(-65,50)],yaw=38)
def plank(yuksek=False):
    g=govde(12);S=(duzgovde()[1],0)
    if yuksek:g=duzgovde()[0]
    return Anim([M(g,arm=(-2,2,88,-6),head=-4) if not yuksek else M(g,hand=(S[0]+2,5,20),elbow=(-1,0,.1),duz=1)],[floor(-95,85)],yaw=28)
def dagci():
    """ayaklar sırayla öne gelir; diz yerden geçerken kalça hafifçe yükselir, omuz el üstünde kalır"""
    g,sx=duzgovde();S=omuz_(g)['shL'];n=lambda p:(p[0],p[1],-p[2]);h0=g['hip']
    def K(on,ark,yk,kn,t):
        h=(h0[0]-yk*.35,h0[1]+yk);k=M(g,hip=h,torso=90-math.degrees(math.atan2(S[1]-h[1],S[0]-h[0])),hand=(sx+2,5,20),elbow=(-1,0,.1),duz=1);return M(k,foot=[on,n(ark)],knee=[kn,(.1,-1,0)],toe=[t,70])
    a=(-78,14.5,8);A=K((-8,20,8),a,7,(1,-.2,.15),50);O=K((-47,34,9),(-78,16,8),17,(1,-.6,.2),62);P=K((-66,22,8),a,11,(.5,-1,.1),70);f=lambda k:cevir_(k)
    o=don_(Anim([A,O,P,f(O),f(A),f(O),f(P),O,A],[floor(-95,75)],yaw=28,n=32),1900);return o
def cevir_(k):
    return M(k,**{x:[(q[0],q[1],-q[2]) if x=='foot' else q for q in k[x][::-1]] for x in('foot','knee','toe')})
def teker():
    K=[]
    for t in(0,.25,.5,.75,1):
        f=lambda a,b:a+(b-a)*t
        k=dict(hip=(f(-6,30),f(48,25)),torso=f(60,82),curl=f(24,6),leg=(f(-8,-62),4,-90,2,-10));S=solve(k)['shL'];k['hand']=(S[0]+math.sqrt(max(9,58.8**2-(S[1]-14)**2-(S[2]-10)**2)),14,10);k['elbow']=(-.2,-1,.1);K.append(k)
    return Anim(K,[lambda J,t:[(8,[(3,[(add(mid(J['haL'],J['haR']),(0,0,-15)),1.4),(add(mid(J['haL'],J['haR']),(0,0,15)),1.4)]),(4,ring(mid(J['haL'],J['haR']),11))])],floor(-60,130)],yaw=30)
def don(kind='pallof'):
    k=dict(hip=(0,86),foot=(0,AN,17),knee=(1,0,.2))
    if kind=='pallof':return Anim([M(k,hand=[(22,118,5),(22,118,-5)],elbow=(0,-1,.6)),M(k,hand=[(57,122,3),(57,122,-3)],elbow=(0,-1,.6))],[cable((30,120,-110)),floor()],yaw=48)
    a,b={'yukari':((30,158,-32),(32,82,36)),'asagi':((32,80,-36),(30,158,32)),'yatay':((44,122,-34),(44,122,34))}[kind];F={'yukari':(20,200,-110),'asagi':(20,8,-110),'yatay':(20,124,-120)}[kind]
    K=lambda h,s:M(k,twist=s,hand=[(h[0],h[1],h[2]+4),(h[0],h[1],h[2]-4)],elbow=(0,-1,.4))
    Q=[K(a,38),K((54,(a[1]+b[1])/2,0),0),K(b,-38)]
    if kind!='yatay':
        for q_,w in zip(Q,(0,.4,1)):q_.update(foot=[(0,AN,17),(0,AN+7*w,-17)],toe=[0,38*w],tout=[8,8-48*w])
    return Anim(Q,[cable(F,grip=2),floor()],yaw=62)
def yanbuk(p='db'):
    r=(4,6,6,5);k=dict(hip=(0,88))
    def Y(l):J=omuz_(M(k,lean=l));S=J['shR'];z=-29.5;return (2,S[1]-math.sqrt(max(1,KOL**2-(z-S[2])**2)),z)
    SOL=lambda l:(lambda J:(J['he1'][0]-1,J['he1'][1]+2,J['he1'][2]+12))(omuz_(M(k,lean=l)));a_,b_=-22,16
    return Anim([M(k,lean=l,hand=[SOL(l),Y(l)],elbow=[(.2,.2,1),(-1,0,-.1)]) for l in(a_,(a_+b_)/2,b_)],([db((1,0,0),side='R')] if p=='db' else [])+[floor()],yaw=80)
def superman():return Anim([dict(hip=(0,13),torso=90,arm=(86,8,88,6),leg=(-82,4,-87,3,-10)),dict(hip=(0,13),torso=90,curl=-12,head=-8,arm=(104,8,106,6),leg=(-98,4,-101,3,-20))],[floor(-95,110)],yaw=28)
def ayakrulo(k):
    """topukların üstüne basan rulo ve ayak tabanı plakası"""
    J=solve(M(k,torso=60));a=J['anL'];s=nrm(sub(a,J['knL']));n=(-abs(s[1]),abs(s[0]),0);n=n if n[1]>0 else (-n[0],-n[1],0);c=add(add(a,n,8.4),s,-3);return box([(c[0],c[1],15),(c[0],c[1],-15)],r=4.5)
def hiper(ters=False):
    k=dict(hip=(0,78),leg=(-58,4,-58,3,30));f=lambda t,h:M(k,torso=t,head=h,arm=(t+10,30,t+120,-70));ar=lambda t:dict()
    def K(t,c):
        q=M(k,torso=t,curl=c);J=solve(M(q,arm=(0,5,4,4)));H=add(mid(J['shL'],J['shR']),nrm(sub(J['wai'],J['nek'])),12);n=cross(nrm(sub(J['nek'],J['pel'])),(0,0,1));H=add(H,n,18.5);q.update(hand=[(H[0],H[1],-7),(H[0]+n[0]*3.5,H[1]+n[1]*3.5,7)],elbow=(n[0]*.4-0,n[1]*.4-.6,1));return q
    return Anim([K(56,0),K(124,16)],[box([(.2,64,16),(.2,64,-16),(-13.4,55.6,16),(-13.4,55.6,-16)]),post(-6.6,57),ayakrulo(k),lambda J,t:[('arka',[(3,[((-86,2,0),1.8),((10,2,0),1.8)]),(3,[((-84,2,0),1.6),(solve(k)['anL'][:2]+(0,),1.6)])])],floor(-100,70)],yaw=35)
# ---- tüm vücut, kardiyo ----
def rafta(W,t):
    """barın elin ortasına göre yeri; W: barın ön omuzda durduğu anahtarlar"""
    m=len(W)-1;x=t*m;i=min(int(x),m-1);w=W[i]+(W[i+1]-W[i])*(x-i);return lambda J:add(mid(J['haL'],J['haR']),(3*w,-4*w,0))
def donus(z=22.5):
    """silkmede çekişle ön omuz rafı arası: bar göğsün üstünde, dirsekler barın altında"""
    k=dict(hip=(-8,84),torso=6,foot=(0,AN+1,13),toe=4,knee=(1,0,.3));S=omuz_(k)['shL'];return M(k,hand=(S[0]+14,S[1]-7,z+2),elbow=(-.15,-1,.6))
def itis(k,z=22):
    """ön omuzdan itişin başı ve barın yüzün önünden geçtiği an"""
    S=omuz_(k)['shL'];return[M(k,hand=(S[0]+12,S[1]+7,z),elbow=(.45,-1,.35)),M(k,hand=(S[0]+15,S[1]+27,z),elbow=(.3,-.8,.6))]
def clean(snatch=False,p='bar',press_=False):
    """yerden çekiş düz kolla, kalça açılınca dirsek; silkmede bar ön omuza, koparmada kilitli kolla baş üstüne"""
    z=22.5 if not snatch else 36;f=lambda **k:sarkan(M(dict(hand=(9,40,z)),k));raf=lambda k:onraf(k) if p=='bar' else (lambda S:M(k,hand=(S[0]+8,S[1]+8,20),elbow=(.6,-1,.3)))(omuz_(k)['shL'])
    kilit=lambda k:(lambda S:M(k,hand=(S[0]-1,kolboyu(k,S[0]-1,z,1),z),elbow=(0,.2,1)))(omuz_(k)['shL'])
    A,C,E=f(hip=(-34,58) if not snatch else (-34,52),torso=58 if not snatch else 60,head=-18),f(hip=(-27,75),torso=52,head=-14),f(hip=(1,96),torso=-3,foot=(0,13,11),toe=36)
    H=dict(hip=(0,95),torso=-3,foot=(0,13,11),toe=36,hand=(13,106 if not snatch else 118,z),elbow=(-.3,.4,1));son=raf if not snatch else kilit
    Y,D_=son(dict(hip=(-15,68),torso=14,foot=(0,AN,14),toe=0,knee=(1,0,.4))),son(dict(hip=(0,88),torso=0,foot=(0,AN,14),toe=0));K=[A,C,E,H,Y,D_]
    W=[0,0,0,0,1,1] if not snatch else [0]*6
    if not snatch:K.insert(4,donus(z));W.insert(4,.3)
    if press_:K+=[*itis(dict(hip=(0,88),foot=(0,AN,14),toe=0)),dict(hip=(0,88),foot=(0,AN,14),toe=0,hand=(-1,193,22),elbow=(.2,-.6,.7))];W+=[.3,0,0]
    m=len(K)-1;o=Anim(K,[lambda J,t:bar(r=20,at=rafta(W,t))(J,t) if p=='bar' else db()(J,t),floor(-55,50)],yaw=42,n=3*m)
    def bag(k,t):
        x=t*m;return sarkan(k) if x<=2+1e-6 else kilit(k) if snatch and x>=4-1e-6 else k
    o.bag=bag;return o
def thruster(p='bar'):
    a=squat('onbar');A,B=a.keys[1],a.keys[0];y=48
    if p!='bar':
        for k in(A,B):S=mid(solve(k)['shL'],solve(k)['shR']);k.update(hand=(S[0]+8,S[1]+8,20) if p!='top' else (S[0]+18,S[1]-2,9),elbow=(.6,-1,.3) if p!='top' else (.2,-1,.5))
    if p=='top':
        T=dict(hip=(0,88),foot=A['foot'],tout=14,hand=(12,190,10),elbow=(.2,-.6,.7))
        def top(J,t):
            x=t*6;h=add(mid(J['haL'],J['haR']),(3,6,0));d=(33,236,0);c=h if x<=2 or x>=4 else lerp(h,d,x-2) if x<3 else lerp(d,h,x-3);return [(4,[(4,[(c,12)])])]
        return don_(Anim([A,B,T,T,T,B,A],[top,floor(-45,50),box([(47,2,40),(47,2,-40),(47,262,40),(47,262,-40)],r=1.5,z=-1500)],yaw=44,n=24),3800)
    C=dict(hip=(0,88),hand=(0,193,22),elbow=(.2,-.6,.7))
    return Anim([A,B,C],[(lambda J,t:bar(r=17,at=lambda J:add(mid(J['haL'],J['haR']),lerp((3,-4,0),(0,0,0),min(1,max(0,t*2-1)*2))))(J,t)) if p=='bar' else db(neu),floor()],yaw=44)
def burpee():
    g,sx=duzgovde();S=(sx,0);return Anim([dict(hip=(0,112),foot=(0,30,9),toe=50,arm=(170,8,176,4)),dict(hip=(0,98),foot=(0,14,9),toe=34,arm=(96,8,100,6)),dict(hip=(0,88),arm=(6,6,10,4)),dict(hip=(-20,40),torso=66,foot=(0,12,8),toe=30,duz=1,hand=(34,5,24),knee=(1,0,.05),elbow=(-1,0,.2)),dict(hip=(-18,58),torso=78,foot=(-52,15,8),toe=45,duz=1,hand=(34,5,23),knee=(1,-.1,.1),elbow=(-1,0,.2)),M({k:v for k,v in g.items()},hip=(g['hip'][0]+0,g['hip'][1]),duz=1,hand=(S[0]+2,5,19),elbow=(-1,0,.2)),M(govde(8),duz=1,hand=(S[0]+2,5,22),elbow=(-1,.3,.5))],[floor(-95,75)],yaw=28,n=24)
def jack():
    A=dict(hip=(0,87),foot=(0,AN,6),toe=0,tout=8,arm=(2,8,2,6));H=dict(hip=(0,97),foot=(0,17,20),toe=36,tout=14,arm=(2,80,2,86));B=dict(hip=(0,82),foot=(0,AN,34),toe=0,tout=20,knee=(1,0,.4),arm=(2,150,2,164));return don_(Anim([A,H,B,H,A],[floor(-32,32,48)],yaw=80,n=16),1250)
def eliptik():
    """ayaklar pedalda elips çizer; her pedal kendi yanındaki kolu iter, ayak öndeyken el geridedir"""
    P0=(50,76);on_=lambda f:(f[0]+17,f[1]-AN-2)
    def kol(f):   # kolun açısı: alt ucu pedalın önüne hep aynı uzaklıkta
        p=on_(f);a,b=-60,60
        for _ in range(40):
            m=(a+b)/2;x,y=P0[0]+52*math.sin(rad(m)),P0[1]-52*math.cos(rad(m))
            if x-math.sqrt(max(0,34**2-(y-p[1])**2))>p[0]:b=m
            else:a=m
        return (x,y),(P0[0]-46*math.sin(rad(m)),P0[1]+46*math.cos(rad(m)))
    def K(i):
        a=-2*math.pi*i/12;f=[(-2+s*21*math.cos(a),26+s*7*math.sin(a),9*s) for s in(1,-1)];h=[kol(q)[1] for q in f];return dict(hip=(-4,104),torso=5,foot=f,tout=2,knee=(1,0,.1),hand=[(h[0][0],h[0][1],20),(h[1][0],h[1][1],-20)],elbow=(-.6,-1,.3))
    def makine(J,t):
        o=[]
        for q,s in(('L',1),('R',-1)):
            f=J['an'+q];p=on_(f);al,_=kol(f);h=J['ha'+q];d=nrm(sub(h,(*P0,s*20)));o+=[(-4,[(4,[((f[0]+x,f[1]-AN-2,s*9+z),1.6) for x in(-9,17) for z in(-5,5)])]),('arka',[(3,[((*p,s*13),1.6),((*al,s*18),1.6)]),(3,[((*al,s*18),1.8),((*P0,s*20),1.8)]),(3,[((*P0,s*20),1.8),(add(h,d,9),1.5)])])]
        return o
    return don_(Anim([K(i) for i in range(13)],[makine,lambda J,t:[('arka',[(3,[((50,76,-20),2),((50,76,20),2)]),(3,[((50,76,0),2.4),((58,2,0),2.4)]),(3,[((-55,2,0),2.2),((72,2,0),2.2)]),(3,[((-55,2,-22),2),((-55,2,22),2)]),(3,[((72,2,-22),2),((72,2,22),2)]),(3,[((50,76,0),2),((56,118,0),2)]),(4,[((55,116,10),2.5),((55,116,-10),2.5),((60,130,10),2.5),((60,130,-10),2.5)])])],floor(-60,78)],yaw=32,n=24),1500)
def merdiven():
    """basamaklar aşağı akar; destek ayağı basan basamakla iner, öbürü iki üst basamağa çıkar"""
    R,Y,C=22,20,26;bas=lambda u:(u*R,C+u*Y);X=-5
    def ayak(s):   # s: 0 basış, 1.1 kalkış, 2 yeni basış
        s%=2
        if s<=1.1:x,y=bas(1-s);return (x+X,y+AN+1.5,0)
        N=[(*[v+w for v,w in zip(bas(-.1),(X,AN+1.5))],0),(-17,49,38),(-9,71,24),(12,72,4),(R+X,C+Y+AN+1.5,0)];v=(s-1.1)/.9*4;i=min(3,int(v));return lerp(N[i],N[i+1],v-i)
    def K(i):
        s=i/10;l,r=ayak(s),ayak(s+1);return dict(hip=(0,110+1.5*math.cos(2*math.pi*(s-.55))),torso=7,foot=[(l[0],l[1],9),(r[0],r[1],-9)],toe=[l[2],r[2]],tout=3,knee=(1,.1,.1),hand=(26,117,26),elbow=(-1,-.3,.2))
    def basamak(J,t):
        o=[]
        for k in range(-1,5):
            x,y=bas(max(-1,min(2,k-2*t)));o.append((-30-k,[(4,[((x+a,y,b),1.5) for a in(-10,10) for b in(-23,23)])]))
        return o
    yan=lambda J,t:[('arka',[(3,[((44,132,s*26),1.7),((8,102,s*26),1.7)]),(3,[((8,102,s*26),1.7),((8,3,s*26),1.7)]),(3,[((44,132,s*26),1.7),((62,3,s*26),1.7)]),(3,[((-32,3,s*26),1.8),((62,3,s*26),1.8)])]) for s in(1,-1)]+[('arka',[(3,[((44,132,-26),1.7),((44,132,26),1.7)]),(4,[((45,136,14),2.5),((45,136,-14),2.5),((50,150,14),2.5),((50,150,-14),2.5)])])]
    return don_(Anim([K(i) for i in range(21)],[basamak,yan,floor(-45,75)],yaw=30,n=40),2600)
def kos(kind='kos',yaw=22):
    if kind=='elips':return eliptik()
    if kind=='merdiven':return merdiven()
    P=[floor(-45,45)]
    f=dict(kos=((52,3,-34,2,60),(-34,3,-84,2,-10),12),diz=((96,3,2,2,92),(0,3,-2,2,90),2),yuru=((26,3,8,2,95),(-22,3,-32,2,50),3),merdiven=((62,3,4,2,92),(-6,3,-14,2,78),10),elips=((40,3,-14,2,74),(-14,3,-40,2,54),6))[kind];l,r,t=f
    arm1,arm2=((40,5,120,-6),(-50,8,40,2)) if kind!='yuru' else ((22,6,40,2),(-24,6,-6,3));y=84 if kind!='kos' else 88
    if kind=='elips':P=[lambda J,t:[('arka',[(3,[(J['an'+q],2.4),(add(J['an'+q],(20,-2,0)),2.4)]),(3,[(J['ha'+q],1.5),((58,40,14 if q=='L' else -14),1.5)])]) for q in 'LR'],floor(-60,70)];arm1,arm2=(56,5,96,2),(20,5,80,2)
    if kind=='merdiven':P=[box([(8,20,20),(8,20,-20),(34,20,20),(34,20,-20)],r=2,z='arka'),box([(-24,2,20),(-24,2,-20),(6,2,20),(6,2,-20)],r=2,z='arka'),floor(-40,50)]
    if kind=='kos':P=[box([(-60,1,22),(-60,1,-22),(60,1,22),(60,1,-22)],r=2,z=-1500),lambda J,t:[('arka',[(3,[((56,2,s*24),1.7),((66,112,s*24),1.7)]),(3,[((66,112,s*24),1.7),((36,100,s*24),1.7)])]) for s in(1,-1)]+[('arka',[(4,[((64,110,18),2.5),((64,110,-18),2.5),((69,124,18),2.5),((69,124,-18),2.5)])])]]
    if kind in('kos','yuru'):
        l,r,m,n=((30,3,10,2,100),(-26,3,-62,2,10),(6,3,-14,2,82),(30,3,-88,2,0)) if kind=='kos' else ((24,3,15,2,112),(-18,3,-34,2,44),(2,3,-7,2,84),(20,3,-38,2,48))
        a0=(0,8,40,2) if kind=='kos' else (0,7,14,3);K=[dict(torso=t,hip=(0,88),leg=[l,r],arm=[arm2,arm1]),dict(torso=t,hip=(0,88),leg=[m,n],arm=[a0,a0]),dict(torso=t,hip=(0,88),leg=[r,l],arm=[arm1,arm2]),dict(torso=t,hip=(0,88),leg=[n,m],arm=[a0,a0])]
        K=[yere(k,AN+(5 if kind=='kos' and i%2==0 else 2 if kind=='kos' else 0)) for i,k in enumerate(K)];o=don_(Anim(K+[K[0]],P,yaw=yaw+8,n=16),760 if kind=='kos' else 1150);o.bag=basma if kind=='yuru' else None;return o
    A=yere(dict(hip=(0,y),torso=t,leg=[l,r],arm=[arm2,arm1]));B=yere(dict(hip=(0,y),torso=t,leg=[r,l],arm=[arm1,arm2]));return Anim([A,B],P,yaw=yaw+8)
def tasi():
    a=kos('yuru',28)
    for k in a.keys:k['arm']=(0,8,2,6)
    a.props=[db((1,0,0)),floor(-45,45)];a.bag=basma;return a
def kizak():
    l,r,m,n=(52,4,-18,2,72),(-34,4,-52,2,20),(14,4,-40,2,45),(34,4,-70,2,10);K=[yere(dict(torso=52,head=-22,hip=(-24,78),leg=g,hand=(45.4,86,18),elbow=(-.4,-1,.3))) for g in([l,r],[m,n],[r,l],[n,m])]
    for k in K:h=k['hip'];k['torso']=52
    o=don_(Anim(K+[K[0]],[box([(46,6,22),(46,6,-22),(98,6,22),(98,6,-22)],r=3),lambda J,t:[('arka',[(3,[((48,8,s*18),1.8),((44,104,s*18),1.8)])]) for s in(1,-1)],floor(-85,110)],yaw=30,n=16),1200);o.bag=basma;return o
def ip():
    def halat_(J,t):
        a=2*math.pi*t;P=[(-math.sin(a)*math.sin(math.pi*i/12)*92,100-math.sin(math.pi*i/12)*98*math.cos(a),58*math.cos(math.pi*i/12)) for i in range(1,12)];Q=[J['haL']]+P+[J['haR']];arka=math.sin(a)>0
        S=[(3,[(p,.6),(q,.6)]) for p,q in zip(Q,Q[1:])];N=[(3,[(J['haL'],.6),(J['haL'],.6)]) for _ in S];return [('on',S if arka else N),('arka',N if arka else S)]
    y=lambda h,toe:dict(hip=(0,88+h),foot=(0,AN+3+h,6),toe=toe,arm=(-6,16,52,44));return don_(Anim([y(11,48),y(3,24),y(0,16),y(3,24),y(11,48)],[halat_,floor()],yaw=62,n=16),640)
def halat():
    """iki halat, kollar sırayla iner kalkar; dalga ileri gider"""
    k=dict(hip=(-16,72),torso=26,foot=(0,AN,16));a,b=(20,5,70,2),(60,5,120,2)
    def ip_(J,t):
        o=[]
        for q,f in(('L',0),('R',math.pi)):
            s=1 if q=='L' else -1;h=J['ha'+q];o.append(halat_(h,(150,3,s*5),12,lambda u,f=f:(0,max(-h[1]*(1-u)+3 if 0 else -99,math.sin(math.pi*min(1,u*1.25))*9*math.sin(7*u-2*math.pi*t+f)-h[1]*.55*math.sin(math.pi*u)),0)))
        return o
    q=lambda t:M(k,arm=[lerp(a,b,(1-math.cos(2*math.pi*t))/2),lerp(b,a,(1-math.cos(2*math.pi*t))/2)])
    return don_(Anim([q(i/8) for i in range(9)],[ip_,floor(-40,150)],yaw=35,n=16),900)
def kutuzip():
    h=42;y=h+AN;C=dict(hip=(-46,66),torso=44,foot=(-24,AN,11),toe=0,arm=(-40,8,-20,4),knee=(1,0,.2));r=dict(arm=(4,8,8,4),knee=(1,0,.2));D=M(r,hip=(40,h+88),torso=0,foot=(42,y,11),toe=0)
    return don_(Anim([C,dict(hip=(-6,112),torso=14,foot=(8,62,11),toe=20,arm=(110,8,120,4),knee=(1,0,.2)),dict(hip=(26,h+66),torso=32,foot=(42,y,11),toe=0,arm=(60,8,80,4),knee=(1,0,.2)),D,D,
        M(r,hip=(30,h+85),torso=6,foot=[(42,y,11),(4,62,-11)],toe=[0,20]),M(r,hip=(-4,82),torso=10,foot=[(42,y,11),(-24,AN,-11)],toe=0),M(r,hip=(-16,87),torso=6,foot=[(6,62,11),(-24,AN,-11)],toe=[20,0]),M(r,hip=(-24,88),torso=0,foot=(-24,AN,11),toe=0),C],
        [box([(18,h-3,24),(18,h-3,-24),(66,h-3,24),(66,h-3,-24),(18,2,24),(18,2,-24),(66,2,24),(66,2,-24)],r=2,z='arka'),floor(-70,80)],yaw=32,n=36),6500)
def kurek():
    P=[box([(-90,16,3),(126,16,3),(-90,16,-3),(126,16,-3)],r=2,z='arka'),lambda J,t:[(-30,[(4,[(add(J['pel'],(x,-10,z)),2.5) for x in(-10,10) for z in(-10,10)])]),('arka',[(4,ring((126,38,0),22))])],cable((118,46,0)),floor(-95,140)]
    f=dict(foot=(66,24,9),toe=-46,knee=(.1,1,.1));u=lambda k,y:(lambda S:M(k,hand=(S[0]+math.sqrt(KOL**2-(S[1]-y)**2-9),y,13),elbow=(0,-1,.3)))(omuz_(k)['shL'])
    K=[u(M(f,hip=(22,30),torso=22),54),u(M(f,hip=(-12,30),torso=20),54),u(M(f,hip=(-14,30),torso=-14),54),M(f,hip=(-14,30),torso=-20,hand=(-4,60,14),elbow=(-1,-.2,.3))]
    o=Anim(K,P,yaw=30,n=12);o.bag=lambda k,t:u(k,54) if t<=2/3+1e-6 else k;return o
def bisiklet():
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(12+s*17*math.cos(a),30+s*17*math.sin(a));return dict(hip=(-12,92),torso=38,head=-24,hand=(44,106.3,13),elbow=(-.2,-1,.3),foot=[(*p(1),9),(*p(-1),-9)],knee=(1,.4,0))
    pedal=lambda J,t:[('arka',[(3,[((12,26,0),1.8),(add(J['anR'],(4,-5,0)),1.8)])]),('on',[(3,[((12,26,9),1.8),(add(J['anL'],(4,-5,3)),1.8)])])]
    return don_(Anim([K(i) for i in range(9)],[box([(-22,80,7),(-22,80,-7),(-10,80,4),(-10,80,-4),(4,80,1),(4,80,-1)]),post(-10,78),lambda J,t:[('arka',[(4,ring((40,26,0),22)),(3,[((40,26,0),1.6),((44,106,0),1.6)]),(3,[((44,106,-17),1.6),((44,106,17),1.6)]),(3,[((-10,20,0),1.8),((40,26,0),1.8)])])],floor(-45,70)],yaw=26,n=16),1000)
def havabisiklet():
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(12+s*17*math.cos(a),30+s*17*math.sin(a));u=math.sin(a)
        return dict(hip=(-12,92),torso=10,hand=[(32+13*u,116,17),(32-13*u,116,-17)],elbow=(-.6,-1,.4),foot=[(*p(1),9),(*p(-1),-9)],knee=(1,.4,0))
    pedal=lambda J,t:[('arka',[(3,[((12,30,0),1.8),(add(J['anR'],(4,-5,0)),1.8)])]),('on',[(3,[((12,30,9),1.8),(add(J['anL'],(4,-5,3)),1.8)])])]
    kol=lambda J,t:[('arka',[(3,[(add(J['ha'+q],(1,6,0)),1.8),((36,44,17 if q=='L' else -17),1.8)])]) for q in 'LR']
    return don_(Anim([K(i) for i in range(9)],[pedal,kol,box([(-22,80,7),(-22,80,-7),(-10,80,4),(-10,80,-4),(4,80,1),(4,80,-1)]),post(-10,78),lambda J,t:[('arka',[(4,ring((46,34,0),30)),(3,[((-10,22,0),1.8),((46,34,0),1.8)]),(3,[((36,44,-17),1.8),((36,44,17),1.8)])])],floor(-45,85)],yaw=26,n=16),1000)
def slam():
    U=dict(hip=(0,92),foot=(0,10,14),toe=24,hand=(-2,186,8),elbow=(.5,0,.8));X=dict(hip=(-10,84),torso=20,foot=(0,AN+1,14),toe=2,hand=(58,146,9),elbow=(.1,-.5,1),knee=(1,0,.2));E=dict(hip=(-22,72),torso=54,foot=(0,AN,14),toe=0,hand=(34,52,9),elbow=(-.4,0,1),knee=(1,0,.3));G=dict(hip=(-28,52),torso=58,foot=(0,AN,14),toe=0,hand=(34,14,12),elbow=(-.4,0,1),knee=(1,0,.4));T=dict(hip=(0,88),foot=(0,AN,14),toe=0,hand=(24,112,11),elbow=(0,-1,.6))
    def top(J,t):
        h=mid(J['haL'],J['haR']);y=(34,11,0);c=h if t<.3 or t>.6 else lerp(h,y,min(1,(t-.3)/.12));return [(4,[(4,[(c,11)])])]
    return don_(Anim([U,X,E,G,T,U],[top,floor(-45,55)],yaw=40,n=20),2800)
def ayi():
    k=dict(torso=80,head=-20,elbow=(-1,0,.2),toe=50,duz=1,hip=(-20,52),knee=(1,-.6,0));f=lambda a,b,c,d,e=0,g=0:M(k,hand=[(a,5+e,15),(b,5+g,-15)],foot=[(c,14+g,9),(d,14+e,-9)])
    A,B=f(40,22,-52,-34),f(22,40,-34,-52);M1,M2=f(31,31,-43,-43,0,9),f(31,31,-43,-43,9,0);return don_(Anim([A,M1,B,M2,A],[floor(-75,60)],yaw=30,n=16),1500)
def tgu():
    """yatış, dirsek, el, köprü, bacağı geçirme, yarım diz, ayağa kalkış; sonra tersine"""
    kn=(.2,1,.1);L=(38,AN,14);R=(82,8,-14);e=(-38,5,-44)
    K=[dict(hip=(0,10),torso=-90,foot=[L,R],toe=[0,-60],knee=kn,hand=[0,(-30,6,-52)],elbow=(0,-1,.4)),
       dict(hip=(0,10),torso=-52,foot=[L,R],toe=[0,-60],knee=kn,duz=[0,1],hand=[0,(-12,5,-40)],elbow=[(0,-1,.4),(-.6,-1,.5)]),
       dict(hip=(0,10),torso=-30,foot=[L,R],toe=[0,-60],knee=kn,duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(8,28),torso=-54,lean=-8,foot=[L,R],toe=[0,-50],knee=kn,duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(2,42),torso=-24,lean=-58,lean0=-46,foot=[L,(-34,9,-14)],toe=[0,60],knee=[(.6,1,.2),(1,-.8,.1)],duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(4,49),torso=4,foot=[L,(-34,9,-11)],toe=[0,60],knee=[(1,.4,.1),(1,-.6,.1)],hand=[0,(10,44,-28)],elbow=(-.6,-1,.4)),
       dict(hip=(38,88),torso=0,foot=[L,(38,AN,-11)],toe=0,knee=(1,0,.1),hand=[0,(42,79,-24)],elbow=(-.4,-1,.4))]
    ust=lambda k:M(k,hand=[add(omuz_(k)['shL'],(0,KOL,0)),k['hand'][1]])
    K.insert(4,dict(hip=(6,38),torso=-40,lean=-32,lean0=-24,foot=[L,(26,13,-15)],toe=[0,10],knee=[(.4,1,.2),(.6,.6,-.4)],duz=[0,1],hand=[0,e],elbow=(-1,0,.3)))
    for k in K:k['hand'][0]=(0,0,0)
    K=[ust(k) for k in K];o=Anim(K+K[-2::-1],[kb('L',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.5,0,.6))),floor(-85,95)],yaw=40,n=42);o.bag=lambda k,t:ust(k);return don_(o,14000)
def landmine(diz=False):
    """çubuğun ucu sabit yayda döner"""
    k=dict(hip=(0,88),torso=6) if not diz else dict(hip=(0,50),torso=4,foot=[(-34,8,11),(28,AN,-11)],toe=[50,0],knee=(1,-.2,.1));y=0 if not diz else -38;z=5 if not diz else 14
    x0,y0=20,126+y+(2 if diz else 0);R=math.hypot(150-x0,y0-5);a0=math.degrees(math.atan2(y0-5,150-x0));a1=60 if not diz else 52
    H=lambda t:(150-R*math.cos(rad(a0+(a1-a0)*t)),5+R*math.sin(rad(a0+(a1-a0)*t)),z);G=lambda k,t:M(k,hand=[H(t),(H(t)[0],H(t)[1],-z)] if not diz else [H(t),(4,70+y,-22)],elbow=(.1,-1,.4))
    o=Anim([G(k,0),G(M(k,torso=14),1)],[lambda J,t:[('arka',[(3,[((150,5,0),1.6),(J['haL'],1.6)]),(4,ring(add(J['haL'],sub((150,5,0),J['haL']),.14),13,sub((150,5,0),J['haL'])))])],floor(-45,155)],yaw=30);o.bag=G;return o
def tershiper():
    k=dict(hip=(0,97),torso=88,head=-12,hand=(56,83,18),elbow=(-.2,-1,.4));return Anim([M(k,leg=(8,4,2,2,80)),M(k,leg=(-88,4,-90,2,-10))],[bench(13,66,85),floor(-90,80)],yaw=32)
def tibialis():
    k=dict(hip=(-22,86),torso=0,foot=(4,AN,11),arm=(0,8,4,4),knee=(1,0,.1));return Anim([M(k,toe=0),M(k,toe=-38)],[box([(-34,2,34),(-34,2,-34),(-34,160,34),(-34,160,-34)],r=1.5,z=-1500),floor(-32,50)],yaw=42)
def kaptan(duz=False):
    k=dict(hip=(0,96),torso=0,hand=(28,116,22),elbow=(-1,-1,.3));return Anim([M(k,leg=(4,4,2,2,70)),M(k,curl=12,leg=(120,5,14,3,100) if not duz else (92,4,90,2,165))],[box([(-13,88,13),(-13,88,-13),(-13,150,13),(-13,150,-13)]),lambda J,t:[(-14*s,[(4,[((-8,112,s*22),3),((26,112,s*22),3)]),(3,[((30,112,s*22),1.6),((30,122,s*22),1.6)])]) for s in(1,-1)],post(-18,150,20),post(-18,150,-20),floor(-40,50)],yaw=-42)
def egikmekik(don_=0):
    k=dict(hip=(0,60),foot=(48,30,9),knee=(.3,1,.1),toe=10)
    def K(t,c,w=0):
        J=solve(M(k,torso=t,curl=c,twist=w,arm=(0,5,4,4)));q=J['he1'];d=nrm(sub(J['he2'],J['he1']));return M(k,torso=t,curl=c,head=8,twist=w,hand=(q[0]+d[0]*2,q[1]+d[1]*2,12.5),elbow=(d[0],d[1],1.3))
    return Anim([K(-106,2),K(-62,34,don_)],[box([(10,54,13),(10,54,-13),(-66,30,13),(-66,30,-13)]),post(-30,38),post(6,48),box([(31,57,15),(31,57,-15)],r=4,z=-40),box([(56,37,15),(56,37,-15)],r=4,z=12),lambda J,t:[('arka',[(3,[((6,46,0),1.8),((44,44,0),1.8)]),(3,[((31,57,0),1.8),((31,45,0),1.8)]),(3,[((44,44,0),1.8),((56,37,0),1.8)])])],floor(-85,80)],yaw=-32)
def lsit():b=lambda J,t:[(-8*s,[(3,[((-14,22,s*22),1.6),((22,22,s*22),1.6)]),(3,[((-9,1,s*22),1.4),((-9,22,s*22),1.4)]),(3,[((17,1,s*22),1.4),((17,22,s*22),1.4)])]) for s in(1,-1)];return Anim([dict(hip=(-2,12),torso=4,hand=(4,22,22),elbow=(-1,0,.2),leg=(88,4,88,2,165)),dict(hip=(-4,33.5),torso=6,shrug=-3,hand=(4,22,22),elbow=(-1,0,.2),leg=(94,4,92,2,165))],[b,floor(-45,100)],yaw=-35)
def ejder():
    def K(t):h=(-38-46*math.sin(rad(t)),53+4*max(0,min(1,(-t-94)/60))-46*math.cos(rad(t)));return dict(hip=h,torso=t,head=(-72 if t<-120 else -88+16*max(0,min(1,(-t-90)/30)))-t,hand=(-78,44,13),elbow=(-.2,1,.6),leg=(-t,3,-t,2,75-t))
    return Anim([K(-162),K(-128),K(-94)],[bench(-90,20,42),floor(-92,100)],yaw=-32)
def boks():
    k=dict(hip=(0,85),foot=[(20,AN,12),(-20,AN+3,-12)],toe=[0,18],knee=(1,0,.1));g=(26,142,9);J=M(k,torso=6,twist=26,hand=[(66,138,4),(24,142,-9)],elbow=(0,-1,.3));G=M(k,torso=8,hand=[g,(22,142,-9)],elbow=(0,-1,.3));C=M(k,torso=10,twist=-34,hand=[(24,142,9),(66,138,-4)],elbow=(0,-1,.3))
    return don_(Anim([G,J,G,C,G],[floor(-45,60)],yaw=-35,n=16),1900)
def boyun_(yon='on'):
    """elle dirence karşı boyun: baş oynamaz, kas kasılır"""
    A=dict(hip=(0,89));J=solve(M(A,arm=(0,5,4,4)));h=J['he1'];r=(2,8,4,6)
    if yon=='on':B=M(A,hand=[(h[0]+15,h[1]+6,5),(h[0]+15,h[1]+6,-5)],elbow=(.5,-1,.7))
    if yon=='arka':B=M(A,hand=[(h[0]-14,h[1]+3,5),(h[0]-14,h[1]+3,-5)],elbow=(.4,.1,1))
    if yon=='yan':B=M(A,hand=[(h[0],h[1]+6,14),(6,78,-24)],elbow=(.2,-.3,1))
    return Anim([B],[floor()],yaw=-45 if yon!='arka' else 45)
# ---- esneme ----
def esne(*k,yaw=35,P=None,n=8,pitch=None,bag=None):o=Anim(list(k),P if P is not None else [floor(-60,60)],yaw=yaw,n=n,pitch=pitch);o.bag=bag;return o
def duvar_(x,w=40,h=175):return box([(x,2,w),(x,2,-w),(x,h,w),(x,h,-w)],r=1.5,z=-1500)
def bilekcek(avuc):
    """sol kol önde uzanır, sağ el parmakları aşağı ve gövdeye doğru çeker. avuc: 80 (yukarı bakar, içi esner), -80 (yere bakar, üstü esner)"""
    k=dict(hip=(0,89),twist=-20,head=6,arm=[(84,-10,86,-12),(0,0,0,0)],duz=[0,1],avuc=(0,0,0),parmak=(0,.12,-1),elyon=(-1,0,0),elbow=(-.2,-1,.5));L=lambda w:M(k,wrist=[w,0]);J=solve(M(L(-74),hand=[None,(30,110,-10)]));d=nrm(sub(J['haL'],J['wrL']));p=add(add(J['wrL'],d,11),(3.6,0,-9))
    o=esne(M(L(-12),hand=[None,(34,112,-12)]),M(L(-74),hand=[None,p]),yaw=-50);o.el={'L':avuc,'R':'gevsek'};return o
def esneme(ad):
    std=dict(hip=(0,89));r=(2,8,4,6);F=floor
    if ad=='gogus':
        k=dict(hip=(0,88),foot=[(-8,AN,9),(18,AN,-9)]);D1=[(20,88,150,40),r];p=box([(9,2,44),(9,170,44),(17,2,44),(17,170,44)],r=2,z='arka');A=M(k,arm=[(4,86,176,4),r]);J=solve(A);B=M(k,hip=(6,88),twist=28);S=solve(M(B,arm=r));return esne(A,M(B,hand=[J['haL'],S['haR']],elbow=[nrm(sub(J['elL'],S['shL'])),(-1,0,.2)]),yaw=-55,P=[p,F()])
    if ad=='capraz':
        return esne(M(std,arm=[(88,4,88,2),r]),M(std,arm=[(84,-38,84,-46),(62,-4,150,-38)]),yaw=-40)
    if ad=='triceps':
        def K(y,p):A=M(std,hand=[(-15,y,-2),(9,79,-24)],elbow=[p,(-1,0,-.2)]);e=solve(A)['elL'];return M(A,hand=[A['hand'][0],(e[0]-4,e[1]+1,e[2]-5)],elbow=[p,(-1,.7,-.3)])
        return esne(K(140,(.5,1,.7)),K(130,(-.1,1,.1)),yaw=135)
    if ad=='yan':
        return esne(M(std,arm=[(4,168,4,176),r]),M(std,lean=-26,arm=[(6,196,6,210),(2,8,4,6)]),yaw=-80)
    if ad=='cocuk':
        return esne(dict(hip=(-14,48),torso=84,duz=1,hand=(36,5,16),leg=(0,6,-90,2,-10),elbow=(-1,0,.2)),dict(hip=(-46,24),torso=80,curl=16,head=8,duz=1,hand=(58,5,15),elbow=(0,0,1),leg=(62,14,-90,-4,-20)),yaw=32,P=[F(-80,85)],bag=basma)
    if ad=='kobra':
        return esne(dict(hip=(0,13),torso=90,head=-14,duz=1,hand=(34,5,24),elbow=(-1,.7,.3),leg=(-82,4,-88,3,-20)),dict(hip=(0,11),torso=66,curl=-34,head=-8,duz=1,hand=(34,5,20),elbow=(-1,.1,.3),leg=(-85,4,-88,3,-20)),yaw=-30,P=[F(-95,75)])
    if ad=='onbacak':
        k=dict(hip=(0,89.6),torso=2);return esne(M(k,leg=[(0,3,0,2,90),(0,3,0,2,90)],arm=[r,r]),M(k,leg=[(-6,2,-160,2,-70),(0,3,0,2,90)],hand=[(-23,62,14),(8,78,-24)],elbow=(-1,0,.2)),yaw=42)
    if ad=='kalcabukucu':
        k=dict(foot=[(-52,8,9),(30,AN,-9)],toe=[80,0],knee=(1,-.4,.05),hand=[(20,56,-6),(26,56,-12)],elbow=(-.2,-.4,1));k=dict(foot=[(-54,8,9),(30,AN,-9)],toe=[80,0],knee=(1,-.5,.05),arm=[(20,10,60,-30),(20,10,60,-30)]);return esne(M(k,hip=(-10,49)),M(k,hip=(8,44),torso=-6),yaw=35,P=[F(-80,55)])
    if ad=='uzan':
        return esne(std,dict(hip=(-14,88),torso=113,curl=24,head=20,arm=(-4,4,-2,2),knee=(1,0,.1)),yaw=38)
    if ad=='oturuzan':
        k=dict(hip=(0,10),foot=(82,9,9),knee=(0,1,.1),toe=-80);return esne(M(k,torso=0,arm=(50,8,70,2)),M(k,torso=36,curl=26,head=10,hand=(74,22,10),elbow=(0,-.6,1)),yaw=32,P=[F(-35,105)])
    if ad=='kelebek':
        k=dict(hip=(0,10),foot=(30,7,3),tout=0,hand=(32,10,4));return esne(M(k,torso=2,knee=(.1,1,1),elbow=(-.2,-.4,1)),M(k,torso=26,curl=8,knee=(.1,.12,1),elbow=(-.1,-.1,1)),yaw=-52,P=[F(-35,55,60)])
    if ad=='dort4':
        k=dict(hip=(0,10),torso=-90,head=6);A=M(k,foot=[(40,AN,9),(24,38,14)],knee=[(.2,1,.1),(.4,1,-1)],hand=(2,38,17),elbow=(-.2,-.2,1));B=M(k,leg=[(148,4,66,3,150),(140,52,60,-78,150)],hand=[(19,42,19),(19,42,1)],elbow=(0,-.4,1));o=esne(A,B,yaw=35,P=[F(-85,60)])
        def bilek4(k,t):  # sağ bilek hep sol dizin hemen üstünde
            J=solve(k);u=nrm(sub(J['hiL'],J['knL']));n=nrm(sub(J['anL'],J['knL']));n=nrm(sub(tuple(-x for x in n),tuple(x*-dot(n,u) for x in u)));p=add(add(J['knL'],u,9),n,10);return M(k,foot=[k['foot'][0] if isinstance(k['foot'],list) else k['foot'],(p[0],p[1],p[2]+3)],knee=[pr(1,k['knee']),(.3,.5,1.6)],toe=[0,-60])
        o.bag=bilek4;return o
    if ad=='guvercin':
        k=dict(leg=[(80,34,24,-86,100),(-88,3,-90,2,-10)]);return esne(M(k,hip=(0,16),torso=8,duz=0,hand=(27,33,15),elbow=(-1,0,.4)),M(k,hip=(0,14),torso=64,curl=14,head=8,duz=1,hand=(66,5,16),elbow=(0,.1,1)),yaw=30,P=[F(-95,75)])
    if ad in('baldir','soleus'):
        b=ad=='soleus';k=dict(foot=[(-48 if not b else -26,AN,9),(4,AN,-9)],tout=0,duz=1,avuc=(-.8,-3,0),parmak=(0,1,.1),elyon=(1,0,0),hand=(46,124,17),elbow=(-.3,-1,.4),knee=(1,0,.05));return esne(M(k,hip=(-20 if not b else -14,84 if not b else 84),torso=6),M(k,hip=(-4 if not b else -4,80 if not b else 72),torso=18 if not b else 8),yaw=35,P=[box([(50,2,40),(50,2,-40),(50,165,40),(50,165,-40)],r=1.5,z='arka'),F(-65,48)])
    if ad=='beldon':
        k=dict(torso=-90,arm=(4,88,4,88));return esne(M(k,hip=(0,10),hipaxis=(0,0,1),leg=(172,4,86,2,160)),M(k,hip=(0,15),hipaxis=(0,-.8,.6),leg=[(92,78,90,6,150),(96,-74,88,-6,150)]),yaw=-24,pitch=48,P=[F(-75,60,75)])
    if ad=='dizgogus':
        k=dict(hip=(0,10),torso=-90);A=M(k,leg=(150,4,30,2,120),hand=(6,40,24),elbow=(-.2,-.2,1));B=M(k,leg=(212,8,56,3,140));J=solve(B);p=lerp(J['knL'],J['anL'],.3);u=nrm(sub(J['anL'],J['knL']));n=(-u[1],u[0]);n=n if n[1]>0 else (-n[0],-n[1])
        return esne(A,M(B,hand=(p[0]+n[0]*8.5,p[1]+n[1]*8.5,p[2]+7),elbow=(.3,-.2,1),duz=1,avuc=(0,0,0),parmak=(-.1*n[1],.1*n[0],-1),elyon=(-n[0],-n[1],0)),yaw=35,P=[F(-85,60)])
    if ad=='boyunyan':
        return esne(M(std,arm=[r,r]),M(std,headlean=-20,hand=[(4,79,24),(26,140,-58)],elbow=[(-1,0,.2),(-.7,-.6,-.6)]),M(std,headlean=-40,hand=[(4,79,24),(2,164,-2)],elbow=[(-1,0,.2),(0,.2,1)]),yaw=-80)
    if ad=='bilek':
        return bilekcek(80)
    if ad=='derin':
        k=dict(foot=(0,AN,20),tout=24,knee=(1,0,1));return esne(M(k,hip=(0,87),arm=(40,6,110,-20)),M(k,hip=(-20,32),torso=26,head=-8,hand=(26,58,2),elbow=(0,-.4,1)),yaw=-45)
    if ad=='dunya':
        k=dict(foot=[(36,AN,23),(-90,14.5,-8)],toe=[0,62],knee=[(1,0,.35),(1,-.1,.1)]);return esne(M(k,hip=(-14,40),torso=62,head=-14,duz=[1,1],hand=[(40,5,-2),(38,5,-20)],elbow=(-1,0,.2)),M(k,hip=(-14,40.5),torso=54,twist=-26,duz=[0,1],hand=[(40,66,66),(38,5,-20)],elbow=(-1,0,.2)),M(k,hip=(-14,41),torso=47,twist=-58,duz=[0,1],hand=[(36,141,2),(38,5,-20)],elbow=(-1,0,.2)),yaw=-28,P=[F(-95,75)])
    if ad=='torasik':
        k=dict(hip=(-14,48),torso=84,leg=(0,3,-90,2,-10));J=solve(M(k,arm=(0,5,4,4)));h=J['he1'];return esne(M(k,torso=78,twist=20,duz=[0,1],hand=[(h[0],h[1]+2,10),(34,5,-16)],elbow=[(-.2,-1,.4),(-1,0,-.2)]),M(k,torso=64,twist=-62,duz=[0,1],hand=[(h[0]-4,h[1]+9,7),(34,5,-16)],elbow=[(-.3,1,.25),(-1,0,-.2)]),yaw=-30,P=[F(-75,60)])
    if ad=='kopek':
        return esne(dict(hip=(-14,48),torso=84,duz=1,hand=(40,5,17),elbow=(-1,0,.2),foot=(-58,12,9),toe=60,knee=(1,-1,0)),dict(hip=(-12,82),torso=130,head=6,duz=1,hand=(46,5,17),elbow=(0,0,1),foot=(-52,8,9),toe=14,knee=(1,0,.1)),yaw=30,P=[F(-75,75)])
    if ad=='gecirme':
        return esne(M(std,arm=(20,34,20,34)),M(std,arm=(180,34,180,34)),M(std,arm=(322,36,322,36)),yaw=-45,P=[lambda J,t:[(('on' if t<.5 else 'arka'),[(3,[(add(J['haL'],(0,0,10)),1.1),(add(J['haR'],(0,0,-10)),1.1)])])],F()],n=12)
    if ad=='sallama':
        k=dict(hip=(0,89.6),hand=[(4,79,24),(30,110,-36)],elbow=(-.4,-1,.4));return esne(M(k,torso=8,leg=[(-34,3,-46,2,40),(0,3,0,2,90)]),M(k,torso=2,leg=[(12,3,-12,2,85),(0,3,0,2,90)]),M(k,torso=-4,leg=[(62,3,54,2,140),(0,3,0,2,90)]),yaw=30,P=[post(30,150,-40),F()])
    if ad=='kolcevir':
        return don_(esne(*[M(std,arm=(a,w,a,w)) for a,w in[(30*i,60) for i in range(13)]],yaw=-35,n=24),1800)
    raise KeyError(ad)
