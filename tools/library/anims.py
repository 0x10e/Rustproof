"""Hareket kalıpları. Her işlev bir Anim döndürür; duruşlar body.solve ile çözülür."""
from parca import *
FL=(0,AN,11);SEAT=dict(foot=(40,AN,13),knee=(.3,1,.2))
neu=lambda J,q,t:cross((0,0,1),nrm(sub(J['ha'+q],J['el'+q])))
fw=(1,0,0)
def M(*a,**k):
    o={}
    for x in a:o.update(x)
    o.update(k);return o
def grip(p,**k):
    """yük: bar, ez, db, notr (nötr tutuş dambıl), kb, plate, none"""
    return {'bar':lambda:[bar(**k)],'kisa':lambda:[bar(r=11,L=34)],'ez':lambda:[bar(r=12,L=36,ez=1)],'db':lambda:[db()],'notr':lambda:[db(neu)],'none':lambda:[],'plaka':lambda:[plate()],'kb':lambda:[kb()],'top':lambda:[ball(r=11)]}[p]()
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
def adim(k,t=0,g=0):
    """açıyla yazılmış yürüyüşü yere bastırır: önce topuk değer, sonra taban, en son parmak kökü kalkar; g yolun eğimi"""
    J=solve(k);h=k['hip'];s=math.tan(rad(g));e=88-1.7*(1+math.cos(4*math.pi*t));F=[];T=[];P=[]
    for q,o in(('L',0),('R',.5)):
        p,H=J['an'+q],J['hi'+q];v=sub(J['to'+q],J['hl'+q]);a=-math.degrees(math.atan2(v[1],v[0]));c=topuky(a) if a<0 else 13.5*math.sin(rad(a))+6*math.cos(rad(a));u=(t-o+.5)%1-.5
        w=1 if u>=0 else max(0,1+u/.07,1-(u+.5)/.07);y=max(c+(3.5*math.sin(-2*math.pi*u) if u<0 else 0),p[1]+e-h[1]);y+=(c-y)*w;x=math.sqrt(max(0,82.6**2-(H[1]+e-h[1]-y)**2-(H[2]-p[2])**2));x=H[0]+max(-x,min(x,p[0]-H[0]))
        F.append((x,y+x*s,p[2]));T.append(a-g);kv=sub(J['kn'+q],mid(H,p));P.append((kv[0]+.6,kv[1],.02))
    return M({x:y for x,y in k.items() if x!='leg'},hip=(h[0],e,*h[2:]),foot=F,toe=T,knee=P)
def ucta(xT,h,p):
    """parmak kökü (xT, h) noktasında basılı, topuk p derece kalkık (eksi: inik) -> bileğin yeri"""
    p=rad(p);return (xT-13.5*math.cos(p)-6*math.sin(p),h+13.5*math.sin(p)+6*math.cos(p))
KOL=58.85
def topuk(t,xT,h=6.6,a=-20,b=44):
    """topuk iner, kalkar; parmak kökü yerinden oynamaz -> bilek, ayağın eğimi"""
    p=a+(b-a)*t;return ucta(xT,h,p),p
def topuky(a):
    """topuk yerdeyken bileğin yüksekliği (a: ayağın eğimi, eksi: parmak yukarı)"""
    T=(5.2,5.6,6.2,6.5,6.7,6.8,6.7,6.5,6.3,6,6,6);x=(a+90)/10;i=int(x);return T[i]+(T[i+1]-T[i])*(x-i)
def aci(v,s=1):
    """yön -> D açıları"""
    return math.degrees(math.atan2(v[0],-v[1])),math.degrees(math.asin(max(-1,min(1,s*v[2]))))
def kolaci(J):
    """çözülmüş kolları açıya çevirir"""
    return [(*aci(nrm(sub(J['el'+q],J['sh'+q])),s),*aci(nrm(sub(J['ha'+q],J['el'+q])),s)) for q,s in(('L',1),('R',-1))]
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
            if min(A[1],B[1])<=y<=max(A[1],B[1])+3:t=min(1,(y-A[1])/((B[1]-A[1]) or 1));e=min(1.5,math.dist(A[:2],B[:2])/max(.1,abs(B[1]-A[1])));o.append(A[0]+(B[0]-A[0])*t+(ra+(rb-ra)*t)*e)
    if y>70:o.append(J['pel'][0]+10.5)
    return max(o or [0])
def sarkan(k,x=None):
    """yük düz kollardan sarkar, bar bacağın önünden kayar; x verilirse hat sabit"""
    z=k['hand'][2];J=omuz_(k);X=x if x is not None else k['hand'][0]
    for _ in range(4):
        y=kolboyu(k,X,z)
        if x is None:X=bacakon(J,y)+2.8
    return M(k,hand=(X,y,z),elbow=(-1,0,.1))
def onraf(k,z=27):
    """ön omuz rafı: bar ön omuzda durur, dirsekler öne ve yukarı bakar, bilek geriye bükülür, avuç yukarı"""
    J=omuz_(k);u=nrm(sub(J['nek'],J['wai']));f=nrm((u[1],-u[0],0));b=add(add(mid(J['shL'],J['shR']),f,RAF[0]),u,RAF[1]);d=nrm(add(tuple(-x for x in f),u,-.26));w=add(b,d,-HD);return M(k,hand=(w[0],w[1],z+1),avuc=(0,0,0),duz=1,parmak=(d[0],d[1],-.12),elyon=add(u,f,-.26),elbow=(f[0]-.05*u[0],f[1]-.05*u[1],-.12))
RAF=(8.3,6.4)   # barın omuz ekleminden öne ve yukarı uzaklığı
def yerkol(k,ac=14,boy=50.4):
    """sırtüstü yatışta kollar yerde, avuçlar aşağı. ac: gövdeden açılma (0 yanda, 90 tam yana)"""
    k={a:b for a,b in k.items() if a not in('arm','hand')};S=omuz_(k)['shL'];r=math.sqrt(boy**2-(S[1]-3.4)**2);c,s=math.cos(rad(ac)),math.sin(rad(ac));return M(k,hand=(S[0]+r*c+2,5.1,S[2]+r*s),duz=1,parmak=(c,0,s),elbow=(-s,-.5,c))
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
    if p=='plaka':a,b=(9,-1,22,-17),(12,-1,146,-17)
    if p=='rope':a,b=(15,1,34,-10),(13,2,146,-5)   # halat uylukların önünden geçer
    if pos=='otur':k=M(SEAT,hip=(0,51));pr_=[bench(-14,20),floor()];a,b=((2,15,8,17),(12,12,148,8)) if p in('db','notr') else (a,b)
    if pos=='egik':k=M(SEAT,hip=(0,51),torso=-38);a,b=(-6,6,-2,4),(4,6,138,4);pr_=[bench(-12,20,back=(62,52)),floor()]
    if pos=='scott':k=M(SEAT,hip=(-8,51),torso=16);a,b=(52,3,48,2),(52,3,158,2);pr_=[bench(-22,10),box([(13,81,25),(13,81,-25),(39,60.5,25),(39,60.5,-25)]),post(26,68),floor()]
    if pos=='orumcek':k=dict(hip=(-30,74),torso=48,foot=(-50,AN,12),toe=34);a,b=(0,3,4,2),(0,3,140,2);pr_=[box([(-14,72,13),(-14,72,-13),(16,102,13),(16,102,-13)]),post(0,84),floor(-60,45)]
    if pos=='kons':k=M(SEAT,hip=(-6,51),torso=42,foot=(28,AN,24),knee=(.4,1,.5));a,b=(12,4,6,-2),(16,4,138,-14);pr_=[bench(-22,14),floor()]
    if pos=='yat':k=dict(hip=(0,8),torso=-90,foot=(80,6,8),toe=-70,knee=(0,1,0));a,b=(90,5,117,3),(90,5,230,4);pr_=[floor(-80,95)]
    A,B=M(k,arm=a),M(k,arm=b)
    if drag:J=solve(A);x=J['haL'][0]+2.6;A,B=[M(k,hand=(x,y,21),elbow=(-1,-.12,.12)) for y in(J['haL'][1]+.4,110)]   # bar gövdenin önünde dümdüz yükselir
    if side=='alt':A,B=M(k,arm=[a,b]),M(k,arm=[b,a])
    if side=='tek':
        rest=(60,20,-20,-40) if pos=='kons' else (4,8,10,6);A,B=M(k,arm=[a,rest]),M(k,arm=[b,rest])
    q=[]
    if p in('cable','rope'):q=[cable((70,6,0) if pos!='yat' else (150,27,0),grip=9) if p=='cable' else halatuc((70,6,0))]
    elif p=='cable1':q=[cable((70,6,17),to='L')]
    elif p=='band':q=[cable([(0,2,8),(0,2,-8)],to='LR')]
    elif side=='tek' and p in('db','notr'):q=[db(neu if p=='notr' else None,side='L')]
    elif p=='plaka':
        
        def pl(J,t):h=mid(J['haL'],J['haR']);d=nrm(sub(h,mid(J['elL'],J['elR'])));n=nrm(cross(EN,d));c=add(h,d,11.5);return [(12,[silindir(add(c,n,-1.1),add(c,n,1.1),12.5)])]
        return Anim([A,B],[pl]+pr_,yaw=yaw)
    else:q=grip(p) if not(p=='ez' and rev) else [bar(r=12,L=36,ez=-1)]
    return Anim([A,B],q+pr_,yaw=yaw)
def zottman():
    a=curl();A,B=a.keys;w=lambda t:0 if t<.25 else (t-.25)*4 if t<.5 else 1 if t<.75 else 1+(t-.75)*4
    return don_(Anim([A,B,B,A,A],[db(lambda J,q,t:((-1 if q=='L' else 1)*math.sin(math.pi*w(t)),0,math.cos(math.pi*w(t)))),floor()],yaw=48,n=24),5200)
def bayes():
    k=dict(hip=(4,88),torso=4,foot=[(-14,AN,9),(20,AN,-9)],knee=(1,0,.1));r=(4,8,8,6);return Anim([M(k,arm=[(-34,6,-30,4),r]),M(k,arm=[(-22,6,118,4),r])],[cable((-78,8,14),to='L'),floor(-85,45)],yaw=40)
def hicurl():return Anim([dict(arm=(0,92,0,96)),dict(arm=(4,92,4,232))],[cable([(0,170,120),(0,170,-120)],to='LR'),floor()],yaw=-80)
def uylukta(k):
    """oturuşta ön kollar uylukların üstünde yatar, bilekler dizden taşar; gövde omuz dirseğe yetişecek kadar eğilir"""
    J=solve(M(k,arm=(0,5,4,4)));u=nrm(sub(J['knL'],J['hiL']));n=nrm(cross((0,0,1),u));W=add(add(J['knL'],u,4),n,10.4);E=add(add(J['knL'],u,-20),n,11.8);a,b=20,60
    for _ in range(24):
        m=(a+b)/2;S=omuz_(M(k,torso=m))['shL']
        if math.dist(S,E)>UA:a=m
        else:b=m
    return M(k,torso=m,arm=(*aci(nrm(sub(E,S))),*aci(nrm(sub(W,E)))))
def bilek(ters=0):
    k=uylukta(M(SEAT,hip=(-8,51),head=8));return Anim([M(k,wrist=-50),M(k,wrist=48)],[bar(r=9,L=26),bench(-24,10),floor()],yaw=38)
def caprazcurl():
    k=dict(hip=(0,89));r=(2,6,6,4);return Anim([M(k,arm=[(2,6,6,2),r]),M(k,arm=[(16,2,140,-34),r])],[db(neu),floor()],yaw=48)
# ---- omuz ----
def press(p='bar',pos='ayak',w=24,back=False,arnold=False,one=False,yaw=48):
    y=0 if pos=='ayak' else -38;k=dict(hip=(0,89)) if pos=='ayak' else M(SEAT,hip=(0,51));P=[floor()]
    if pos!='ayak':P=[bench(-12,20,back=(60,86)),floor()]
    if pos=='diz':k=dict(hip=(0,47),foot=[(28,AN,11),(-34,8,-11)],knee=(1,-.2,.1),toe=[0,55]);y=-42;P=[floor()]
    a=(-7 if back else 13,136+y,w+9 if back else w);b=(-2,194+y,w+6 if back else w-3);el=(.25,-1,.45) if not back else (-.12,-1,1.1)
    if p in('db','notr','kb1'):a=(3,144+y,31);b=(0,195+y,15);el=(.1,-1,.5)
    if p=='smith':a=(11,136+y,w);b=(11,192+y,w-3)
    if arnold:a=(26,136+y,10);el=(.6,-1,.1)
    A,B=M(k,hand=a,elbow=el),M(k,hand=b,elbow=(.2,-.6,.7));ara=[M(k,hand=(-15,160+y,w+8),elbow=(-.1,-1,1),head=12)] if back else []
    if back:A['head'],B['head']=14,6
    if one:
        r=(4,79+y,-25);A,B=M(k,hand=[a,r],elbow=(0,-1,.4)),M(k,hand=[(b[0],b[1],17),r],elbow=(0,-1,.5))
    q=[db(lambda J,q_,t:((-1 if q_=='L' else 1)*math.sin(math.pi*t)*.95,0,math.cos(math.pi*t)))] if arnold else [db(neu if p=='notr' else None,side='L' if one else 'LR')] if p in('db','notr') else [kb('L',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.75,0,.55 if q=='L' else -.55)))] if p=='kb1' else grip(p) if p!='smith' else [bar(L=60),rail(11)]
    return Anim([A,*ara,B],q+P,yaw=yaw)
def pushpress(p='bar'):
    """diz kırılır, bacak iter; kollar ancak bacak uzadıktan sonra çalışır"""
    raf=onraf if p=='bar' else dbraf;f=dict(foot=(0,AN,12));K=[raf(M(f,hip=(0,89))),raf(M(f,hip=(-4,78),torso=1,knee=(1,0,.3))),raf(M(f,hip=(0,95),foot=(0,13,12),toe=34))]
    a=dict(hip=(0,93),foot=(0,11,12),toe=24);K.append(itis(a,22)[1] if p=='bar' else M(a,hand=(12,166,24),elbow=(.3,-1,.5)));K.append(M(f,hip=(0,89),hand=(0,194,22) if p=='bar' else (0,194,16),elbow=(.2,-.6,.7)))
    return Anim(K,[bar() if p=='bar' else db(neu),floor()],yaw=48,n=16)
def dbraf(k):
    """dambıllar ön omuzda, dirsekler önde"""
    S=omuz_(k)['shL'];return M(k,hand=(S[0]+8,S[1]+8,20),elbow=(.6,-1,.3))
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
    else:q=grip(p)
    return Anim([A,B],q+P,yaw=yaw)
def upright(p='bar',yaw=55):
    q=[cable((64,4,0))] if p=='cable' else [cable([(0,2,8),(0,2,-8)],to='LR')] if p=='band' else grip(p) if p!='smith' else [bar(L=60),rail(14)]
    return Anim([dict(hip=(0,89),hand=(13,78,15),elbow=(-.2,0,1)),dict(hip=(0,89),hand=(15,122,14),elbow=(0,.5,1))],q+[floor()],yaw=yaw)
def shrug(p='bar',yaw=50):
    q=[cable((64,4,0))] if p=='cable' else [db(neu)] if p=='db' else grip(p) if p!='smith' else [bar(L=60),rail(12)]
    a=(10,5,12,4) if p not in('db','notr') else (2,11,4,8);return Anim([dict(arm=a,shrug=-1),dict(arm=a,shrug=9)],q+[floor()],yaw=yaw)
def rear(p='db',pos='egil',one=False,yaw=66,bant=False):
    a,b=(2,6,2,3),(2,84,2,76)
    if pos=='egil':k=dict(hip=(-20,82),torso=72,head=-20,knee=(1,0,.1));P=[floor(-50,55)]
    if pos=='yuzustu':k=dict(hip=(-20,58),torso=88,foot=(-99,40,10),knee=(0,-1,0),toe=60);P=[bench(-19,38,46),floor(-80,60)]
    if pos=='otur':a=(2,12,2,8);k=M(SEAT,hip=(0,51),torso=66,foot=(34,AN,9));P=[bench(-20,16),floor()]
    if pos=='bant':k=dict(hip=(0,89));a,b=(88,4,88,2),(88,82,88,78);P=[floor()];yaw=-15
    if pos=='yuz':k=dict(hip=(0,89),torso=-4);a,b=(88,4,88,-6),(94,82,152,-32);P=[floor()];yaw=48
    A,B=M(k,arm=a),M(k,arm=b)
    if one:A,B=M(k,arm=[a,(2,6,2,3)]),M(k,arm=[b,(2,6,2,3)])
    q={'db':lambda:[db((1,0,0),side='L' if one else 'LR')],'cable':lambda:[cable([(6,20,-70),(6,20,70)],to='LR')],'band':lambda:[(lambda J,t:[(2,[(3,[(p,.7) for p in(J['haL'],*[(max(mid(J['haL'],J['haR'])[0],J['nek'][0]+17),J['haL'][1],z) for z in((15,-15) if mid(J['haL'],J['haR'])[0]<J['nek'][0]+34 else ())],J['haR'])])])])],'face':lambda:[halatuc((110,136,0),30)]}[p]()
    return Anim([A,B],q+P+([direk(112,0,165),floor(-45,130)] if bant else []),yaw=yaw)
def rotasyon(ic=False,bant=False):
    k=dict(hip=(0,89));a,b=(2,4,88,-38),(2,4,88,56)
    K=[M(k,arm=[a,(2,8,4,6)]),M(k,arm=[b,(2,8,4,6)])];return Anim(K[::-1] if ic else K,[cable((6,108,90 if ic else -80),to='L'),*([direk(6,92 if ic else -82,140)] if bant else []),floor()],yaw=62)
def kuban():return Anim([dict(arm=(4,12,4,9)),dict(arm=(4,86,4,4)),dict(arm=(4,88,176,4)),dict(arm=(4,168,178,4))],[db(),floor()],yaw=66)
# ---- göğüs ----
def tersehpa(ac):
    """ters eğimli sehpa: eğik minder, ayaklı çerçeve, diz altında ve ayak sırtında rulo"""
    t=rad(ac-90);u=(math.sin(t),math.cos(t),0);b=(-math.cos(t),math.sin(t),0);p=lambda a,c:add(add((0,60,0),u,a),b,c);J=solve(M(TERSBACAK,torso=ac-90,arm=(0,5,4,4)));d=nrm(sub(J['knL'],J['hiL']));e=nrm(sub(J['anL'],J['knL']))
    k=add(add(J['knL'],d,-13),(d[1],-d[0],0),12);a=add(add(J['anL'],e,-4.6),(-e[1],e[0],0),8.6);k,a=(k[0],k[1],0),(a[0],a[1],0);m,n=p(1,13.6),p(56,13.6)
    return [sb(yas(p(33,9),u,EN,39,13,2.8),tup(p(-3,13.6),p(66,13.6),2.2),tup((m[0],3,0),m,2.4),tup((n[0],3,0),n,2.4),tup((n[0]-6,2.6,0),(m[0]+22,2.6,0),2.4),*[tup((x,2.6,-20),(x,2.6,20),2.2) for x in(n[0],m[0]+18)],tup(m,(k[0],k[1]-1,0),2),tup((m[0]+2,20,0),(k[0]-3,k[1]-6,0),1.8),merdane(k,-20,20,4.4),tup(k,a,1.8),merdane(a,-20,20,4))]
TERSBACAK=dict(hip=(0,60),foot=(48,30,9),toe=10,knee=(.3,1,.1))
def yatpoz(ac):
    """sırtlık açısı: 0 düz, + eğimli, - ters eğimli"""
    if ac>=0:return dict(hip=(0,52),torso=-(90-ac),foot=(44,AN,20),knee=(.2,1,.25)),[bench(-70 if ac==0 else -6,14,43,back=(72,ac) if ac else None),floor(-85,65)]
    return M(TERSBACAK,torso=ac-90),[*tersehpa(ac),floor(-85,75)]
def altlastik(S):
    """sehpanın altından geçen lastik"""
    s=mid(S['shL'],S['shR']);u=nrm(sub(s,mid(S['hiL'],S['hiR'])));f=(u[1],-u[0],0);x,y,_=add(add(s,f,-14.5),u,3)
    def f(J,t):
        a,b=(x,y,15.5),(x,y,-15.5);return [('arka',[(3,[(J['haL'],.7),(a,.7)]),(3,[(a,.7),(b,.7)]),(3,[(b,.7),(J['haR'],.7)])])]
    return f
def bench_(p='bar',ac=0,w=31,one=False,yaw=38,boyun=False,ters=False):
    k,P=yatpoz(ac);J=solve(k);t=rad(k['torso']);u=(math.sin(t),math.cos(t));f=(math.cos(t),-math.sin(t));S=mid(J['shL'],J['shR']);e=44 if boyun else 35 if ac>=0 else 33
    lo=(u[0]*e+f[0]*15+k['hip'][0],k['hip'][1]+u[1]*e+f[1]*15);hi=(S[0]+(2 if ac<=0 else 3),S[1]+56)
    wl,wh=(w,w-1) if p not in('db','notr') else (33,15);el=(-u[0]*.8,-1,.75) if w>18 else (-u[0]*1.6,-1,.15)
    if p=='notr':el=(-u[0]*2,-1,.3);wl=24
    if ters:el=(-u[0]*1.8,-1,.05)   # ters tutuşta dirsekler gövdeye yakın
    A,B=M(k,hand=(*lo,wl),elbow=el),M(k,hand=(*hi,wh),elbow=el)
    if p=='smith':hi=(lo[0],hi[1]);A,B=M(k,hand=(*lo,wl),elbow=el),M(k,hand=(*hi,wh),elbow=el)
    if one:r=(k['hip'][0]+u[0]*17+f[0]*15,k['hip'][1]+u[1]*17+f[1]*15,-7);A,B=M(k,hand=[(*lo,wl),r],elbow=el),M(k,hand=[(*hi,16),r],elbow=el)
    q=[bar(r=17,L=60),rail(lo[0])] if p=='smith' else [db(neu if p=='notr' else None,side='L' if one else 'LR')] if p in('db','notr') else [cable([(-10,0,70),(-10,0,-70)],to='LR')] if p=='cable' else [altlastik(J)] if p=='band' else [bar(r=17)]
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
    return Anim([dict(hip=(0,88),torso=14,foot=[(22,AN,9),(-22,AN,-9)],arm=a),dict(hip=(0,88),torso=14,foot=[(22,AN,9),(-22,AN,-9)],arm=b)],[cable([(-26,y,105),(-26,y,-105)],to='LR'),*([direk(-26,z,150) for z in(107,-107)] if yer=='bant' else []),floor()],yaw=yaw)
def govde(th,yh=5,ayak=(-78,14.5)):
    """topuktan omuza düz gövde: ayak parmağı sabit, kalça ve omuz aynı doğruda"""
    L=83;t=rad(th);p=66+th*.5 if th<20 else 76-1.2*(th-20)
    if th>=20:a,b=ucta(0,0,76),ucta(0,0,p);ayak=(ayak[0]+b[0]-a[0],ayak[1]+b[1]-a[1])   # gövde dikleştikçe topuk iner, parmak kökü yerinde kalır
    return dict(hip=(ayak[0]+L*math.cos(t),ayak[1]+L*math.sin(t)),torso=90-th,foot=(ayak[0],ayak[1],7),knee=(0,-1,0),toe=p,tout=0)
def pushup(w=25,el='ac',yuk=0,el_y=0,diz=False,ball_=False,yaw=26,one=False,alt=27,ust=None):
    """yuk: ayak yüksekliği, el_y: el yüksekliği"""
    ay=(-78,(10 if ball_ else 14.5)+yuk);J0=None
    def th(sy):  # omuz yüksekliği -> gövde açısı
        return math.degrees(math.asin(max(-.6,min(.95,(sy-ay[1])/(83+46)))))
    if diz:
        def G(sy):
            t=math.degrees(math.asin((sy-5.4)/(42+46)));h=(-42+42*math.cos(rad(t)),5.4+42*math.sin(rad(t)));return dict(hip=h,torso=90-t,leg=(t-90,3,-90-40,3,-40))
    else:G=lambda sy:govde(th(sy),ayak=ay)
    u,v=el_y+40,el_y+90
    for _ in range(24):
        m=(u+v)/2
        if omuz_(G(m))['shL'][1]>el_y+3.3+math.sqrt(50.9**2-(w-18)**2-4):v=m
        else:u=m
    hi,lo=G(m),G(el_y+alt);S=solve(hi);hx=S['shL'][0]+(2 if el!='pike' else 0);ho=(hx+2,el_y+5,w);po={'ac':(-.9,.3,.9),'dar':(-1,.2,.15)}[el]
    A,B=M(hi,hand=ho,elbow=po,duz=1),M(lo,hand=ho,elbow=po,duz=1);P=[floor(-95,75)]
    if yuk:P.insert(0,bigball(-74,yuk-19) if ball_ else box([(-98,yuk-1,16),(-98,yuk-1,-16),(-70,yuk-1,16),(-70,yuk-1,-16),(-98,2,16),(-98,2,-16),(-70,2,16),(-70,2,-16)],r=2,z='arka'))
    if el_y:P.insert(0,box([(hx-14,el_y-2,30),(hx-14,el_y-2,-30),(hx+16,el_y-2,30),(hx+16,el_y-2,-30),(hx-14,2,30),(hx+16,2,30),(hx-14,2,-30),(hx+16,2,-30)],r=2,z='arka') if not ball_ else bigball(hx,el_y-27))
    return Anim([A,B],P,yaw=yaw)
def pike(duvar=False):
    if duvar:   # topuklar arkadaki duvarda kayar, parmaklar duvara bakar, dirsekler duvardan uzağa kırılır
        ax=16
        def K(x,y,h):a=math.asin((ax-x)/128.4);d=math.degrees(a);return dict(hip=(x+46*math.sin(a),y+46*math.cos(a)),torso=180+d,head=h,leg=(180-d,2,180-d,2,250),duz=1,hand=(2,5,24),elbow=(-.8,.2,.7))
        return Anim([K(0,53.6,-14),K(6,36,-20)],[box([(ax+8.9,2,40),(ax+8.9,2,-40),(ax+8.9,200,40),(ax+8.9,200,-40)],r=1.5,z=-1500),floor(-60,ax+7)],yaw=48)
    return Anim([dict(hip=(-2,83),torso=134,duz=1,hand=(50,5,24),elbow=(-.2,.3,1),foot=(-28,10,8),toe=45),dict(hip=(19,63),torso=138,head=-4,duz=1,hand=(50,5,24),elbow=(-.8,.4,.8),foot=(-28,13,8),toe=62)],[floor(-50,85)],yaw=28)
def dips(dik=False,yaw=52):
    t=15 if dik else 30
    return Anim([dict(hip=(0,110),torso=4,hand=(2,96,25),elbow=(-1,0,.2),leg=(0,3,-70,2)),dict(hip=(-3 if dik else -14,78 if dik else 81),torso=t,hand=(2,96,25),elbow=(-1,.2,.2 if dik else .5),leg=(8,3,-70,2))],[lambda J,t:[(-30*s,[(3,[((-34,96,s*25),1.6),((34,96,s*25),1.6)]),(3,[((-30,0,s*25),1.4),((-30,96,s*25),1.4)]),(3,[((30,0,s*25),1.4),((30,96,s*25),1.4)])]) for s in(1,-1)],floor()],yaw=yaw)
def benchdip():
    a=Anim([dict(hip=(16,52),torso=-9,duz=1,hand=(-9,50.8,22.5),parmak=(1,-.04,-.04),elbow=(-1,0,.1),foot=(92,AN,8),knee=(0,1,0),toe=-60),dict(hip=(17,33),torso=-3,duz=1,hand=(-9,50.8,22.5),parmak=(1,-.04,-.04),elbow=(-1,.2,.1),foot=(92,AN,8),knee=(0,1,0),toe=-60)],[box([(-26,43,26),(-26,43,-26),(-2,43,26),(-2,43,-26)]),post(-22,40,20),post(-22,40,-20),floor(-40,105)],yaw=35);a.el={'*':'gevsek'};return a   # avuç sehpada, parmaklar kenardan aşağı kıvrılır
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
        k=dict(hip=(-34,84),torso=72,head=-14,foot=[(-38,AN,14),(-46.5,51,-8)],toe=[0,154],knee=[(1,0,.1),(1,-.35,.05)]);S=solve(k)['shL'];r=(26,50,-15);A,B=M(k,hand=[(S[0],S[1]-58,19),r],elbow=(-1,.6,.1)),M(k,hand=[(S[0]-28,S[1]-10,20),r],elbow=(-1,.8,.1))
        return Anim([A,B],[db(neu if p!='kb' else None,side='L') if p!='kb' else kb('L'),box([(-72,44,-24),(-72,44,2),(36,44,-24),(36,44,2)]),post(-62,42,-12),post(26,42,-12),floor(-80,55)],yaw=yaw)
    A,B=M(k,hand=lo,elbow=el),M(k,hand=up_,elbow=el)
    q=[bar(r=18,L=60),rail(S[0]-6)] if p=='smith' else [tbar] if p=='tbar' else [cable((78,8,0))] if p=='cable' else grip(p) if p!='bar' else [bar(r=18)]
    return Anim([A,B],q+[floor(-60,55)],yaw=yaw)
def sealrow():
    k=dict(hip=(-20,74),torso=90,foot=(-102,80,8),knee=(0,-1,0),toe=80);S=mid(solve(k)['shL'],solve(k)['shR']);return Anim([M(k,hand=(S[0],S[1]-58,24),elbow=(-.6,.6,1)),M(k,hand=(S[0]-14,S[1]-14,30),elbow=(-.6,.6,1))],[bar(r=11),bench(-70,40,62),floor(-95,60)],yaw=35)
def gogusdestek(p='db'):
    def tkol(J,t):
        n=(.69,-.72,0);H=[J['haL'],J['haR']];A=[add(h,n,23) for h in H];c=mid(*A);P=(-78,8,0);u=nrm(sub(c,P));g=nrm(cross(n,(0,0,1)));e=add(c,u,16)
        return [(8,[(3,[(add(h,g,-6),1.5),(add(h,g,6),1.5)]) for h in H]+[(3,[(h,1.4),(a,1.4)]) for h,a in zip(H,A)]+[(3,[(A[0],1.6),(A[1],1.6)]),(3,[(P,2),(e,2)])]),(-8,[(4,ring(add(c,u,11),14,u))])]
    k=dict(hip=(-34,72),torso=48,foot=(-60,AN,14),toe=34,knee=(1,-.1,.1));S=mid(solve(k)['shL'],solve(k)['shR']);return Anim([M(k,hand=(S[0]+2,S[1]-58,18 if p=='db' else 24),elbow=(-1,.3,.3 if p=='db' else .9)),M(k,hand=(S[0]-22,S[1]-24,24 if p=='db' else 28),elbow=(-1,.3,.3 if p=='db' else .9))],[db(neu) if p=='db' else tkol,box([(-22,68,13),(-22,68,-13),(14,101,13),(14,101,-13)]),*([post(0,84)] if p=='db' else [post(0,84,10),post(0,84,-10)]),floor(-75,45)],yaw=40)
def lastikrow():
    k=dict(hip=(-12,10),foot=(69,5.8,8),knee=(0,1,.1),toe=-84,tout=0)
    def bant(J,t):   # lastik iki ayağın tabanından dolanır, uçları ellerde
        T={q:add(add(J['an'+q],nrm(sub(J['to'+q],J['hl'+q])),8),nrm(sub(J['an'+q],J['kn'+q])),6.6) for q in 'LR'};d=[add(T['L'],(0,0,5)),add(T['R'],(0,0,-5))]
        return [(2,[(3,[(J['haL'],.74),(d[0],.74)]),(3,[(d[0],.74),(d[1],.74)]),(3,[(d[1],.74),(J['haR'],.74)])])]
    return Anim([M(k,torso=8,hand=(42,40,11),elbow=(-1,-.3,.2)),M(k,torso=-5,hand=(4,34,18),elbow=(-1,-.1,.3))],[bant,floor(-45,95)],yaw=40)
def duzkol(p='cable'):return Anim([dict(hip=(-6,87),torso=20,arm=(128,4,132,2)),dict(hip=(-4,88),torso=14,arm=(16,4,22,2))],[cable((74,190,0)),floor()],yaw=42)
def pullup(w=26,yaw=140,notr=False,ters=False,one=False,hedef=None,p=[],arka=0):
    y=205;k=dict(leg=(10,3,-62,2));top=(0,y,w);el=(.8,-1,0) if ters else (.25,-1,.5) if w<20 else (-.05,-1,.7)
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
    """topuklar yerde sabit, beden düz; bar yukarıda göğsün üstüne değer"""
    X,Y=-40,72.5
    def G(a,**k):t=rad(a);return dict(hip=(62-83*math.cos(t),6.6+83*math.sin(t)),torso=a-90,hand=(X,Y,28),foot=(62,6.6,8),knee=(0,1,0),toe=-60,**k)
    return Anim([G(6.5,elbow=(.3,-1,.8)),G(26,elbow=(.4,-1,.9))],[lambda J,t:[('arka',[(3,[((X,Y,-60),1.7),((X,Y,60),1.7)])])],rail(X,58,Y+20),floor(-85,80)],yaw=40)
# ---- triceps ----
def halatuc(F,L=26):
    """iki uçlu halat: uçlar ellerde, makaraya giden kablo ortada"""
    def f(J,t):
        c=mid(J['haL'],J['haR']);w=math.dist(J['haL'],J['haR'])/2;u=nrm(sub(F,c));d=add(c,u,math.sqrt(max(16,L*L-w*w)));return [('arka',[(3,[(F,.5),(d,.5)])]),(4,[(6,[(d,1.3),(add(J['ha'+q],nrm(sub(J['ha'+q],d)),6),1.3)]) for q in 'LR'])]
    f.uc=[F];f.halat=True;return f
def vkulp(F):
    """kısa V bar: iki kol ortadaki halkadan aşağı ve dışa iner"""
    def f(J,t):
        c=mid(J['haL'],J['haR']);u=nrm(sub(F,c));d=add(c,u,4.5);return [('arka',[(3,[(F,.5),(d,.5)])]),(6,[(6,[(d,1.4),(add(J['ha'+q],nrm(sub(J['ha'+q],d)),5),1.4)]) for q in 'LR'])]
    f.uc=[F];return f
def pushdown(p='bar',one=False,yaw=48,diz=False):
    if p=='rope':yaw=-50
    k=dict(hip=(0,88),torso=8);a,b=((6,4,118,-18),(2,5,8,3)) if p=='rope' else ((6,3,118,-12),(8,3,16,-7)) if p=='v' else ((6,4,118,2),(2,4,8,3))
    if diz:k=dict(hip=(0,47),torso=10,foot=[(28,AN,11),(-34,8,-11)],knee=(1,-.2,.1));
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
    if p=='db1' and not one:   # iki avuç yukarı bakar, üst başı alttan taşır; sap baş parmakların arasında
        W=[solve(q)['wrL'] for q in(A,B)];A,B=[M(k,hand=(w[0]+4.2,w[1],8.4),elbow=(.25,1,.35),duz=1,avuc=(0,0,0),parmak=(-.85,0,-.53),elyon=(0,1,0)) for w in W];o=Anim([A,B],[lambda J,t:(lambda c:[(12,[silindir(add(c,YUKARI,2.4),add(c,YUKARI,-2.4),6),cubuk(c,add(c,YUKARI,-14),1.5),silindir(add(c,YUKARI,-11.6),add(c,YUKARI,-16.4),6)])])(add(mid(J['wrL'],J['wrR']),(-4.2,8.6,0)))]+P,yaw=yaw);o.el={'*':'gevsek'};o.bag=lambda q,t:M(q,hand=add(q['hand'],(-4,1.5,0),math.sin(math.pi*t)));return o   # alt başı başın arkasından dolaşır
    if one:r=(4,8,8,6);A,B=M(k,arm=[(168,6,306,-6),r]),M(k,arm=[(174,4,182,0),r])
    H=lambda J:mid(J['haL'],J['haR'])
    q=[db(side='L')] if one and p!='cable' else [cable((-40,4,16),to='L')] if one else [cable((-46,5,0),grip=3)] if p=='cable' else [bar(r=12,L=32,ez=-1 if p=='ez' else 0)] if p in('bar','ez') else [db()] if p=='db' else [cable((-31,2,-9),grip=3)] if p=='band' else [dikdb(0,15)]
    return Anim([A,B],q+P,yaw=yaw)
def skull(p='ez',ac=0,one=False,alin=True,yaw=38):
    k,P=yatpoz(ac);a,b=(186 if alin else 200,5,292,2),(186 if alin else 196,5,184,2)
    A,B=M(k,arm=a),M(k,arm=b)
    if one:
        J=solve(A);d=lerp(J['shL'],J['elL'],.84);d=(d[0]+4.5,d[1],d[2]-7)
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
    k=dict(hip=(-22,80),torso=66,head=-14,knee=(1,0,.1));a,b=(-62,9,6,9),(-68,9,-68,9)
    if iki:return Anim([M(k,arm=a),M(k,arm=b)],[db(neu),floor(-60,50)],yaw=yaw)
    k=dict(hip=(-34,84),torso=70,head=-14,foot=[(-38,AN,14),(-46.5,51,-8)],toe=[0,154],knee=[(1,0,.1),(1,-.35,.05)]);r=(26,50,-15)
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
    if p=='onbar':t=16 if torso is None else torso;dw=(-20,d)
    if p in('goblet','top','zer','kbg'):t=22 if torso is None else torso;dw=(-22,d)
    if p=='ust':t=24;dw=(-22,d)
    if p=='none':t=38
    if p in('goblet','kbg') and w<20:w,tout,dw=16,24,(-22,min(d,42))   # dirsekler dizlerin arasına iner
    A=dict(hip=(0,88),torso=3,foot=(0,AN,w),tout=tout,knee=(1,0,.25 if w<20 else .7));B=dict(hip=dw,torso=t,foot=(0,AN,w),tout=tout,knee=(1,0,1.1 if w>=20 else .8 if p in('goblet','kbg') else .4),head=-t*.35)
    if zipla:C=dict(hip=(0,112),torso=0,foot=(0,30,w),toe=55,knee=(1,0,.2),arm=(-20,8,-10,6));
    P=[floor()];hb=None
    def arms(k):
        J=solve(k);S=mid(J['shL'],J['shR'])
        if p in('bar','smith','band'):k.update(sirtel(k))
        elif p=='onbar':k.update(onraf(k))
        elif p in('goblet','top','kbg'):k.update(hand=(S[0]+17,S[1]-14,5),elbow=(.2,-1,.35)) if p=='top' else k.update(hand=(S[0]+19.5,S[1]-(9 if k is A else 7 if p=='kbg' else 0),5.5),elbow=(.35,-1,.25 if k is A else -.06))   # dipte dirsekler dizlerin arasında
        elif p=='zer':k.update(arm=(42,2,112,-22))
        elif p=='ust':k.update(hand=(S[0]-1,S[1]+54,38),elbow=(0,.2,1))
        elif p=='none':k.update(arm=(86 if k is not A or zipla else 8,16 if w>30 and k is A else 4,88 if k is not A or zipla else 10,14 if w>30 and k is A else 2))
        elif p in('db','notr'):k.update(arm=(2,8,2,6) if k is A else (4,20,2,14))
        elif p=='sumo':x=S[0]+(12 if k is A else 11);k.update(hand=(x,kolboyu(k,x,5.5)+1.5,5.5),elbow=(-.4,0,1))
    if p=='smith':
        sx=lambda k:BACK(solve(M(k,arm=(0,5,4,4))))[0]
        A['hip']=(-6-sx(M(A,hip=(0,88))),88);B['hip']=(-6-sx(M(B,hip=(0,d))),d)
    arms(A);arms(B)
    q={'bar':lambda:[bar(r=18,at=BACK)],'smith':lambda:[bar(r=18,L=60,at=lambda J:(-6,BACK(J)[1],0)),rail(-6)],'onbar':lambda:[bar(r=18)],'zer':lambda:[bar(r=18,at=lambda J:add(mid(J['elL'],J['elR']),(.5,6.4,0)))],'goblet':lambda:[dikdb(4)],'kbg':lambda:[kb()],'top':lambda:[ball(r=12)],'ust':lambda:[bar(r=14)],'none':lambda:[],'db':lambda:[db((1,0,0))],'notr':lambda:[db((1,0,0))],'sumo':lambda:[dikdb(3.4,17)],'band':lambda:[cable([(0,2,12),(0,2,-12)],to='LR')]}[p]()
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
        ft=[(32,AN,8),(-57,51.5,-8)];A=dict(hip=(4,82),torso=8,foot=ft,toe=[0,110],knee=(1,-.3,.05));B=dict(hip=(-4,50),torso=16,foot=ft,toe=[0,110],knee=(1,-.5,.05));P=[box([(-86,40,22),(-86,40,-22),(-59,40,22),(-59,40,-22)]),post(-72,38),floor(-80,55)]
    KK=[A,*ara,B]
    for k in KK:
        if p=='bar':S=mid(*[solve(k)[q] for q in('shL','shR')]);k.update(sirtel(k))
        elif p=='db':k.update(arm=(2,12,2,9))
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
    y=23 if p in('bar','smith') else 26;g=24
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
    q=[bar(r=22,L=60),rail(X)] if p=='smith' else [db()] if p=='db' else [kb()] if p=='kb' else [bar(r=22)] if not trap else [lambda J,t:[(-30*s,[(4,ring((J['haL'][0],J['haL'][1],s*48),20))]) for s in(1,-1)]+[(-s*4,[(3,[((J['haL'][0]+a,J['haL'][1]-2,b),1.4),((J['haL'][0]+c,J['haL'][1]-2,e),1.4)]) for a,b,c,e in((38,s*13,0,s*34),(0,s*34,-38,s*13),(0,s*34,0,s*58),(12,s*25,-12,s*25),(38,13,38,-13) if s>0 else (-38,13,-38,-13))]) for s in(1,-1)]]
    if rack:q=q+[lambda J,t:[('arka',[(3,[((-14,0,s*33),1.8),((-14,130,s*33),1.8)]),(3,[((-14,46,s*33),1.6),((26,46,s*33),1.6)])]) for s in(1,-1)]]
    o=Anim(KK,q+[floor(-50,50)],yaw=yaw,n=8 if rack else 12);o.bag=lambda k,t:sarkan(k,Xt(t));return o
def rdl(p='bar',yaw=38,duz=False,torso=70):
    if duz:torso=84
    A=dict(hip=(0,88),torso=0,hand=(9,77,19),elbow=(-1,0,.1));B=dict(hip=(-24,83 if not duz else 84.4),torso=torso,head=-20,hand=(6,44 if not duz else 34,19),elbow=(-1,0,.1),knee=(1,0,.1))
    X=12 if p=='smith' else None;A,B=sarkan(A,X),sarkan(B,X)
    q=[bar(r=18,L=60),rail(12)] if p=='smith' else [db()] if p=='db' else [bar(r=18)]
    o=Anim([A,B],q+[floor(-50,50)],yaw=yaw);o.bag=lambda k,t:sarkan(k,X);return o
def capraz(p='none'):
    A=dict(hip=(0,88,0),foot=[(0,AN,9),(0,AN,-9)],toe=[0,0]);B=dict(hip=(-16,52,2),torso=20,head=-8,foot=[(0,AN,9),(-50,14,30)],toe=[0,58],knee=[(1,0,.1),(1,-.6,-.3)])
    C=dict(hip=(-6,84,1),torso=8,foot=[(0,AN,9),(-26,22,6)],toe=[0,34],knee=[(1,0,.1),(1,-.4,-.1)])
    for k in(A,B,C):k.update(arm=(30,14,120,-20) if p=='none' else (2,8,2,6))
    return Anim([A,C,B],([db((1,0,0))] if p=='db' else [])+[floor(-65,45,42)],yaw=-55)
def tekrdl(p='db',yaw=35):
    r=(4,8,6,6);A=dict(hip=(0,88),foot=None,leg=[(0,3,0,2),(-6,3,-24,2)],arm=[(4,11,4,9),(4,11,4,9)]);B=dict(hip=(-6,87),torso=78,head=-20,leg=[(14,2,-6,2,90),(-82,3,-86,2,-10)],arm=[(4,4,6,2),(4,4,6,2)])
    A['leg'][0]=(1,2,-3,2,90);A['leg'][1]=(-2,3,-52,2,10);A['hip']=(0,89.6);return Anim([A,B],[db()]+[floor(-45,45)] if p=='db' else [floor(-45,45)],yaw=yaw)
def goodm(p='bar',yaw=40):
    A=dict(hip=(0,88),torso=2);B=dict(hip=(-26,83) if p!='smith' else (-43,75),torso=72,head=-16,knee=(1,0,.1))
    def el(k):
        u=cross(nrm(sub((J:=omuz_(k))['nek'],J['wai'])),(0,0,1));v=nrm(sub(J['nek'],J['wai']));return M(sirtel(k),elbow=(-.6*u[0]-v[0],-.6*u[1]-v[1],.25))
    at=BACK
    rx=at(solve(A))[0];a2=at if p!='smith' else lambda J:(rx,at(J)[1],0);o=Anim([A,B],[bar(r=17,L=60 if p=='smith' else 48,at=a2)]+([rail(rx)] if p=='smith' else [])+[floor(-50,55)],yaw=yaw);o.bag=lambda k,t:el(k);return o
def swing(yaw=38):return Anim([dict(hip=(-28,72),torso=62,head=-24,arm=(-40,-20,-44,-10),knee=(1,0,.9),foot=(0,AN,25),tout=26),dict(hip=(0,87),torso=-2,arm=(86,0,88,-12),knee=(1,0,.9),foot=(0,AN,25),tout=26)],[kb(),floor(-55,65)],yaw=yaw)
def yuk(a,p='LR'):
    """bele asılı ağırlık"""
    a.props=list(a.props)+[lambda J,t:[(20,[(3,[(add(J['pel'],(6,-2,0)),.7),(add(J['pel'],(9,-26,0)),.7)]),(4,ring(add(J['pel'],(9,-33,0)),12,(1,0,.2)))])]];return a
def halka(yer,eks,r):
    """iki bacağı dıştan saran kapalı lastik: yer(J,q) halkanın bacaktaki ortası, eks(J,q) bacağın yönü, r bacağın yarıçapı"""
    def f(J,t):
        a,b=yer(J,'L'),yer(J,'R');z=nrm(sub(a,b));Q=[]
        for c,q,s in((a,'L',1),(b,'R',-1)):
            u=nrm(eks(J,q));e=nrm(sub(z,tuple(x*dot(z,u) for x in u)));n=nrm(cross(e,u))
            Q+=[add(add(c,e,s*r*math.cos(rad(w))),n,s*r*math.sin(rad(w))) for w in range(-90,91,30)]
        return [('arka',[(3,[(x,.8),(y,.8)]) for x,y in zip(Q,Q[1:]+Q[:1])])]
    return f
def bilekbant():
    """iki ayak bileğini saran lastik halka"""
    return halka(lambda J,q:add(J['an'+q],nrm(sub(J['kn'+q],J['an'+q])),8),lambda J,q:sub(J['kn'+q],J['an'+q]),5.2)
def yanyuru():
    k=lambda z,a,b,c=0,d=0:dict(hip=(-12,74,z),torso=26,head=-8,foot=[(0,AN+c,a),(0,AN+d,b)],tout=4,knee=(1,0,.3),hand=[(26,104,z+6),(26,104,z-6)],elbow=(0,-1,.7))
    return Anim([k(-14,0,-28),k(-4,16,-28,5),k(8,30,-28),k(14,30,-14,0,5),k(16,30,2)],[bilekbant(),floor(-35,35,60)],yaw=-78,n=16)
def kablokick():
    k=dict(hip=(-22,80),torso=62,head=-14,knee=(1,0,.1));a,b=(-60,9,10,8),(-64,9,-64,8);r=(26,6,60,-30);return Anim([M(k,arm=[a,r]),M(k,arm=[b,r])],[cable((94,14,14),to='L'),floor(-60,100)],yaw=38)
def valiz():
    a=tasi();
    for k in a.keys:k['arm']=[(0,8,2,6),(10,16,20,6)]
    a.props=[db((1,0,0),side='L'),floor(-45,45)];return a
def pullthrough():return Anim([dict(hip=(-26,78),torso=66,head=-22,arm=(-18,-14,-24,-10),knee=(1,0,.7),foot=(0,AN,19)),dict(hip=(2,87),torso=-2,arm=(16,-2,26,-13),knee=(1,0,.6),foot=(0,AN,19))],[cable((-95,16,0),grip=2),floor(-60,45)],yaw=36)
def thrust(p='bar',bench__=True,tek=False,yaw=35):
    if bench__:
        A=dict(hip=(0,20),torso=-56,foot=(46,AN,13),knee=(.2,1,.15));B=dict(hip=(6,47),torso=-90,head=24,foot=(46,AN,13),knee=(.2,1,.15));P=[box([(-66,33,42),(-66,33,-42),(-38,33,42),(-38,33,-42),(-66,2,42),(-38,2,42),(-66,2,-42),(-38,2,-42)],r=2,z='arka'),floor(-70,70)]
    else:A=dict(hip=(0,10),torso=-90,foot=(40,AN,11),knee=(.2,1,.1));B=dict(hip=(4,34),torso=-118,head=34,foot=(40,AN,11),knee=(.2,1,.1));P=[floor(-85,60)]
    for k in(A,B):
        h=k['hip']
        if p=='bar':k.update(hand=(h[0]+(2 if bench__ or k is B else -4),h[1]+(13 if bench__ or k is B else 14),27),elbow=(-.2,-1,.9) if not bench__ else (-.6,-.3,1))
        elif bench__:J_=omuz_(k);u_=nrm(sub(J_['nek'],J_['wai']));c_=add(add(mid(J_['shL'],J_['shR']),cross(u_,(0,0,1)),17.5),u_,-17);k.update(hand=[(c_[0],c_[1],3),(c_[0]+u_[0]*5,c_[1]+u_[1]*5,-3)],elbow=(-u_[0]*.6,-u_[1]*.6-.2,1))
        else:k.update(yerkol(k))
        if tek:k.update(foot=[(k['foot'][0],AN,8),(h[0]+72,h[1]+36,-8)],toe=[0,-60])
    return Anim([A,B],([bar(r=18,at=lambda J:add(J['pel'],(2,13,0) if bench__ else lerp((-4,14,0),(2,13,0),min(1,max(0,(J['pel'][1]-10)/26)))))] if p=='bar' else [])+P,yaw=yaw)
def nordik():
    def K(t):
        h=(42*math.sin(rad(t)),8+42*math.cos(rad(t)));return dict(hip=h,torso=t,leg=(t+0-2*t if 0 else -t,4,-90,2,-10),arm=(40+t*.3,10,110,-20))
    S=solve(K(76));return Anim([K(0),K(50),M(K(76),arm=None,duz=1,hand=(S['shL'][0]+4,5,24),elbow=(-.5,.4,1))],[box([(-37,15,17),(-37,15,-17)],r=4.5,z=60),post(-37,14,17),post(-37,14,-17),floor(-60,95)],yaw=32,n=12)
def calf(p='bar',pos='ayak',yaw=42):
    x=6 if pos=='ayak' else 44;st=box([(x+i,j,s*18) for i in(4.4,20) for j in(1,5) for s in(1,-1)],r=1.5,z=-1200)
    if pos=='ayak':
        def G(_,t):
            f,q=topuk(t,13.5);k=dict(hip=(0,f[1]+82),foot=(*f,10),toe=q,tout=4);return sirtel(k) if p in('bar','smith') else M(k,arm=(2,8,2,6)) if p!='none' else M(k,duz=1,avuc=(0,0,0),hand=(38,128,17),parmak=(0,1,.1),elyon=(1,0,0),elbow=(-.3,-1,.4))
        q=[bar(r=16,L=60 if p=='smith' else 48,at=BACK)] if p in('bar','smith') else [db((1,0,0))] if p=='db' else [];q+=[rail(-9.4)] if p=='smith' else [];P=[st,floor()] if p!='none' else [st,box([(44.5,y,z*40) for y in(2,165) for z in(1,-1)],r=1.5,z='arka'),floor(-40,60)]
    else:
        def G(_,t):   # yük uylukların üstünde, dizin hemen gerisinde
            f,q=topuk(t,51.5,b=40);k=dict(hip=(0,50),foot=(*f,11),toe=q,knee=(.3,1,.05),tout=0);J=solve(M(k,arm=(0,5,4,4)));n=mid(J['knL'],J['knR']);return M(k,hand=(n[0]-9,n[1]+11.6,13) if p=='db' else (n[0]-7,n[1]+11.4,28),elbow=(-.4,-1,.6))
        q=[bar(r=13,L=46),bardolgu] if p=='bar' else [db()];P=[bench(-16,16,41),st,floor(-35,70)]
    o=Anim([G(0,0),G(0,1)],q+P,yaw=yaw);o.bag=G;return o
def bardolgu(J,t):
    """barın uyluğa değen bölümündeki kalın sünger"""
    c=mid(J['haL'],J['haR']);return [(1,[silindir(add(c,EN,-20),add(c,EN,20),3.8)])]
def esekcalf():
    """eller sehpada, gövde yere paralel; kalça yalnız topuklarla yükselir"""
    st=box([(6+i,j,s*18) for i in(4.4,20) for j in(1,5) for s in(1,-1)],r=1.5,z=-1200)
    def G(_,t):f,q=topuk(t,13.5);k=omuzy(dict(hip=(-6,f[1]+81.8),foot=(*f,10),toe=q,tout=4,head=-12),97,60,120);return M(k,duz=1,hand=(42,51.6,18),elbow=(-1,0,.2))
    o=Anim([G(0,0),G(0,1)],[bench(30,90,43.8),st,floor(-40,100)],yaw=35);o.bag=G;return o
def yanyuz(J,q,s):
    """uyluğun yatay düzlemde dış (s=1) ya da iç (-1) yüzü"""
    u=nrm(sub(J['kn'+q],J['hi'+q]));n=nrm((-u[2],0,u[0]));return tuple(x*s*(1 if q=='L' else -1) for x in n)
def ayaklateral(yon='dis',yaw=80,p='cable'):
    s=(0,3,0,3,90);b={'dis':(0,34,0,36,90),'ic':(8,-22,8,-20,96),'arka':(-32,3,-36,2,40)}[yon];A=dict(hip=(0,89.6),leg=[(0,10,0,12,90) if yon=='ic' else s,s],arm=[(4,14,6,12),(30,24,80,20)]);B=dict(hip=(0,89.6),torso=0 if yon!='arka' else 14,leg=[b,s],arm=A['arm'])
    if yon=='ic':yaw=-62
    if yon=='arka':yaw=35;A['arm']=B['arm']=(56,6,84,4);A['torso']=6
    q=[cable({'dis':(4,8,-70),'ic':(4,8,85),'arka':(75,8,9)}[yon],to='anL')] if p=='cable' else [bilekbant()] if p=='band' else []
    if yon=='arka':H=solve(A);x,y,z=H['haL'];A['el_']=0;q=q+[lambda J,t:[('arka',[(3,[((x,y,-30),1.5),((x,y,30),1.5)])])],post(x,y,30,1.7),post(x,y,-30,1.7)]
    if yon!='arka':
        h=solve(A)['haR'];q=q+[lambda J,t:[('arka',[(3,[((h[0],1,h[2]),1.7),((h[0],150,h[2]),1.7)]),(3,[((h[0]-14,1.4,h[2]),1.7),((h[0]+14,1.4,h[2]),1.7)]),(3,[((h[0],1.4,h[2]-14),1.7),((h[0],1.4,h[2]+14),1.7)])])]]
    o=Anim([A,B],q+[floor(-60,75)],yaw=yaw)
    if yon=='arka':o.el={'*':'ust'}
    return o
def dort(kind,yaw=32):
    k=dict(hip=(-14,49),torso=83,head=-12,duz=1,hand=(33,5,16),elbow=(-1,0,.2));L0=(0,2,-90,2,-10);A,B={'esek':(M(k,leg=[L0,L0]),M(k,leg=[(-88,3,-178,2,-100),L0])),'yangin':(M(k,leg=[L0,L0]),M(k,leg=[(4,66,-90,0,0),L0])),'kopek':(M(k,leg=[L0,L0],duz=[1,1],hand=[(32,5,16),(32,5,-16)]),M(k,leg=[L0,(-90,2,-88,2,0)],duz=[0,1],hand=[(90,58,17),(32,5,-16)])),'kedi':(M(k,torso=66,curl=46,head=34,leg=L0,hip=(-14,49)),M(k,torso=104,curl=-32,head=-44,leg=L0,hip=(-14,48)))}[kind]
    return Anim([A,B],[floor(-75,60)],yaw=yaw)
def yanyat(hip,l,sol,sag,kn=(1,0,0),knR=None,**k):
    """sol yanına yatık: baş +z, ayaklar -z; sol alt, sağ üst taraf"""
    r=rad(l);return M(dict(hip=(0,hip,0),lean=l,lean0=l,hipaxis=(0,-math.sin(r),math.cos(r)),foot=[sol,sag],knee=[(*kn[:2],kn[2]),(*(knR or kn)[:2],-(knR or kn)[2])],tout=0),k)
def yankol(k):
    """yan yatışta alttaki kol başın altında yere uzanır, üstteki el göğsün önünde yere basar"""
    S=omuz_(k);return M(k,hand=[(6,5,S['shL'][2]+53),(34,5,S['shL'][2]-22)],duz=1,elbow=[(.5,-1,0),(.2,1,-.3)],parmak=[(.1,0,1),(1,0,.3)])
def yanbacak(kind='kaldir'):
    if kind=='kaldir':A=yankol(yanyat(18,79,(0,4,-82),(0,12.6,-82),headlean=-4));B=M(A,foot=[(0,4,-82),(0,66,-68)]);P=[floor(-35,45,95)]
    if kind=='midye':A=yankol(yanyat(18,79,(-14,4,-36),(-14,12.6,-36),headlean=-4,bilekac=85));B=M(A,knee=[(1,0,0),(.45,1,0)]);P=[floor(-40,55,75)]
    return Anim([A,B],P,yaw=-80,pitch=16)
def yanplank(dirsek=True):
    """yan duruş: alttaki ayağın dış kenarı ile ön kol (ya da avuç) yerde sabit; kalça iner, kalkar"""
    W=3.8 if dirsek else 5.1;sy=4.6+UA if dirsek else 54.2
    def G(l,dus=0,zA=None):   # düz beden: ayak bileklerinin ortasından kalçaya, oradan omza tek doğru
        r=rad(90-l);h=(0,W+4.2+82.4*math.sin(r)-dus,0);z=-82.4*math.cos(r) if zA is None else zA;return yanyat(h[1],l,(0,W,z),(1,W+8.4,z),kn=(1,.1,0))
    a,b=50,88
    for _ in range(24):
        m=(a+b)/2
        if omuz_(G(m))['shL'][1]>sy:a=m
        else:b=m
    A=G(m);zA=A['foot'][0][2];S=omuz_(A)['shL'];K=[]
    for dus in(12.5,0):   # kalça inince gövde kalçadan yana bükülür, omuz yerinde kalır
        k=G(m,dus,zA)
        if dus:
            u,v=m-60,m+10
            for _ in range(24):
                w=(u+v)/2;k=M(k,lean=w,lean0=m+(m-w)*.35)
                if omuz_(k)['shL'][1]>S[1]:u=w
                else:v=w
            e=S[2]-omuz_(k)['shL'][2];k=M(k,hip=(0,k['hip'][1],e))
        R_=omuz_(k)['shR'];K.append(M(k,hand=[(26,5,S[2]) if dirsek else (4,5,S[2]+1),(R_[0]+1,R_[1]+57,R_[2]-3)],duz=[1,0],parmak=(1,0,0),elbow=[(-1,-1,0) if dirsek else (-1,0,0),(-1,0,0)]))
    return Anim(K,[floor(-35,45,100)],yaw=-78,pitch=14)
# ---- karın ----
def elbasta(k,z=12,e=2.4):
    """eller başın yanında; gövde dönükse (twist) baş ve eller de onunla döner"""
    w=k.get('twist',0)*.8;k=M(k,basdon=w) if w else k;J=omuz_(k);c=J['he1'];d=nrm(sub(J['he2'],J['he1']));c=add(c,d,2);a=nrm(add((0,0,math.cos(rad(w))),(d[1],-d[0],0),math.sin(rad(w))))
    if not w:return M(k,hand=(c[0],c[1],z),elbow=(d[0],d[1],e))
    return M(k,hand=[add(c,a,z),add(c,a,-z)],elbow=[add(d,a,e),(d[0]-a[0]*e,d[1]-a[1]*e,a[2]*e)])
def crunch(kind='crunch',yaw=32):
    y=10;f=dict(foot=(38,AN,11),knee=(.2,1,.1));hd=(190,34,60,-46)
    def H(k):  # eller başın yanında
        return elbasta(k)
    A=dict(hip=(0,y),torso=-90,curl=2,head=6)
    B={'crunch':dict(hip=(0,y),torso=-90,curl=34,head=14),'situp':dict(hip=(0,y),torso=-18,curl=24,head=8),'bisiklet':None}.get(kind)
    P=[floor(-85,60)]
    if kind in('crunch','situp'):o=Anim([M(A,f),M(B,f)],P,yaw=yaw);o.bag=lambda k,t:H(k);return o   # eller her karede başın yanında
    if kind=='bisiklet':
        a,b=(163,3,78,2,140),(101,3,98,2,160);o=Anim([H(dict(hip=(0,y),torso=-88,curl=32,head=10,twist=-32,leg=[a,b])),H(dict(hip=(0,y),torso=-88,curl=32,head=10,twist=32,leg=[b,a]))],[floor(-80,90)],yaw=yaw);o.bag=lambda k,t:H(k);return o
    if kind=='kalkik':return Anim([H(M(A,leg=(170,5,92,3,170))),H(M(A,curl=34,head=14,leg=(170,5,92,3,170)))],P,yaw=yaw)
    if kind=='tersmekik':return Anim([yerkol(dict(hip=(0,y),torso=-90,leg=(170,4,70,2,150))),yerkol(dict(hip=(-6,22),torso=-112,curl=22,leg=(212,4,110,2,190)))],P,yaw=yaw)
    if kind=='bacak':return Anim([yerkol(dict(hip=(0,y),torso=-90,leg=(96,3,94,2,150))),yerkol(dict(hip=(0,y),torso=-90,leg=(178,3,178,2,250)))],[floor(-85,95)],yaw=yaw)
    if kind=='v':return Anim([dict(hip=(0,y),torso=-90,arm=(262,6,264,4),leg=(94,3,93,2,150)),dict(hip=(0,y),torso=-42,curl=12,arm=(116,4,118,2),leg=(142,3,142,2,212))],[floor(-95,95)],yaw=yaw)
    if kind=='hollow':return Anim([dict(hip=(0,y),torso=-92,curl=20,head=10,arm=(250,8,250,6),leg=(108,3,108,2,165))],[floor(-95,95)],yaw=yaw)
    if kind in('makas','cirpma'):
        k=yerkol(dict(hip=(0,y),torso=-90,curl=14,head=8));a,b=(100,3,99,2,150),(122,3,121,2,170)
        if kind=='cirpma':return Anim([M(k,leg=[a,b]),M(k,leg=[b,a])],[floor(-85,95)],yaw=yaw)
        o=M(k,leg=(108,19,108,19,150));u,d=(117,-9,117,-9,160),(100,-9,100,-9,145);return don_(Anim([o,M(k,leg=[u,d]),o,M(k,leg=[d,u]),o],[floor(-85,95)],yaw=50,n=16),3200)
    if kind=='rus':
        def K(s):return dict(hip=(0,y),torso=-38,twist=s*-42,foot=(46,16,10),knee=(.2,1,.1),hand=[(-6+14*(1-s*s)-s*7*q,28+28*(1-s*s),s*35+(8-2.6*abs(s))*q) for q in(1,-1)],elbow=(-.4,-.2,1))
        return Anim([K(-1),K(-.55),K(0),K(.55),K(1)],[ball(r=9),floor(-60,75)],yaw=-68,pitch=24)
    if kind=='bocek':
        a,b=(176,4,90,2,165),(100,3,99,2,165);u,d=(180,4,180,2),(262,4,264,2);return Anim([dict(hip=(0,y),torso=-90,leg=[a,a],arm=[u,u]),dict(hip=(0,y),torso=-90,leg=[b,a],arm=[u,d])],[floor(-95,95)],yaw=yaw)
    if kind=='topuk':
        def K(s):return dict(hip=(0,y),torso=-90,curl=28,head=10,lean=s*24,lean0=s*8,foot=(27,AN,15),knee=(.2,1,.1),hand=[(22 if s>0 else -6,8,24),(22 if s<0 else -6,8,-24)],elbow=(-.3,0,1))
        return Anim([K(-1),K(1)],P,yaw=50)
def kablocrunch():
    def K(t,c,h):
        k=dict(hip=(-16,50),torso=t,curl=c,head=h,leg=(20,4,-90,2,-10));J=solve(M(k,arm=(0,5,4,4)));H=J['he1'];k.update(hand=(H[0]+9,H[1]+5,13.5),elbow=(.6,-1,.5));return k
    return Anim([K(12,8,10),K(38,64,24)],[halatuc((44,190,0),20),floor(-65,50)],yaw=38)
def omuzy(k,y,a=20,b=140):
    """gövde açısı, omuz y yüksekliğine gelecek şekilde"""
    for _ in range(24):
        m=(a+b)/2
        if omuz_(M(k,torso=m))['shL'][1]>y:a=m
        else:b=m
    return M(k,torso=m)
def onkolda(g,z=16,ek=0,**k):
    """ön kollar yerde: dirsek omzun altında, avuçlar yere bakar"""
    S=omuz_(g)['shL'];return M(g,dict(hand=(S[0]+26+ek,5,z),duz=1,elbow=(-1,-1,.1)),k)
def plank(yuksek=False):
    if yuksek:g,x=duzgovde();return Anim([M(g,hand=(x+2,5,20),elbow=(-1,0,.1),duz=1)],[floor(-95,85)],yaw=28)
    return Anim([onkolda(govde(7.6),head=-6)],[floor(-95,85)],yaw=28)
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
    return Anim([K(56,0),K(124,16)],[box([(.2,64,16),(.2,64,-16),(-13.4,55.6,16),(-13.4,55.6,-16)]),post(-6.6,57),ayakrulo(k),lambda J,t:(lambda A,v,n:[('arka',[(7,[(add(add(add(A,v,x),n,-7.4),(0,0,1),z),1.1) for x in(-7,15) for z in(-17,17)])])])(mid(J['anL'],J['anR']),(.5,-.866,0),(.848,.53,0)),lambda J,t:[('arka',[(3,[((-86,2,0),1.8),((10,2,0),1.8)]),(3,[((-84,2,0),1.6),(solve(k)['anL'][:2]+(0,),1.6)])])],floor(-100,70)],yaw=35)
# ---- tüm vücut, kardiyo ----
def donus(z=22.5):
    """silkmede çekişle ön omuz rafı arası: bar göğsün üstünde, dirsekler barın altında"""
    k=dict(hip=(-8,84),torso=6,foot=(0,AN+1,13),toe=4,knee=(1,0,.3));S=omuz_(k)['shL'];return M(k,hand=(S[0]+14,S[1]-7,z+2),elbow=(-.15,-1,.6))
def itis(k,z=27):
    """ön omuzdan itişin başı ve barın yüzün önünden geçtiği an"""
    S=omuz_(k)['shL'];return[M(k,hand=(S[0]+12,S[1]+7,z),elbow=(.45,-1,.35)),M(k,hand=(S[0]+15,S[1]+27,z),elbow=(.3,-.8,.6))]
def clean(snatch=False,p='bar',press_=False):return olimpik(snatch,p=p,pres=press_)
def olimpik(kop=False,bas='yer',tam=False,jerk=None,p='bar',pres=False):
    """silkme ve koparma: çekişte kol düz, kalça açılınca dirsek kırılır; silkmede bar ön omuza, koparmada kilitli kolla baş üstüne.
    bas: yer/aski, tam: derin squatta yakalama, jerk: 'split'/'push' omuzdan yukarı, pres: ardından ayakta press"""
    z=40 if kop else 27 if p=='bar' else 22.5;f=lambda **k:sarkan(M(dict(hand=(9,40,z)),k));ay=dict(foot=(0,AN,14),toe=0,knee=(1,0,.4))
    kilit=lambda k,zz=z:(lambda S:M(k,hand=(S[0]-1,kolboyu(k,S[0]-1,zz,1),zz),elbow=(0,.2,1)))(omuz_(k)['shL'])
    son=kilit if kop else onraf if p=='bar' else dbraf
    K=[f(hip=(-34,58 if not kop else 52),torso=58 if not kop else 60,head=-18),f(hip=(-27,75),torso=52,head=-14)] if bas=='yer' else [f(hip=(0,88),torso=0),f(hip=(-22,80),torso=44,head=-12)]
    K+=[f(hip=(1,96),torso=-3,foot=(0,13,11),toe=36),dict(hip=(0,95),torso=-3,foot=(0,13,11),toe=36,hand=(13,106 if not kop else 118,z),elbow=(-.3,.4,1))]
    if not kop:K+=[donus(z)]+([onraf(M(ay,hip=(-9,79),torso=9))] if p=='bar' else [])   # bar dizler bükülmeden yakalanır
    K+=[son(M(ay,hip=(-13,70),torso=13))]+([son(M(ay,hip=(-22,44),torso=20 if not kop else 24,head=-8,knee=(1,0,.5)))] if tam else [])+[son(M(ay,hip=(0,88),torso=0))]
    if jerk:
        K+=[onraf(M(ay,hip=(-4,79),torso=1)),itis(dict(hip=(0,94),foot=(0,12,14),toe=30))[1]]
        K+=[kilit(dict(hip=(0,72),torso=2,foot=[(30,AN,9),(-38,13,-9)],toe=[0,52],knee=(1,-.1,.1)),27),kilit(dict(hip=(0,88),torso=0,foot=[(0,AN,12),(0,AN,-12)],toe=[0,0]),27)] if jerk=='split' else [kilit(M(ay,hip=(-6,80),torso=3),27),kilit(M(ay,hip=(0,88),torso=0),27)]
    if pres:K+=[*itis(M(ay,hip=(0,88))),M(ay,hip=(0,88),hand=(-1,192.5,27),elbow=(.2,-.6,.7))]
    m=len(K)-1;o=Anim(K,[bar(r=20) if p=='bar' else db(),floor(-55,50)],yaw=42,n=3*m)
    def bag(k,t):
        x=t*m;return sarkan(k) if x<=2+1e-6 else kilit(k) if kop and x>=4-1e-6 else k
    o.bag=bag;return o
def barsiz(k):
    """halter rafının geriye bükük bileğini kaldırır: dambıl, kettlebell ve topta bilek düz durur"""
    for q in('avuc','duz','parmak','elyon'):k.pop(q,None)
def thruster(p='bar'):
    a=squat('onbar');A,B=a.keys[1],a.keys[0];y=48
    if p!='bar':
        for k in(A,B):barsiz(k);S=mid(solve(k)['shL'],solve(k)['shR']);k.update(hand=(S[0]+8,S[1]+8,20) if p!='top' else (S[0]+20,S[1]-2,11),elbow=(.6,-1,.7) if p!='top' else (.1,-1,1.1))
    if p=='top':
        T=dict(hip=(0,88),foot=A['foot'],tout=14,hand=(12,190,11),elbow=(.2,-.6,.9))
        def top(J,t):
            x=t*6;h=add(mid(J['haL'],J['haR']),(3,6,0));d=(33,236,0);c=h if x<=2 or x>=4 else lerp(h,d,x-2) if x<3 else lerp(d,h,x-3);return [(4,[(4,[(c,12)])])]
        return don_(Anim([A,B,T,T,T,B,A],[top,floor(-45,50),box([(47,2,40),(47,2,-40),(47,262,40),(47,262,-40)],r=1.5,z=-1500)],yaw=44,n=24),3800)
    t=dict(hip=(0,88),foot=A['foot'],tout=14);C=M(t,hand=(0,192.5,27) if p=='bar' else (0,193,22),elbow=(.2,-.6,.7));ara=[itis(M(t,hip=(0,90)))[1]] if p=='bar' else [M(t,hand=(12,164,22),elbow=(.3,-1,.5))]
    return Anim([A,B,*ara,C],[bar(r=17) if p=='bar' else db(neu),floor()],yaw=44,n=12)
def burpee():
    g,sx=duzgovde();S=(sx,0);return Anim([dict(hip=(0,112),foot=(0,30,9),toe=50,arm=(170,8,176,4)),dict(hip=(0,98),foot=(0,14,9),toe=34,arm=(96,8,100,6)),dict(hip=(0,88),foot=(0,AN,9),toe=0,arm=(6,6,10,4)),dict(hip=(-20,40),torso=66,foot=(0,12,8),toe=30,duz=1,hand=(34,5,24),knee=(1,0,.05),elbow=(-1,0,.2)),dict(hip=(-18,58),torso=78,foot=(-52,15,8),toe=45,duz=1,hand=(34,5,23),knee=(1,-.1,.1),elbow=(-1,0,.2)),M({k:v for k,v in g.items()},hip=(g['hip'][0]+0,g['hip'][1]),duz=1,hand=(S[0]+2,5,19),elbow=(-1,0,.2)),M(govde(8),duz=1,hand=(S[0]+2,5,22),elbow=(-1,.3,.5))],[floor(-95,75)],yaw=28,n=24)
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
            f=J['an'+q];p=on_(f);al,_=kol(f);h=J['ha'+q];d=nrm(sub(h,(*P0,s*20)));o+=[(-4,[(4,[((f[0]+x,f[1]-AN-2,s*9+z),1.6) for x in(-9,17) for z in(-5,5)])]),('arka',[cubuk((*p,s*13),(*al,s*18),2,7),cubuk((*al,s*18),(*P0,s*20),2,7),cubuk((*P0,s*20),add(h,d,-7),1.9,7),cubuk(add(h,d,-7),add(h,d,9),1.7,4)])]
        return o
    return don_(Anim([K(i) for i in range(13)],[makine,sb(tup((50,76,-20),(50,76,20),2.2),tup((50,76,0),(58,3,0),2.8),tup((-55,2.6,0),(74,2.6,0),2.6),tup((-55,2.6,-22),(-55,2.6,22),2.4),tup((74,2.6,-22),(74,2.6,22),2.4),tup((50,76,0),(56,122,0),2),levha((56,126,0),(math.cos(1.2),math.sin(1.2),0),EN,9,13,1.6,4),disk((68,30,0),EN,24,9,7),disk((68,30,0),EN,15,11,4),*[disk((50,76,s*20),EN,4.4,4,7) for s in(1,-1)]),floor(-60,78)],yaw=32,n=24),1500)
def merdiven():
    """basamaklar aşağı akar; destek ayağı basan basamakla iner, öbürü iki üst basamağa çıkar"""
    R,Y,C=22,20,26;bas=lambda u:(u*R,C+u*Y);X=-5
    def ayak(s):   # s: 0 basış, 1.1 kalkış, 2 yeni basış
        s%=2
        if s<=1.1:x,y=bas(1-s);return (x+X,y+AN+1.5,0)
        N=[(*[v+w for v,w in zip(bas(-.1),(X,AN+1.5))],0),(-17,49,38),(-9,71,34),(12,72,12),(R+X,C+Y+AN+1.5,0)];v=(s-1.1)/.9*4;i=min(3,int(v));return lerp(N[i],N[i+1],v-i)
    def K(i):
        s=i/10;l,r=ayak(s),ayak(s+1);return dict(hip=(0,110+1.5*math.cos(2*math.pi*(s-.55))),torso=7,foot=[(l[0],l[1],9),(r[0],r[1],-9)],toe=[l[2],r[2]],tout=3,knee=(1,.1,.1),hand=(26,117,26),elbow=(-1,-.3,.2))
    def basamak(J,t):
        o=[]
        for k in range(-1,5):
            x,y=bas(max(-1,min(2,k-2*t)));o.append((-30-k,[(4,[((x+a,y,b),1.5) for a in(-10,10) for b in(-23,23)])]))
        return o
    yan=sb(*[p for s in(1,-1) for p in(tup((44,132,s*27),(8,102,s*27),2),tup((8,102,s*27),(8,3,s*27),2.2),tup((44,132,s*27),(62,3,s*27),2.2),tup((-32,2.6,s*27),(66,2.6,s*27),2.4))],tup((44,132,-27),(44,132,27),2),levha((47,143,0),(.3,.954,0),EN,10,18,1.6,4),tup((-32,2.6,-27),(-32,2.6,27),2.4),tup((66,2.6,-27),(66,2.6,27),2.4),*[levha((36,40,s*24.6),ILERI,YUKARI,24,36,1) for s in(1,-1)])
    return don_(Anim([K(i) for i in range(21)],[basamak,yan,floor(-45,75)],yaw=30,n=40),2600)
def kos(kind='kos',yaw=22):
    if kind in('elips','merdiven'):a=eliptik() if kind=='elips' else merdiven();a.el={'*':'notr' if kind=='elips' else 'ust'};return a
    P=[floor(-45,45)]
    f=dict(kos=((52,3,-34,2,60),(-34,3,-84,2,-10),12),diz=((96,3,2,2,92),(0,3,-2,2,90),2),yuru=((26,3,8,2,95),(-22,3,-32,2,50),3),merdiven=((62,3,4,2,92),(-6,3,-14,2,78),10),elips=((40,3,-14,2,74),(-14,3,-40,2,54),6))[kind];l,r,t=f
    arm1,arm2=((40,5,120,-6),(-50,8,40,2)) if kind!='yuru' else ((22,6,40,2),(-24,6,-6,3));y=84 if kind!='kos' else 88
    if kind=='elips':P=[lambda J,t:[('arka',[(3,[(J['an'+q],2.4),(add(J['an'+q],(20,-2,0)),2.4)]),(3,[(J['ha'+q],1.5),((58,40,14 if q=='L' else -14),1.5)])]) for q in 'LR'],floor(-60,70)];arm1,arm2=(56,5,96,2),(20,5,80,2)
    if kind=='merdiven':P=[box([(8,20,20),(8,20,-20),(34,20,20),(34,20,-20)],r=2,z='arka'),box([(-24,2,20),(-24,2,-20),(6,2,20),(6,2,-20)],r=2,z='arka'),floor(-40,50)]
    if kind=='kos':P=[box([(-60,1,22),(-60,1,-22),(60,1,22),(60,1,-22)],r=2,z=-1500),lambda J,t:[('arka',[(3,[((56,2,s*24),1.7),((66,112,s*24),1.7)]),(3,[((66,112,s*24),1.7),((36,100,s*24),1.7)])]) for s in(1,-1)]+[('arka',[(4,[((64,110,18),2.5),((64,110,-18),2.5),((69,124,18),2.5),((69,124,-18),2.5)])])]]
    if kind in('kos','yuru'):
        l,r,m,n=((27,3,1,2,93),(-20,3,-56,2,14),(6,3,-14,2,82),(30,3,-88,2,0)) if kind=='kos' else ((24,3,15,2,112),(-18,3,-34,2,44),(2,3,-7,2,92),(20,3,-38,2,48))
        a0=(0,8,40,2) if kind=='kos' else (0,7,14,3);K=[dict(torso=t,hip=(0,88),leg=[l,r],arm=[arm2,arm1]),dict(torso=t,hip=(0,88),leg=[m,n],arm=[a0,a0]),dict(torso=t,hip=(0,88),leg=[r,l],arm=[arm1,arm2]),dict(torso=t,hip=(0,88),leg=[n,m],arm=[a0,a0])]
        K=[yere(k,AN+(5 if kind=='kos' and i%2==0 else 2 if kind=='kos' else 0)) for i,k in enumerate(K)];o=don_(Anim(K+[K[0]],P,yaw=yaw+8,n=16),760 if kind=='kos' else 1150);o.bag=adim if kind=='yuru' else None;return o
    A=yere(dict(hip=(0,y),torso=t,leg=[l,r],arm=[arm2,arm1]));B=yere(dict(hip=(0,y),torso=t,leg=[r,l],arm=[arm1,arm2]));return Anim([A,B],P,yaw=yaw+8)
def tasi():
    a=kos('yuru',28)
    for k in a.keys:k['arm']=(0,8,2,6)
    a.props=[db((1,0,0)),floor(-45,45)];return a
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
    h=42;y=h+AN;C=dict(hip=(-46,66),torso=44,foot=(-24,AN,11),toe=0,arm=(-40,8,-20,4),knee=(1,0,.2));r=dict(arm=(4,15,8,11),knee=(1,0,.2));D=M(r,hip=(40,h+88),torso=0,foot=(42,y,11),toe=0)
    return don_(Anim([C,dict(hip=(-6,112),torso=14,foot=(8,62,11),toe=20,arm=(110,8,120,4),knee=(1,0,.2)),dict(hip=(26,h+66),torso=32,foot=(42,y,11),toe=0,arm=(60,8,80,4),knee=(1,0,.2)),D,D,
        M(r,hip=(30,h+85),torso=6,foot=[(42,y,11),(4,62,-11)],toe=[0,20]),M(r,hip=(-4,82),torso=10,foot=[(42,y,11),(-24,AN,-11)],toe=0),M(r,hip=(-16,87),torso=6,foot=[(6,62,11),(-24,AN,-11)],toe=[20,0]),M(r,hip=(-24,88),torso=0,foot=(-24,AN,11),toe=0),C],
        [box([(18,h-3,24),(18,h-3,-24),(66,h-3,24),(66,h-3,-24),(18,2,24),(18,2,-24),(66,2,24),(66,2,-24)],r=2,z='arka'),floor(-70,80)],yaw=32,n=36),6500)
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
    kn=(.2,1,.1);L=(38,AN,14);R=(82,6.6,-14);e=(-16,5,-38)
    K=[dict(hip=(0,10),torso=-90,foot=[L,R],toe=[0,-60],knee=kn,duz=[0,1],hand=[0,(-11,5,-53)],elbow=(0,-1,.4)),
       dict(hip=(0,10),torso=-58,lean=-9,foot=[L,R],toe=[0,-60],knee=kn,duz=[0,1],hand=[0,e],elbow=[(0,-1,.4),(-.5,-1,.2)]),
       dict(hip=(0,10),torso=-30,foot=[L,R],toe=[0,-60],knee=kn,duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(8,28),torso=-54,lean=-8,foot=[L,R],toe=[0,-50],knee=kn,duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(2,46.6),torso=-24,lean=-58,lean0=-46,foot=[L,(-34,9,-14)],toe=[0,60],knee=[(.6,1,.2),(1,-.8,.1)],duz=[0,1],hand=[0,e],elbow=(-1,0,.3)),
       dict(hip=(4,49),torso=4,foot=[L,(-34,9,-11)],toe=[0,60],knee=[(1,.4,.1),(1,-.6,.1)],hand=[0,(10,44,-28)],elbow=(-.6,-1,.4)),
       dict(hip=(38,88),torso=0,foot=[L,(38,AN,-11)],toe=0,knee=(1,0,.1),hand=[0,(42,79,-24)],elbow=(-.4,-1,.4))]
    ust=lambda k:M(k,hand=[add(omuz_(k)['shL'],(0,KOL,0)),k['hand'][1]])
    K.insert(4,dict(hip=(6,34),torso=-40,lean=-32,lean0=-24,foot=[L,(26,13,-15)],toe=[0,10],knee=[(.4,1,.2),(.6,.6,-.4)],duz=[0,1],hand=[0,e],elbow=(-1,0,.3)))
    for k in K:k['hand'][0]=(0,0,0);k['parmak']=[(1,0,0),(-.3,0,1)]   # destek elinin parmakları yana bakar
    K=[ust(k) for k in K];o=Anim(K+K[-2::-1],[kb('L',lambda J,q:add(nrm(sub(J['el'+q],J['ha'+q])),(-.5,0,.6))),floor(-85,95)],yaw=40,n=42);o.bag=lambda k,t:ust(k);return don_(o,14000)
def landmine(diz=False):
    """çubuğun ucu sabit yayda döner"""
    k=dict(hip=(0,88),torso=6) if not diz else dict(hip=(0,47),torso=4,foot=[(-34,8,11),(28,AN,-11)],toe=[50,0],knee=(1,-.2,.1));y=0 if not diz else -41;z=5 if not diz else 14
    x0,y0=20,126+y+(2 if diz else 0);R=math.hypot(150-x0,y0-5);a0=math.degrees(math.atan2(y0-5,150-x0));a1=60 if not diz else 52
    H=lambda t:(150-R*math.cos(rad(a0+(a1-a0)*t)),5+R*math.sin(rad(a0+(a1-a0)*t)),z);G=lambda k,t:M(k,hand=[H(t),(H(t)[0],H(t)[1],-z)] if not diz else [H(t),(18,53,-12)],elbow=(.1,-1,.4) if not diz else [(.1,-1,.4),(-1,0,-.5)],**({} if not diz else dict(duz=[0,1],parmak=(1,-.1,-.15),elyon=(0,-1,0))))   # boş el uylukta
    o=Anim([G(k,0),G(M(k,torso=14),1)],[lambda J,t:[('arka',[(3,[((150,5,0),1.6),(J['haL'],1.6)]),(4,ring(add(J['haL'],sub((150,5,0),J['haL']),.14),13,sub((150,5,0),J['haL'])))])],floor(-45,155)],yaw=30);o.bag=G;return o
def tershiper():
    k=dict(hip=(0,97),torso=88,head=-12,hand=(56,83,18),elbow=(-.2,-1,.4));return Anim([M(k,leg=(8,4,2,2,80)),M(k,leg=(-88,4,-90,2,-10))],[bench(13,66,85),floor(-90,80)],yaw=32)
def tibialis():
    k=dict(hip=(-22,86),torso=0,foot=(4,AN,11),arm=(0,8,4,4),knee=(1,0,.1));return Anim([M(k,toe=0),M(k,toe=-38)],[box([(-34,2,34),(-34,2,-34),(-34,160,34),(-34,160,-34)],r=1.5,z=-1500),floor(-32,50)],yaw=42)
def egikmekik(don_=0):
    k=TERSBACAK
    def K(t,c,w=0):
        return elbasta(M(k,torso=t,curl=c,head=8,twist=w),12.5)
    o=Anim([K(-108,2),K(-62,34,don_)],[*tersehpa(-18),floor(-85,80)],yaw=-32);o.bag=lambda k,t:K(lerp(-108,-62,t),lerp(2,34,t),lerp(0,don_,t));return o
def lsit():b=lambda J,t:[(-8*s,[(3,[((-14,22,s*25),1.6),((22,22,s*25),1.6)]),(3,[((-9,1,s*25),1.4),((-9,22,s*25),1.4)]),(3,[((17,1,s*25),1.4),((17,22,s*25),1.4)])]) for s in(1,-1)];return Anim([dict(hip=(-2,12),torso=4,hand=(4,22,25),elbow=(-1,0,.5),leg=(88,4,88,2,165)),dict(hip=(-4,37.6),torso=5,shrug=-3,hand=(4,22,25),elbow=(-1,0,.5),leg=(94,4,92,2,165))],[b,floor(-45,100)],yaw=-35)
def ejder():
    def K(t):h=(-38-46*math.sin(rad(t)),53+4*max(0,min(1,(-t-94)/60))-46*math.cos(rad(t)));return dict(hip=h,torso=t,head=(-72 if t<-120 else -88+16*max(0,min(1,(-t-90)/30)))-t,hand=(-80,43,16.6),elbow=(-.2,1,.6),leg=(-t,3,-t,2,75-t))
    o=Anim([K(-148),K(-126),K(-104)],[bench(-94,20,42),floor(-96,100)],yaw=-32);o.el={'*':'kavra'};return o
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
def direk(x,z,y=150):
    """tutunulan dik boru"""
    return lambda J,t:[('arka',[(3,[((x,1,z),1.7),((x,y,z),1.7)]),(3,[((x-14,1.4,z),1.7),((x+14,1.4,z),1.7)]),(3,[((x,1.4,z-14),1.7),((x,1.4,z+14),1.7)])])]
def esneme(ad):
    std=dict(hip=(0,89));r=(2,8,4,6);F=floor
    if ad=='gogus':
        k=dict(hip=(0,88),foot=[(-8,AN,9),(18,AN,-9)]);D1=[(20,88,150,40),r];p=box([(9,2,44),(9,170,44),(17,2,44),(17,170,44)],r=2,z='arka');A=M(k,arm=[(4,86,176,4),r]);J=solve(A);B=M(k,hip=(6,88),twist=28);S=solve(M(B,arm=r));return esne(A,M(B,hand=[J['haL'],S['haR']],elbow=[nrm(sub(J['elL'],S['shL'])),(-1,0,.2)]),yaw=-55,P=[p,F()])
    if ad=='capraz':
        L_=[(88,4,88,2),(84,-38,84,-46)];J=solve(M(std,arm=[L_[1],r]));p=lerp(J['shL'],J['elL'],.86);return esne(M(std,arm=[L_[0],r]),M(std,arm=[L_[1],kolaci(solve(M(std,hand=[J['haL'],(p[0]+4.6,p[1]-1,p[2]+3)],elbow=[(0,-1,0),(.5,-1,-.35)])))[1]]),yaw=-40)   # öbür el dirseğin hemen üstünden çeker
    if ad=='triceps':
        def K(y,p):A=M(std,hand=[(-15,y,-2),(9,79,-24)],elbow=[p,(-1,0,-.2)]);e=solve(A)['elL'];return M(A,hand=[A['hand'][0],(e[0]-4,e[1]+1,e[2]-5)],elbow=[p,(-1,.7,-.3)])
        return esne(K(140,(.5,1,.7)),K(130,(-.1,1,.1)),yaw=135)
    if ad=='yan':
        return esne(M(std,arm=[(4,168,4,176),r]),M(std,lean=-26,arm=[(6,196,6,210),(2,8,4,6)]),yaw=-80)
    if ad=='cocuk':
        return esne(dict(hip=(-14,48),torso=84,duz=1,hand=(36,5,16),leg=(0,6,-90,2,-10),elbow=(-1,0,.2)),dict(hip=(-46,24),torso=80,curl=16,head=8,duz=1,hand=(52,5,15),elbow=(0,0,1),leg=(62,14,-90,-4,-20)),yaw=32,P=[F(-80,85)],bag=basma)
    if ad=='kobra':
        return esne(dict(hip=(0,14),torso=90,head=-14,duz=1,hand=(34,5,24),elbow=(-1,.7,.3),leg=(-82,4,-88,3,-20)),dict(hip=(0,13.4),torso=66,curl=-34,head=-8,duz=1,hand=(34,5,20),elbow=(-1,.1,.3),leg=(-85,4,-88,3,-20)),yaw=-30,P=[F(-95,75)])
    if ad=='onbacak':
        k=dict(hip=(0,89.6),torso=2,shrug=-3,duz=[1,0],avuc=(0,0,0));d=(0,3,0,2,90);T=(24,112,-32)
        def tut(q):   # avuç, kalçaya çekilen ayağın sırtında; parmaklar içe dolanır. bilek -> (yer, ayağın sırtının yönü)
            J=solve(q);v=nrm(sub(J['toL'],J['hlL']));s=nrm(sub(J['anL'],J['knL']));n=nrm(sub(tuple(x*dot(s,v) for x in v),s));return add(add(add(J['anL'],v,5),n,5.2),(0,0,1),7),n
        S1,S2=(3,2,-155,2,-113),(-14,2,-170,2,-128);A,B=[M(k,leg=[s,d],arm=(0,5,4,4)) for s in(S1,S2)];Q=lambda q,t:(lambda h:M({x:y for x,y in q.items() if x!='arm'},hand=[h[0],T],parmak=(h[1][0]*.15,h[1][1]*.15,-1),elyon=tuple(-x for x in h[1]),elbow=[(-1,0,.3),(-.3,-1,-.3)]))(tut(M(k,leg=[lerp(S1,S2,t),d],arm=(0,5,4,4))));o=esne(Q(A,0),Q(B,1),yaw=42,P=[direk(24,-32),floor(-55,60)],bag=Q);o.el={'L':'gevsek'};return o
    if ad=='kalcabukucu':
        k=dict(foot=[(-52,8,9),(30,AN,-9)],toe=[80,0],knee=(1,-.4,.05),hand=[(20,56,-6),(26,56,-12)],elbow=(-.2,-.4,1));k=dict(foot=[(-54,8,9),(30,AN,-9)],toe=[80,0],knee=(1,-.5,.05),arm=[(20,10,60,-30),(20,10,60,-30)]);return esne(M(k,hip=(-10,47.3)),M(k,hip=(8,41.5),torso=4,curl=-10),yaw=35,P=[F(-80,55)])
    if ad=='uzan':
        return esne(std,dict(hip=(-14,88),torso=109,curl=24,head=20,arm=(-4,4,-2,2),knee=(1,0,.1)),yaw=38)
    if ad=='oturuzan':
        k=dict(hip=(0,10),foot=(82,5.7,9),knee=(0,1,.1),toe=-80);return esne(M(k,torso=0,arm=(50,8,70,2)),M(k,torso=36,curl=26,head=10,hand=(74,22,10),elbow=(0,-.6,1)),yaw=32,P=[F(-35,105)])
    if ad=='kelebek':
        k=dict(hip=(0,10),foot=(30,4,3),tout=0,hand=(33,7.5,4));return esne(M(k,torso=10,curl=4,foot=(30,5.6,3),knee=(.1,1,1),elbow=(-.1,-.1,1)),M(k,torso=26,curl=8,knee=(.1,.12,1),elbow=(-.1,-.1,1)),yaw=-52,P=[F(-35,55,60)])
    if ad=='dort4':
        k=dict(hip=(0,10),torso=-90,head=6);A=M(k,curl=22,head=12,foot=[(30,AN,9),(24,38,14)],knee=[(.2,1,.1),(.4,1,-1)]);B=M(k,leg=[(170,4,84,3,165),(162,52,70,-78,160)]);o=esne(A,B,yaw=35,P=[F(-85,60)])
        def bilek4(k,t):  # sağ bilek hep sol dizin hemen üstünde
            J=solve(k);u=nrm(sub(J['hiL'],J['knL']));n=nrm(sub(J['anL'],J['knL']));n=nrm(sub(tuple(-x for x in n),tuple(x*-dot(n,u) for x in u)));p=add(add(J['knL'],u,9),n,10);w=nrm((-u[1],u[0],0));h=add(add(J['knL'],u,lerp(24,18,t)),w,9);return M(k,foot=[k['foot'][0] if isinstance(k['foot'],list) else k['foot'],(p[0],p[1],p[2]+3)],knee=[pr(1,k['knee']),(.3,.5,1.6)],toe=[-52*min(1,1.6*t),-60],duz=1,avuc=(0,0,0),parmak=(.5,.2,-1),elyon=(-w[0],-w[1],0),hand=[(h[0],h[1],h[2]+7),(h[0],h[1],h[2]-6)],elbow=(-.2,.35,1))   # eller sol uyluğun arkasında
        o.bag=bilek4;return o
    if ad=='guvercin':
        k=dict(leg=[(75.5,34,24,-86.5,88),(-79.5,3,-87,2,-10)]);return esne(M(k,hip=(0,15),torso=38,curl=-24,duz=1,hand=(5,5,37),elbow=(-1,0,.4)),M(k,hip=(0,14.6),torso=66,curl=14,head=8,duz=1,hand=(66,5,16),elbow=(0,.1,1)),yaw=30,P=[F(-95,75)])
    if ad in('baldir','soleus'):
        b=ad=='soleus';k=dict(foot=[(-48 if not b else -26,AN,9),(4,AN,-9)],tout=0,duz=1,avuc=(-.8,-3,0),parmak=(0,1,.1),elyon=(1,0,0),hand=(46,132,17),elbow=(-.3,-1,.4),knee=(1,0,.05));return esne(M(k,hip=(-20 if not b else -14,84 if not b else 84),torso=6),M(k,hip=(-4 if not b else -4,80 if not b else 75),torso=18 if not b else 8),yaw=35,P=[box([(50,2,40),(50,2,-40),(50,165,40),(50,165,-40)],r=1.5,z='arka'),F(-65,48)])
    if ad=='beldon':
        return esne(yerkol(dict(hip=(0,12.5),torso=-91,foot=(40,52,6),knee=(0,1,0),toe=-62,tout=0),86),yerkol(dict(hip=(0,18),torso=-98.5,head=7,hipaxis=(0,-.966,.26),foot=[(42.7,5,44),(42.2,14,43)],knee=[(-19.4,.4,21),(-19.1,-.4,-18.5)],toe=-12,tout=[75,-75]),86),yaw=-24,pitch=40,P=[F(-75,60,75)])   # kollar yerde açık, dizler birlikte yana iner
    if ad=='dizgogus':
        k=dict(hip=(0,10),torso=-90)
        def sar(k,t):   # avuçlar dizin hemen altında kavalın önünde
            J=solve(k);h=lerp(J['knL'],J['anL'],.2);u=nrm(sub(J['anL'],J['knL']));n=nrm(cross(u,(0,0,1)));n=n if dot(n,sub(J['knL'],J['hiL']))>0 else tuple(-x for x in n);h=add(h,n,5)
            return M(k,hand=(h[0],h[1],h[2]+3),elbow=(-.1,.1,1),duz=1,avuc=(0,0,0),parmak=(u[0]*.35-n[0]*.25,u[1]*.35-n[1]*.25,-1),elyon=(-n[0],-n[1],-.25))
        o=esne(M(k,curl=8,leg=(196,7,52,3,135)),M(k,leg=(222,8,60,3,140)),yaw=35,P=[F(-85,60)],bag=sar);o.el={'*':'gevsek'};return o
    if ad=='boyunyan':
        e=dict(avuc=(0,0,0),parmak=(0,-.17,-.98),elyon=(0,-.98,-.17));o=esne(M(std,arm=[r,r]),M(std,headlean=-20,hand=[(4,79,24),(20,150,-54)],elbow=[(-1,0,.2),(-.4,-.3,1)],duz=[0,.6],**e),M(std,headlean=-40,hand=[(4,79,24),(1,167,-16)],elbow=[(-1,0,.2),(-.1,.35,1)],duz=[0,1],**e),yaw=-80);o.el={'*':'gevsek'};return o   # avuç başın tepesinde, parmaklar öbür yana uzanır
    if ad=='bilek':
        return bilekcek(80)
    if ad=='derin':
        k=dict(foot=(0,AN,20),tout=24,knee=(1,0,1));return esne(M(k,hip=(0,87),arm=(40,6,110,-20)),M(k,hip=(-20,32),torso=26,head=-8,hand=(26,58,2),elbow=(0,-.4,1)),yaw=-45)
    if ad=='dunya':
        k=dict(foot=[(36,AN,23),(-90,14.5,-8)],toe=[0,62],knee=[(1,0,.35),(1,-.1,.1)]);return esne(M(k,hip=(-14,40),torso=70,head=-14,duz=[1,1],hand=[(40,5,-2),(38,5,-20)],elbow=(-1,0,.2)),M(k,hip=(-14,40.5),torso=62,twist=-26,duz=[0,1],hand=[(40,66,66),(38,5,-20)],elbow=(-1,0,.2)),M(k,hip=(-14,41),torso=56,twist=-58,duz=[0,1],hand=[(36,141,2),(38,5,-20)],elbow=(-1,0,.2)),yaw=-28,P=[F(-95,75)])
    if ad=='torasik':
        k=dict(hip=(-14,48),leg=(0,3,-90,2,-10),duz=[0,1],hand=[(30,60,12),(34,5,-16)],elbow=[(0,-1,.4),(-1,0,-.2)])
        def G(q,t):   # el hep başın arkasında, dirsek gövdeyle döner
            J=omuz_(q);a=nrm(sub(J['shL'],J['shR']));u=nrm(sub(J['nek'],J['wai']));b=nrm(cross(a,u));c=mid(J['he1'],J['he2']);return M(q,hand=[add(add(c,a,9.5),b,4.5),q['hand'][1]],elbow=[add(a,u,.25),(-1,0,-.2)])
        return esne(*[G(M(k,torso=t,twist=w),0) for t,w in((80,26),(68,-56))],yaw=-30,P=[F(-75,60)],bag=G)
    if ad=='kopek':
        return esne(dict(hip=(-14,48),torso=84,duz=1,hand=(40,5,17),elbow=(-1,0,.2),foot=(-58,12,9),toe=60,knee=(1,-1,0)),dict(hip=(-12,82),torso=130,head=6,duz=1,hand=(46,5,17),elbow=(0,0,1),foot=(-52,8,9),toe=14,knee=(1,0,.1)),yaw=30,P=[F(-75,75)])
    if ad=='gecirme':
        return esne(M(std,arm=(20,34,20,34)),M(std,arm=(180,34,180,34)),M(std,arm=(322,36,322,36)),yaw=-45,P=[lambda J,t:[(('on' if t<.5 else 'arka'),[(3,[(add(J['haL'],(0,0,10)),1.1),(add(J['haR'],(0,0,-10)),1.1)])])],F()],n=12)
    if ad=='sallama':
        k=dict(hip=(0,89.6),hand=[(4,79,24),(30,110,-36)],elbow=(-.4,-1,.4));o=esne(M(k,torso=8,leg=[(-34,3,-46,2,40),(0,3,0,2,90)]),M(k,torso=2,leg=[(12,3,-12,2,85),(0,3,0,2,90)]),M(k,torso=-4,leg=[(62,3,54,2,140),(0,3,0,2,90)]),yaw=30,P=[post(30,150,-40),F()]);o.el={'R':'notr'};return o
    if ad=='kolcevir':
        return don_(esne(*[M(std,arm=(a,w,a,w)) for a,w in[(30*i,60) for i in range(13)]],yaw=-35,n=24),1800)
    raise KeyError(ad)
