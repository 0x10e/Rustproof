"""Makineler: boyalı iskelet, ağırlık yığını, kol ve makara. Eldeki kulp gerçek bir milin çevresinde yay çizer, ağırlık onunla kalkar."""
from anims2 import *
# ---- hareketi mile bağlayan yardımcılar ----
def _es(v):return v if isinstance(v,list) else [v,yanlis(v)]
def yay(a,P,uc='hand'):
    """eller (ya da ayaklar) P=(x,y) milinin çevresinde yay çizer; anahtarlardaki yerler uçlardır"""
    K=a.keys;eski=a.bag
    def n(p,q,u):
        c=lambda v:(math.hypot(v[0]-P[0],v[1]-P[1]),math.atan2(v[1]-P[1],v[0]-P[0]));(r0,a0),(r1,a1)=c(p),c(q);d=(a1-a0+math.pi)%(2*math.pi)-math.pi;r=r0+(r1-r0)*u;f=a0+d*u;return (P[0]+r*math.cos(f),P[1]+r*math.sin(f),p[2]+(q[2]-p[2])*u)
    def b(k,t):
        k=eski(k,t) if eski else k;m=len(K)-1;x=t*m;i=min(int(x),m-1);return M(k,**{uc:[n(p,q,x-i) for p,q in zip(_es(K[i][uc]),_es(K[i+1][uc]))]})
    a.bag=b;a.sabitel=True;return a
def milli(a):a.sabitel=True;return a   # eller makinenin kolunda: kürek kemiği dönerken kulp yerinden oynamaz
def daire(P,h,x=None,y=None):
    """h noktasının P çevresindeki dairesinde verilen x'e (ya da y'ye) düşen nokta"""
    r=math.hypot(h[0]-P[0],h[1]-P[1])
    if x is not None:return (x,P[1]+math.copysign(math.sqrt(max(0,r*r-(x-P[0])**2)),h[1]-P[1]))
    return (P[0]+math.copysign(math.sqrt(max(0,r*r-(y-P[1])**2)),h[0]-P[0]),y)
def mil(p,q,x=None,y=None):
    """iki uca da eşit uzaklıktaki mil: x ya da y verilir, öteki bulunur"""
    a,b=2*(q[0]-p[0]),2*(q[1]-p[1]);c=q[0]**2+q[1]**2-p[0]**2-p[1]**2;return (x,(c-a*x)/b) if x is not None else ((c-b*y)/a,y)
def kollar(P,zd=33,grip='yatay',g=(0,1,0),taraf='LR',plaka=None,bos=None):
    """milden kulpa inen kollar. yatay: kulp yana uzanır; dik: kulp g yönünde. plaka: (kol boyunca oran, yarıçap)"""
    def f(J,t):
        o=[]
        for q in taraf:
            s=1 if q=='L' else -1;h=bos if bos and q=='R' else J['ha'+q];M_=(P[0],P[1],s*zd)
            if grip=='yatay':e=(h[0],h[1],s*zd);o+=[tup(M_,e,2.1),cubuk(e,(h[0],h[1],h[2]-s*6.5),1.6)]
            else:a_,b_=add(h,g,-6.5),add(h,g,7);e=(b_[0],b_[1],s*zd);o+=[tup(M_,e,2.1),cubuk(a_,b_,1.6),cubuk(b_,e,1.5)]
            if plaka:
                c=lerp(M_,e,plaka[0])
                if plaka[0]<0:o.append(tup(add(c,nrm(sub(c,M_)),4),M_,2.1))
                o+=[disk((c[0],c[1],s*(zd+5.4)),EN,plaka[1],3.4,8),disk((c[0],c[1],s*(zd+9.2)),EN,plaka[1],3.4,8),cubuk(c,(c[0],c[1],s*(zd+13)),2.3)]
        return [(3,o)]
    return f
def arka(x,y,P,zd,yig=-64,bag_=None):
    """sırtlığın arkasındaki direk, mili taşıyan köprü ve yığına giden kablo"""
    o=[tup((x,3,0),(x,y,0),2.8),tup((P[0],P[1],-zd-2),(P[0],P[1],zd+2),2.6),tup((x,3,-20),(x,3,20),2.6)]
    if abs(P[0]-x)>3:o.append(tup((x,P[1] if bag_ is None else bag_,0),(P[0],P[1],0),2.8))
    if yig:o+=[tup((x,y,0),(yig,y,0),2),cubuk((yig,y,0),(yig,102,0),.5)]
    return sb(*o)
# ---- göğüs ----
def makpress(ac=0,plakali=False):
    P,h0,x1={0:((6,172),(14,88),47),1:((-18,158),(14,92),43),-1:((14,14),(15,82),45)}[ac];h1=daire(P,h0,x=x1);k=M(SEAT,hip=(0,51),torso=-8);x=-48
    a=Anim([M(k,hand=(*h0,29),elbow=(-.8,-.5,.9)),M(k,hand=(*h1,22),elbow=(-.4,-.6,1))],[kollar(P,35,plaka=(.42,15) if plakali else None),koltuk(-12,20,sirt=(62,82)),*(yigin(-64) if not plakali else []),floor(-70,55)],yaw=60)
    ust=[tup((x,3,0),(x,P[1]+4,0),2.8),tup((x,P[1]+3,0),(P[0],P[1]+3,0),2.8),tup((P[0],P[1],-37),(P[0],P[1],37),2.6)] if ac>=0 else [tup((14,5,-37),(14,5,37),2.6),tup((14,3,35),(14,14,35),2.4),tup((14,3,-35),(14,14,-35),2.4)]
    if ac>=0 and not plakali:ust+=[cubuk((-64,P[1]+6,0),(-64,102,0),.5),tup((-64,P[1]+6,0),(x,P[1]+6,0),2)]
    if plakali:ust.append(tup((x,3,-24),(x,3,24),2.6))
    if ac<0 and not plakali:a.props.append(bagla(-64,(14,14,30),-38))
    a.props.insert(1,sb(*ust));return yay(a,P)
def tekmakpress():
    a=makpress();A,B=a.keys;h=A['hand'];e=A['elbow'];a.keys[:]=[M(A,hand=[h,yanlis(h)],elbow=[e,e]),M(B,hand=[B['hand'],yanlis(h)],elbow=[B['elbow'],e])];return a
def kelebek(ters=False):
    """pec deck: kollar omuz hizasındaki dik millerin çevresinde döner. ters: göğüs yastığa dayalı, kollar geriye açılır"""
    k=M(SEAT,hip=(0,51));a,b=((90,82,90,60),(90,3,90,-19)) if not ters else ((90,4,90,-2),(90,82,90,74));Y=148
    A=[solve(M(k,arm=v))['haL'] for v in(a,b)];R=sum(math.hypot(h[0],h[2]-18) for h in A)/2
    def kol(J,t):
        o=[]
        for q in 'LR':
            s=1 if q=='L' else -1;h=J['ha'+q];M_=(0,Y,s*18);e=add(M_,nrm((h[0],0,h[2]-s*18)),R);h=(e[0],h[1],e[2]);o+=[tup(M_,e,2),tup(add(e,(0,1.9,0)),(h[0],h[1]+9,h[2]),1.9),cubuk((h[0],h[1]-8,h[2]),(h[0],h[1]+10,h[2]),1.7),disk((0,Y-.5,s*18),YUKARI,5.5,6,7)]
        return [(3,o)]
    x=-34 if not ters else 32;g=[tup((x,3,0),(x,Y+7,0),2.8),tup((x,Y+6,0),(0,Y+6,0),2.8),tup((0,Y+6,-22),(0,Y+6,22),2.8),tup((x,3,-20),(x,3,20),2.6),tup((x,Y+6,0),(x*1.9,Y+6,0),2)]
    if ters:g+=[yas((13.5,78,0),YUKARI,EN,16,11,3),tup((16,78,0),(32,78,0),2.2)]
    return milli(Anim([M(k,arm=a),M(k,arm=b)],[kol,koltuk(-12,20,sirt=(60,88) if not ters else None,on=24 if not ters else 32),sb(*g,tup((x*1.9,2.6,0),(x,2.6,0))),*yigin(x*1.9,kalk=26),baglust(x*1.9,(0,Y),Y-.5,26,23),floor(-70,55) if not ters else floor(-50,80)],yaw=48 if not ters else 45))
def pec():return kelebek()
def dipsmak():
    k=M(SEAT,hip=(0,51));P=(-46,60);h0=(7,68);h1=daire(P,h0,y=42);a=Anim([M(k,torso=4,hand=(*h0,26),elbow=(-1,.1,.4)),M(k,torso=6,hand=(*h1,26),elbow=(-1,.1,.4))],[kollar(P,33,'dik',(-1,0,0)),koltuk(-14,20,sirt=(50,92)),arka(-46,118,P,33),*yigin(-64),floor(-70,45)],yaw=46);return yay(a,P)
# ---- sırt ----
def ayaklik(x=62,y=22,z=0,egim=50,hu=13,hv=21):
    """ayak bileği (x,y) olan ayağın tabanına oturan levha; egim: yerle açısı"""
    f=(math.cos(rad(egim)),math.sin(rad(egim)),0);n=(f[1],-f[0],0);return levha(add(add((x,y,z),n,7.2),f,5),f,EN,hu,hv)
def cekis(x0=-30,x1=6):
    """alttan çekiş istasyonu: alçak oturak ve ayaklık"""
    return sb(yas(((x0+x1)/2,13,0),ILERI,EN,(x1-x0)/2,14),tup((x0+6,3,0),(x0+6,10,0),2.4),tup((x1-4,3,0),(x1-4,10,0),2.4),tup((x0-4,2.6,0),(124,2.6,0),2.6),tup((x0+2,2.6,-18),(x0+2,2.6,18),2.4),ayaklik(),tup((69,3,-14),(69,18,-14),2),tup((69,3,14),(69,18,14),2),tup((69,3,-16),(69,3,16),2.2))
CEKIS=dict(hip=(-12,24),foot=(62,22,10),knee=(.2,1,.1),toe=-50)
def cablerow(w=8,yaw=36):
    el=(-1,-.3,.1) if w<18 else (-.8,.2,1);return Anim([M(CEKIS,torso=8,hand=(50,60,w),elbow=el),M(CEKIS,torso=-6,hand=(5,47,w+3) if w<18 else (6,58,w+2),elbow=el)],[cable((130,50,0)),cekis(),floor(-35,90)],yaw=yaw)
def tekcablerow():
    r=(29,45.5,-13);return Anim([M(CEKIS,torso=6,hand=[(50,60,12),r],elbow=[(-1,-.3,.1),(-.3,-1,.2)]),M(CEKIS,torso=-4,hand=[(0,48,21),r],elbow=[(-1,-.1,.1),(-.3,-1,.2)])],[cable((130,50,8),to='L'),cekis(),floor(-35,90)],yaw=36)
def makinerow(genis=False,tek=False):
    """göğüs yastığa dayalı çekiş; mil aşağıda, kulplar dik (geniş tutuşta yatay)"""
    k=M(SEAT,hip=(-4,51),torso=2);w=(18,24) if not genis else (30,38);P=(58,20);h0=(56,97);h1=daire(P,h0,x=20 if not genis else 22);e0,e1=((-.4,-1,.4),(-1,-.4,.6)) if not genis else ((-.3,-.3,1),(-.6,.1,1))
    A,B=M(k,hand=(*h0,w[0]),elbow=e0),M(k,torso=0,hand=(*h1,w[1]),elbow=e1);zd=33 if not genis else 47
    if tek:A,B=M(A,hand=_es(A['hand']),elbow=[e0,e0]),M(B,torso=0,twist=6,hand=[B['hand'],yanlis(A['hand'])],elbow=[e1,e0])
    a=Anim([A,B],[kollar(P,zd,'dik',(0,-1,0)) if not genis else kollar(P,zd),koltuk(-20,14,on=58),sb(yas((16.5,86,0),YUKARI,EN,15,12,3),tup((20,86,0),(42,86,0),2.2),tup((42,3,0),(42,90,0),2.8),tup((58,20,-zd-2),(58,20,zd+2),2.4),tup((58,3,-18),(58,20,-18),2.4),tup((58,3,18),(58,20,18),2.4),tup((42,60,0),(80,60,0),2.2)),*yigin(82,kalk=22),floor(-40,92)],yaw=36);return yay(a,P)
def yuksekrow():
    """high row: kollar önde yukarıdan göğsün yanına iner"""
    k=M(SEAT,hip=(-4,51),torso=6);h0,h1=(46,138),(12,94);P=mil(h0,h1,x=80);a=Anim([M(k,hand=(*h0,22),elbow=(-.2,-1,.5)),M(k,torso=2,hand=(*h1,27),elbow=(-1,-.8,.5))],[kollar(P,36,plaka=(-.36,15)),koltuk(-20,14,on=52),sb(yas((17.5,86,0),YUKARI,EN,15,12,3),tup((21,86,0),(52,86,0),2.2),tup((52,3,0),(52,90,0),2.8),tup((52,P[1],0),(P[0],P[1],0),2.6),tup((P[0],P[1],-38),(P[0],P[1],38),2.6),tup((P[0],3,0),(P[0],P[1],0),2.8),tup((P[0],3,-26),(P[0],3,26),2.6),tup((52,3,0),(P[0],3,0),2.6),merdane((24,64.8),-17,17,4.6),tup((26,64.8,0),(52,62.5,0),2)),floor(-40,115)],yaw=38);return yay(a,P)
def alcakrow():
    """low row: kollar tepedeki milden dik sarkar, kulplar geriye ve yukarı gelir, plakalar yükselir"""
    k=M(SEAT,hip=(-4,51),torso=4);h0,h1=(49,68),(7,82);P=mil(h0,h1,x=53);a=Anim([M(k,hand=(*h0,20),elbow=(-.4,-1,.3)),M(k,torso=0,hand=(*h1,25),elbow=(-1,-.1,.4))],[kollar(P,38,plaka=(.45,15)),koltuk(-20,14,on=62),sb(yas((16.5,88,0),YUKARI,EN,14,12,3),tup((20,88,0),(62,88,0),2.2),tup((62,3,0),(62,P[1],0),2.8),tup((62,P[1],0),(P[0],P[1],0),2.8),tup((P[0],P[1],-40),(P[0],P[1],40),2.6),tup((62,3,-26),(62,3,26),2.6)),floor(-40,80)],yaw=38);return yay(a,P)
def latkule(F=(14,207),kalk=46,kol=62):
    """lat pulldown çerçevesi: tepe kolu, uyluk ruloları, oturak"""
    x,y=F;o=[tup((kol,3,0),(kol,y+8,0),2.8),tup((kol+18,y+7,0),(x-4,y+7,0),2.8),disk((x+3,y+1,0),EN,4.8,2.4,3),tup((x+3,y+7,0),(x+3,y+1,0),1.4),merdane((24,64.8),-17,17,4.8),tup((26,64.8,0),(kol,62.5,0),2.2),tup((kol,3,-22),(kol,3,22),2.6)]
    return [koltuk(-16,18,41,on=kol),sb(*o),*yigin(kol+18,kalk=kalk,tepe=y+4)]
def pulldown(w=34,p='bar',tek=False,yaw=142,arka=False,notr=False,ters=False):
    k=M(SEAT,hip=(0,50),foot=(36,AN,12));top=(14,152,w);bot=(16,92,w-1) if not arka else (-8,104,w)
    A,B=M(k,torso=-2,hand=top,elbow=(-.1,-1,.7)),M(k,torso=-12 if not arka else 8,hand=bot,elbow=(-.3,-1,.6))
    if ters:A['elbow'],B['elbow']=(.6,-1,0),(-.2,-1,0)   # avuçlar kendine bakarken dirsekler gövdenin yanından iner
    if tek:yaw=48;r=(30,62,-14);A,B=M(k,torso=-2,hand=[(14,152,12),r],elbow=(-.1,-1,.3)),M(k,torso=-6,hand=[(10,94,18),r],elbow=(-.4,-1,.2))
    ip=lambda J,c:('arka',[cubuk((14,207,0),c,.5)])
    if tek:q=lambda J,t:[ip(J,J['haL'])]
    elif notr:q=lambda J,t:(lambda c:[ip(J,add(c,(0,12,0))),(4,[cubuk(add(c,(0,12,0)),add(c,(0,0,s*w)),1.3) for s in(1,-1)]+[cubuk(add(c,(-7,0,s*w)),add(c,(7,0,s*w)),1.7) for s in(1,-1)])])(mid(J['haL'],J['haR']))
    else:q=lambda J,t:(lambda c:[ip(J,c),(4,[cubuk(add(c,EN,-w-9),add(c,EN,w+9),1.4)])])(mid(J['haL'],J['haR']))
    return Anim([A,B],[q,*latkule(),floor()],yaw=yaw)
def makpulldown(tek=False):
    """plakalı kollu pulldown: mil arkada yukarıda, kulplar yay çizerek iner"""
    k=M(SEAT,hip=(0,50),foot=(36,AN,12));h0,h1=(16,151),(18,94);P=mil(h0,h1,x=-62);A,B=M(k,torso=-2,hand=(*h0,26),elbow=(-.1,-1,.7)),M(k,torso=-8,hand=(*h1,27),elbow=(-.3,-1,.6))
    if tek:r=(30,62,-14);A,B=M(A,hand=[A['hand'],r],elbow=[A['elbow'],(-.4,-1,.2)]),M(B,torso=-5,hand=[B['hand'],r],elbow=[B['elbow'],(-.4,-1,.2)])
    a=Anim([A,B],[kollar(P,40,plaka=(-.28,15),bos=(*h0,-26) if tek else None),koltuk(-16,18,41,on=54),sb(merdane((24,64.8),-17,17,4.8),tup((26,64.8,0),(54,64.8,0),2.2),tup((54,3,0),(54,64.8,0),2.6),tup((P[0],3,0),(P[0],P[1],0),2.8),tup((P[0],P[1],-42),(P[0],P[1],42),2.6),tup((P[0],3,0),(-14,3,0),2.6),tup((P[0],3,-26),(P[0],3,26),2.6)),floor(-80,60)],yaw=142 if not tek else 48);return yay(a,P)
def makpullover():
    k=M(SEAT,hip=(0,51),torso=-6);S=ordan(k);K=lambda a:M(k,arm=(a+8,7,a-12,-6))
    def lev(J,t):
        c=mid(J['haL'],J['haR']);e=mid(J['elL'],J['elR']);u=nrm(sub(c,S));p=add(S,u,dot(sub(e,S),u));n=nrm(sub(e,p)) if math.dist(e,p)>.5 else (0,0,0);return [(3,[tup((*S[:2],s*31),(c[0],c[1],s*31),2) for s in(1,-1)]+[cubuk((c[0],c[1],-31),(c[0],c[1],31),1.5)]+[disk((*S[:2],s*31),EN,6,4,7) for s in(1,-1)])]
    return milli(Anim([K(168),K(100),K(56)],[lev,koltuk(-14,20,sirt=(58,86)),sb(*[tup((-38,3,s*36),(-38,S[1],s*36),2.4) for s in(1,-1)],*[tup((-38,S[1],s*36),(S[0]+2,S[1],s*36),2.4) for s in(1,-1)],tup((-38,3,-36),(-38,3,36),2.4)),*yigin(-62,kalk=40),floor(-70,50)],yaw=40))
# ---- omuz ----
def omuzmak(notr=False,tek=False):
    """omuz press makinesi: mil arkada, kulp kulağın yanından yukarı yay çizer"""
    k=M(SEAT,hip=(0,51),torso=-4);P=(-60,122);w=24 if not notr else 21;h0=(11,102);h1=daire(P,h0,y=151);A,B=M(k,hand=(*h0,w),elbow=(.2,-1,.55) if not notr else (.6,-1,.2)),M(k,hand=(*h1,w-1),elbow=(.2,-.6,.7))
    if tek:r=(24,62,-14);A,B=M(A,hand=[A['hand'],r],elbow=[A['elbow'],(-.6,-1,.3)]),M(B,hand=[B['hand'],r],elbow=[B['elbow'],(-.6,-1,.3)])
    a=Anim([A,B],[kollar(P,42,*(('dik',(-1,0,0)) if notr else ()),bos=(*h0,-w) if tek else None),koltuk(-12,20,sirt=(56,86)),arka(-48,P[1],P,42),*yigin(-66),floor(-70,55)],yaw=48);return yay(a,P)
def yanmak():
    """yana açış makinesi: yastıklar üst kolun dışında, mil omuz ekleminin hizasında"""
    k=M(SEAT,hip=(0,51));K=[M(k,arm=x) for x in((0,10,92,6),(0,88,92,20))]
    def f(J,t):
        o=[]
        for q in 'LR':
            s=1 if q=='L' else -1;S,E=J['sh'+q],J['el'+q];d=disa(J,q);u=nrm(sub(E,S));v=nrm(cross(u,d));v=v if v[0]>0 else tuple(-x for x in v);c=add(add(S,u,21),d,8.8);X=S[0]-19;m=(X,S[1],s*18);u0=nrm((0,u[1],u[2]));e=add(add(m,u0,21),(0,d[1],d[2]),8.8);o+=[yas(c,u,v,6,9,3),tup(m,e,2),tup(e,add(c,d,1),1.8),disk(m,ILERI,5.5,5,7)];H=J['ha'+q];g=add(add(S,u,34),d,8.8);o+=[tup(add(c,d,1),g,1.8),cubuk(g,add(H,u,7),1.4),cubuk(add(H,u,-6),add(H,u,7),1.6)]
        return [(3,o)]
    return milli(Anim(K,[f,koltuk(-14,20,sirt=(46,90)),sb(tup((-34,3,0),(-34,103,0),2.8),tup((-58,103,0),(-34,103,0),2),tup((-58,2.6,0),(-34,2.6,0)),disk((-53.8,100.9,0),EN,4.8,2.2,3),*[cubuk((-53.8,105.1,0),(-19,102.5,z*18),.5) for z in(1,-1)],tup((-34,97,-20),(-34,97,20),2.6),tup((-34,97,18),(-22,97,18),2.4),tup((-34,97,-18),(-22,97,-18),2.4)),*yigin(-58),floor(-70,45)],yaw=62))
def silkmak():
    """omuz silkme makinesi: kulplar öndeki milden gelen uzun kolların ucunda"""
    P=(118,62);a=dict(foot=(0,AN,12));K=[M(a,hip=(0,89),arm=(4,8,5,5),shrug=s) for s in(-1,8)];h=[solve(k)['haL'] for k in K];K=[M(k,arm=None,hand=(h[0][0],q[1],h[0][2]),elbow=(-1,0,.2)) for k,q in zip(K,h)]
    return milli(Anim(K,[kollar(P,36,'dik',(1,0,0),plaka=(.45,16)),sb(tup((P[0],3,-38),(P[0],3,38),2.6),*[tup((P[0],3,s*36),(P[0],P[1],s*36),2.6) for s in(1,-1)],tup((P[0],40,-36),(P[0],40,36),2.2),*[tup((20,3,s*36),(P[0],3,s*36),2.4) for s in(1,-1)]),floor(-40,125)],yaw=52))
# ---- bacak ----
HU,HN=(-math.cos(rad(52)),math.sin(rad(52)),0),(math.sin(rad(52)),math.cos(rad(52)),0)   # hack kızağının yönü ve öne dik
def hackkizak(ters=False):
    """eğik raylar üstünde sırtlıklı ve omuz yastıklı kızak. ters: beden sırtlığa yüzü dönük"""
    U,N=(HU,HN) if not ters else ((-HU[0],HU[1],0),(-HN[0],HN[1],0))
    def f(J,t):
        S,h=ordan_(J),J['pel'];p=lambda a,b,z=0:add(add(add(S,U,a),N,b),EN,z);o=[yas(p(-24,-13.4),U,EN,27,15,3) if not ters else yas(p(-15,-13.4),U,EN,14,15,3)]
        for s in(1,-1):o+=[yas(p(9.5,-3,s*15.5),N,EN,8.5,5.5,3.4),tup(p(9.5,-19,s*15.5),p(9.5,-10,s*15.5),2),tup(p(-50,-19.5,s*13),p(16,-19.5,s*13),2.2)]
        for a in(-46,12):o.append(tup(p(a,-19.5,-29),p(a,-19.5,29),2.2))
        for s in(1,-1):o+=[blok_(p(a,-19.5,s*31),U,N) for a in(-46,12)]+[cubuk(p(-17,-19.5,s*28),p(-17,-19.5,s*50),2.3),disk(p(-17,-19.5,s*41),EN,17,3.6,8),disk(p(-17,-19.5,s*45.2),EN,17,3.6,8)]
        for q in 'LR':s=1 if q=='L' else -1;H=J['ha'+q];o+=[cubuk(add(H,EN,-s*6),add(H,EN,s*6.5),1.6),cubuk(add(H,EN,s*6.5),p(9.5,-3,s*21),1.5)]
        return [(3,o)]
    return f
def ordan_(J):return mid(J['shL'],J['shR'])
def blok_(c,u,n):return (3,[(add(add(add(c,u,i*4.6),n,j*2.6),EN,k*2.2),.6) for i in(1,-1) for j in(1,-1) for k in(1,-1)])
def hackray(f0,ters=False,egim=30,on=0):
    s_=1 if not ters else -1;U,N=(HU,HN) if not ters else ((-HU[0],HU[1],0),(-HN[0],HN[1],0));b=add(add((*f0,0),N,-21.5),(-4*s_,0,0));k=(4-b[1])/U[1];A=add(b,U,k);B=add(b,U,150);o=[]
    d=(math.cos(rad(egim))*s_,math.sin(rad(egim)),0);n=(d[1]*s_,-d[0]*s_,0);c=add(add((*f0,0),n,7.3),d,4+on)
    for s in(1,-1):o+=[tup((A[0],A[1],s*31),(B[0],B[1],s*31),2.2),tup((B[0],B[1]-2,s*31),(B[0],3,s*31),2.4),tup((A[0]+18*s_,2.6,s*31),(B[0],2.6,s*31),2.4),tup((c[0],2.6,s*24),(c[0],c[1]-3,s*24),2)]
    return sb(levha(c,d,EN,17,30,1.2),*o,tup((B[0],2.6,-31),(B[0],2.6,31),2.4),tup((B[0],B[1],-31),(B[0],B[1],31),2.4),tup((A[0]+16*s_,2.6,-31),(A[0]+16*s_,2.6,31),2.4))
def hack(dar=11,ters=False):
    """sırt kızağa yaslı, ayaklar kalçanın önünde. ters: göğüs kızağa dönük, omuz rayda kayarken kalça geriye gider"""
    f0,s_=(62,14),-1 if ters else 1;U=(HU[0]*s_,HU[1]);on=4 if ters else 16;A=(s_*(f0[0]+math.cos(rad(30))*on),f0[1]+math.sin(rad(30))*on);b=(s_*(f0[0]-4),f0[1])
    def G(_,t):
        g=-38*s_+(2+26*t if ters else 0);u=(math.sin(rad(g)),math.cos(rad(g)));u=u if ters else (0,0);boy=82.4+((49 if ters else 46)-82.4)*t;h=lambda L:(b[0]+U[0]*L-46*u[0],b[1]+U[1]*L-46*u[1]);p,q=(60,140) if ters else (20,100)
        for _ in range(30):
            m=(p+q)/2
            if math.dist(h(m),A)<boy:p=m
            else:q=m
        k=dict(hip=h(p),torso=g,head=-24-14*t if ters else 0,foot=(*A,dar),toe=-30 if not ters else 30,knee=(1,.4,.25) if not ters else (1,.2,.25));S=ordan(k);return M(k,hand=(S[0]+(14 if not ters else 16),S[1]+(6 if not ters else 12),17),elbow=(.4,-1,.3))
    a=milli(Anim([G(0,0),G(0,1)],[hackkizak(ters),hackray((f0[0]*s_,f0[1]),ters,on=on),floor(-75,85)],yaw=38));a.bag=G;return a
def hackcalf():
    a=hack();A=a.keys[0];F_=(HU[1],-HU[0],0);T=add(add((64,17,0),HU,4),F_,13.5);T=add(T,HU,-6);e=math.degrees(math.atan2(F_[1],F_[0]))   # T: parmak kökünün bastığı yer, F_ ayağın düz durduğu yön
    def G(_,t):
        q=-18+60*t;c,s=math.cos(rad(q)),math.sin(rad(q));f=add(add(T,add(tuple(x*c for x in F_),HU,-s),-13.5),add(tuple(x*c for x in HU),F_,s),6);k=M(A,hip=(f[0]+HU[0]*82.2,f[1]+HU[1]*82.2),foot=(f[0],f[1],11),toe=q-e,knee=(1,.4,.1));S=ordan(k);return M(k,hand=(S[0]+14,S[1]+6,17))
    a.keys=[G(0,0),G(0,1)];a.bag=G;a.props[1]=hackray((62,12.5));a.props.append(sb(levha(add(add(T,HU,-4),F_,4),F_,EN,10,24,4,4)));return a
LU,LN=(math.cos(rad(45)),math.sin(rad(45)),0),(-math.sin(rad(45)),math.cos(rad(45)),0)
def presskizak(q_='LR',kay=0,boy=20):
    """45 derece leg press kızağı: ayaklık, ray takozları, plakalar"""
    def f(J,t):
        c=mid(*[mid(J['to'+q],J['hl'+q]) for q in('LR' if q_=='LR' else 'LL')]);c=add((c[0],c[1],0),LN,kay);c=add((0,26,0),LU,dot(sub(c,(0,26,0)),LU)+4);c=add(c,LN,4+kay);p=lambda a,b,z=0:add(add(add(c,LU,a),LN,b),EN,z);o=[levha(p(0,0),LN,EN,boy,27,1.4)]
        for s in(1,-1):o+=[tup(p(3.4,boy-3,s*21),p(3.4,-32,s*21),2.2),tup(p(3.4,-30,s*21),p(3.4,-30,s*33),2.2),blok_(p(3.4,-30,s*35),LU,LN),tup(p(3.4,-30,s*21),p(27,-30,s*21),2.2),tup(p(27,-30,s*21),p(3.4,8,s*21),1.8),cubuk(p(25,-20,s*20),p(25,-20,s*56),2.3),disk(p(25,-20,s*46),EN,16,3.8,8),disk(p(25,-20,s*50.4),EN,16,3.8,8)]
        return [(3,o+[tup(p(3.4,-30,-21),p(3.4,-30,21),2.2)])]
    return f
def pressray():
    A,B=(23,1),(108,86);o=[]
    for s in(1,-1):o+=[tup((A[0]+3,A[1]+3,s*35),(B[0],B[1],s*35),2.4),tup((B[0]-3,3,s*35),(B[0]-3,B[1]-3,s*35),2.6),tup((-62,2.6,s*35),(B[0],2.6,s*35),2.4),tup((-46,3,s*20),(-46,46,s*20),2),cubuk((10,4,s*33.5),(10,14,s*29),1.7),cubuk((10,14,s*29),(10,30,s*29),1.7),cubuk((3,30,s*29),(16,30,s*29),1.7)]
    return sb(*o,tup((-62,2.6,-35),(-62,2.6,35),2.4),tup((B[0]-3,40,-35),(B[0]-3,40,35),2.2),tup((8,2.6,-35),(8,2.6,35),2.4),yas((1,13,0),(.994,-.11,0),EN,12,15,3.2),yas((-34,39,0),nrm((-42,46,0)),EN,31,15,3.2),tup((-17,14,0),(-54,55,0),2.4),tup((2,3,0),(2,9,0),2.6))
def legpress(dar=12,baldir=False,yaw=35,tek=False):
    k=dict(hip=(0,26),torso=-48,hand=(9,31.5,29),elbow=(-1,-.2,.4));yuk=9 if dar>15 else 6   # geniş duruşta ayaklar daha yukarıda
    def F(L,toe,z=dar):return dict(foot=(LU[0]*L+LN[0]*yuk,26+LU[1]*L+LN[1]*yuk,z),toe=toe,knee=(-.6,1,.25))
    A,B=M(k,F(80,-135)),M(k,F(63,-135))
    if tek:
        for q in(A,B):f=q['foot'];q['foot']=[(f[0],f[1],9),(44,AN,-20)];q['toe']=[-135,0];q['knee']=[(-.6,1,.2),(.2,1,.1)]
    if baldir:
        def G(_,t):   # bacak düz, parmak kökü levhanın alt kenarında; kızak ayak bileğiyle gider
            p=rad(-20+58*t);v=add(tuple(x*math.cos(p) for x in LN),LU,math.sin(p));n=add(tuple(-x*math.cos(p) for x in LU),LN,math.sin(p));o=add(tuple(-13.5*x for x in v),n,6);b=11+dot(o,LN);a=math.sqrt(82.3**2-b*b);return M(k,foot=(LU[0]*a+LN[0]*b,26+LU[1]*a+LN[1]*b,dar),toe=math.degrees(p)-135,knee=(-.6,1,.1))
        return kalk(G,[baldirkizak,pressray(),floor(-70,115)],yaw)
    kz=presskizak('LR' if not tek else 'L')
    return milli(Anim([A,B],[kz,pressray(),floor(-70,115)],yaw=yaw))
def baldirkizak(J,t):
    """parmak ucu basan kızak: levhanın alt kenarı ayak topuna denk gelir"""
    c=mid(J['toL'],J['toR']);c=(c[0],c[1],0);g=dot(sub(c,(0,26,0)),LU)+3.6;c=add((0,26,0),LU,g);f=lambda a,b,z=0:add(add(add(c,LU,a),LN,b),EN,z);o=[levha(f(0,22),LN,EN,20,27,1.4)]
    for s in(1,-1):o+=[tup(f(3.4,38,s*21),f(3.4,-28,s*21),2.2),tup(f(3.4,-26,s*21),f(3.4,-26,s*33),2.2),blok_(f(3.4,-26,s*35),LU,LN),tup(f(3.4,-26,s*21),f(27,-26,s*21),2.2),tup(f(27,-26,s*21),f(3.4,12,s*21),1.8),cubuk(f(25,-16,s*20),f(25,-16,s*56),2.3),disk(f(25,-16,s*46),EN,16,3.8,8),disk(f(25,-16,s*50.4),EN,16,3.8,8)]
    return [(3,o+[tup(f(3.4,-26,-21),f(3.4,-26,21),2.2)])]
def legext(tek=False,yaw=42):
    a,b=(86,4,-6,2,80),(86,4,82,2,170);k=dict(hip=(0,55),torso=-12,hand=(-6,42,19),elbow=(-1,0,.3))
    def f(J,t):
        q='L';u=nrm(sub(J['kn'+q],J['an'+q]));w=sub(J['to'+q],J['hl'+q]);w=nrm(sub(w,tuple(x*dot(w,u) for x in u)));r=add(add(J['an'+q],u,9),w,8.4);kn=J['kn'+q];z0,z1=(-15,24) if not tek else (4,24)
        return [(5,[merdane((r[0],r[1]),z0,20 if not tek else 19,4.6),cubuk((r[0],r[1],z0+2),(r[0],r[1],25),1.5),tup((kn[0],kn[1],25),(r[0],r[1],25),2.1),disk((kn[0],kn[1],25),EN,6.5,5,7)])]
    return milli(Anim([M(k,leg=a),M(k,leg=b if not tek else [b,a])],[f,koltuk(-12,29,46,sirt=(60,78),on=30,w=15),sb(tup((26,43,25),(43,55,25),2),tup((26,43,0),(26,43,25),2),*[cubuk((-12,43,s*19),(2,43,s*19),1.6) for s in(1,-1)],*[tup((-5,41,s*13),(-5,41,s*19),1.4) for s in(1,-1)]),*yigin(-64),bagla(-64,(41.8,52.1,30),-38),floor(-75,60)],yaw=yaw))
def curlkol(yan='LR',zd=24,on=False):
    """ayak bileğinin arkasındaki rulo ve onu diz milinden taşıyan kol"""
    def f(J,t):
        q=yan[0];r=add(J['an'+q],nrm(sub(J['to'+q],J['hl'+q])),-9.2);r=add(r,nrm(sub(J['kn'+q],J['an'+q])),3);k=J['kn'+q];z0=-15 if len(yan)>1 else r[2]-7
        return [(5,[merdane((r[0],r[1]),z0,zd-5,4.6),cubuk((r[0],r[1],z0+2),(r[0],r[1],zd),1.5),tup((k[0],k[1],zd),(r[0],r[1],zd),2.1),disk((k[0],k[1],zd),EN,6.5,5,7)])]
    return f
def legcurl(pos='yat',tek=False,yaw=38):
    if pos=='yat':
        k=dict(hip=(0,54),torso=90,head=-22,hand=(58,40,18),elbow=(.2,-1,.3));a,b=(-90,3,-86,2,-20),(-90,3,-196,2,-130)
        P=[sb(yas((12,43,0),ILERI,EN,46,14,3.2),tup((-30,38,0),(56,38,0),2.4),tup((-22,3,0),(-22,37,0),2.6),tup((46,3,0),(46,37,0),2.6),tup((-22,3,-22),(-22,3,22),2.4),tup((46,3,-22),(46,3,22),2.4),tup((-22,3,0),(100,3,0),2.4),tup((-30,38,0),(-30,38,24),2),tup((-30,38,24),(-41,53,24),2),tup((58,38,-20),(58,38,20),1.8),*[cubuk((58,40,s*12),(58,40,s*24),1.7) for s in(1,-1)]),*yigin(100,kalk=22),floor(-85,110)]
    if pos=='otur':
        k=dict(hip=(0,55),torso=-12,hand=(6,70,14),elbow=(-1,-.2,.6));a,b=(86,4,80,2,170),(86,4,-18,2,70);k['hand']=(20,76,12)
        P=[koltuk(-12,24,46,sirt=(60,78),on=30,w=15),sb(tup((26,43,0),(26,43,25),2),tup((26,43,25),(43,55,25),2),merdane((30,69),-17,17,4.6),*[tup((32,69,s*20),(26,43,s*25),1.8) for s in(1,-1)],tup((26,43,-25),(26,43,0),2),cubuk((30,69,-20),(30,69,20),1.6),*[cubuk((30,72,s*12),(17,77,s*12),1.5) for s in(1,-1)]),*yigin(-64),bagla(-64,(41.8,52.1,30),-38),floor(-75,60)]
    if pos=='ayak':
        k=dict(hip=(0,89.6),torso=10,hand=(34,104,18),elbow=(0,-1,.4));a,b=[(0,3,0,2,90),(0,3,0,2,90)],[(-2,3,-98,2,-8),(0,3,0,2,90)]
        P=[sb(yas((22,92,0),YUKARI,EN,12,14,3),yas((13,64,10),YUKARI,EN,7,7,3),tup((26,92,0),(36,92,0),2.2),tup((17,64,10),(36,64,0),2),tup((38,3,0),(38,112,0),2.8),tup((38,110,-22),(38,110,22),2),*[cubuk((38,104,s*12),(38,104,s*24),1.7) for s in(1,-1)],tup((38,104,-14),(38,104,14),1.6),tup((-14,2.6,0),(70,2.6,0),2.4),tup((38,2.6,-22),(38,2.6,22),2.4),tup((38,48,0),(38,48,26),2),tup((38,48,26),(0,48,26),2)),*yigin(66,kalk=22),floor(-50,80)]
    a=milli(Anim([M(k,leg=a),M(k,leg=b)],[curlkol('LR' if pos!='ayak' else 'L',26 if pos=='ayak' else 24),*P],yaw=yaw));return a
def tekcurl(pos='yat'):
    a=legcurl(pos);p,q=a.keys[0]['leg'],a.keys[1]['leg'];a.keys=[M(a.keys[0],leg=[p,p]),M(a.keys[1],leg=[q,p])];return degis(a,curlkol('L'))
def dizcurl():
    """diz üstü leg curl: bir diz yastıkta, önkollar destekte, öteki topuk kalçaya çekilir"""
    k=dict(hip=(0,92),torso=62,head=-16,arm=(6,6,96,-8));s=(0,3,-90,2,-10);return milli(Anim([M(k,leg=[(0,3,-6,2,78),s]),M(k,leg=[(-2,3,-112,2,-22),s])],[curlkol('L',26),sb(yas((-14,43.5,-10),ILERI,EN,20,8,3.2),tup((-14,3,-10),(-14,40,-10),2.6),yas((50,84,0),ILERI,EN,14,22,3.2),tup((50,3,0),(50,81,0),2.8),yas((25,86,0),(.5,.866,0),EN,10,12,3),tup((29,82,0),(48,74,0),2),tup((-40,2.6,0),(84,2.6,0),2.4),tup((50,2.6,-24),(50,2.6,24),2.4),tup((-30,2.6,-24),(-30,2.6,24),2.4),tup((50,50,0),(50,50,27),2),tup((50,50,27),(0,50,27),2),*[cubuk((62,87,s*12),(62,97,s*12),1.6) for s in(1,-1)]),*yigin(80,kalk=22),floor(-55,95)],yaw=38))
def basamak(x=18.2,y=5,w=19,hu=7.8):
    """topuğun boşta kaldığı kauçuk basamak"""
    return sb((4,[((x+i*(hu-1.5),v,j*w),1.5) for i in(1,-1) for v in(1.5,y) for j in(1,-1)]))
def kalk(G,P,yaw):
    """topuk kalkışı: her an parmak kökünün yerinden hesaplanır"""
    a=milli(Anim([G(0,0),G(0,1)],P,yaw=yaw));a.bag=G;return a
def calfmak(pos='ayak'):
    if pos=='ayak':
        def G(_,t):a,q=topuk(t,13.5);k=dict(hip=(0,a[1]+82),foot=(*a,10),toe=q,tout=4);S=ordan(k);return M(k,hand=(S[0]+20,S[1]+4,15),elbow=(.2,-1,.3))
        def f(J,t):
            S=ordan_(J);y=S[1]+8.5;o=[tup((44,y+3,-20),(44,y+3,20),2.2),blok((44,y+3,0),(4,8,5),3)]
            for q in 'LR':s=1 if q=='L' else -1;o+=[yas((S[0]-1,y,s*17),ILERI,EN,10,5.5,3.4),tup((S[0]-6,y+3.6,s*17),(44,y+3,s*17),2),cubuk((S[0]+20,S[1]+4,s*9),(S[0]+20,S[1]+4,s*20),1.6),cubuk((S[0]+20,S[1]+4,s*20),(S[0]+22,y+3,s*17),1.4)]
            return [(3,o)]
        return kalk(G,[f,sb(tup((44,3,0),(44,182,0),2.8),tup((44,180,0),(70,180,0),2.2),tup((-20,2.6,0),(70,2.6,0),2.4),tup((44,2.6,-24),(44,2.6,24),2.4),tup((-14,2.6,-24),(-14,2.6,24),2.4)),basamak(),*yigin(70,kalk=14,tepe=176),floor(-45,80)],42)
    def G(_,t):a,q=topuk(t,51.5,b=40);k=dict(hip=(0,50),foot=(*a,11),toe=q,knee=(.3,1,.05),tout=0);J=solve(M(k,arm=(0,5,4,4)));n=mid(J['knL'],J['knR']);return M(k,hand=(n[0]+3,n[1]+22,11),elbow=(-.6,-1,.5))
    P=(92,48)
    def f(J,t):
        n=mid(J['knL'],J['knR']);c=(*daire(P,(39,65),y=n[1]+9.4),0);w=lerp((P[0],P[1],0),c,.3);u=nrm(sub((P[0],P[1],0),c));v=(-u[1],u[0],0);v=v if v[1]>0 else tuple(-x for x in v);e=add(c,v,4.6);o=[yas(c,u,EN,6,20,4),tup(add(e,u,-4),(P[0],P[1],0),2.4),cubuk(e,(n[0]+3,n[1]+20,0),1.7),cubuk((n[0]+3,n[1]+22,-16),(n[0]+3,n[1]+22,16),1.6),cubuk((w[0],w[1]+2,-15),(w[0],w[1]+2,15),2.3)]
        return [(9,o+[disk((w[0],w[1]+2,s*z),EN,15,3.6,8) for s in(1,-1) for z in(6.5,10.8)])]
    return kalk(G,[f,koltuk(-16,16,41,on=20),sb(tup((P[0],3,0),(P[0],P[1]+3,0),2.8),tup((16,2.6,0),(P[0],2.6,0),2.4),tup((P[0],2.6,-24),(P[0],2.6,24),2.4)),basamak(54),floor(-45,100)],42)
def acma(ac=True):
    """dış (ya da iç) bacak makinesi: yastıklı kollar kalça ekleminin altındaki dik millerde döner"""
    a,b=(82,5,-4,2,80),(82,38,-4,4,80);k=dict(hip=(0,53),torso=-8,hand=(-4,44,20),elbow=(-1,0,.4));K=[M(k,leg=a),M(k,leg=b)];s=1 if ac else -1
    def f(J,t):
        o=[]
        for q in 'LR':
            z=1 if q=='L' else -1;H,N=J['hi'+q],J['kn'+q];u=nrm((N[0]-H[0],0,N[2]-H[2]));n=tuple(x*s for x in yanyuz(J,q,1));c=add(add(H,u,31),n,11.6);c=(c[0],57,c[2]);m=(H[0],35,H[2]);e=(c[0],35,c[2]);g=add((H[0],35,H[2]),u,12);v=add(e,n,3.4);o+=[yas(c,u,YUKARI,8.5,4.5,3.4),tup(m,g,2.2),tup(g,v,2.2),tup(add(v,(0,-1.8,0)),(v[0],57,v[2]),2),disk((H[0],36,H[2]),YUKARI,5.5,5,7),tup(add(e,u,3),add(add(e,u,20),(0,-22,0)),1.7)]
        return [(4,o)]
    return milli(Anim(K if ac else K[::-1],[f,koltuk(-12,18,44,sirt=(60,82),on=20,w=15),sb(tup((0,33,-12),(0,33,12),2.4),*[cubuk((-11,43,z*20),(3,43,z*20),1.6) for z in(1,-1)],*[tup((-4,41,z*13),(-4,41,z*20),1.4) for z in(1,-1)]),*yigin(-62,kalk=22),sb(tup((-62,2.6,0),(-38,2.6,0)),tup((-62,100.9,0),(-57.8,100.9,0),1.4),disk((-57.8,98.9,0),EN,4.8,2.2,3),cubuk((-53.6,98.9,0),(-53.6,40,0),.5),disk((-49.4,40,0),EN,4.8,2.2,3),tup((-49.4,2.6,0),(-49.4,40,0),1.6),*[cubuk((-49.4,35.8,0),(0,35.8,z*15.8),.5) for z in(1,-1)]),floor(-70,50)],yaw=62))
def thrustmak(tek=False):
    """hip thrust makinesi: kalça yastığını taşıyan kollar ayak ucundaki milde döner"""
    A=dict(hip=(0,20),torso=-56,foot=(46,8.2,13),knee=(.2,1,.15));B=dict(hip=(6,47),torso=-90,head=24,foot=(46,8.2,13),knee=(.2,1,.15));P=(80,16);c0=(-1,38.5);y=lambda J:c0[1]+(J['pel'][1]-20)*(61-c0[1])/27
    def f(J,t):
        x,h=daire(P,c0,y=y(J));u=nrm((P[0]-x,P[1]-h,0));v=(-u[1],u[0],0);c=(x,h,0);e=add(c,v,5);w=add(e,u,-16);o=[yas(c,u,EN,6.5,22,4.4),cubuk(add(e,EN,-33),add(e,EN,33),2)]
        for s in(1,-1):o+=[tup(add(e,EN,s*34),(P[0],P[1],s*34),2.3),cubuk(add(add(e,u,20),EN,s*34),add(add(e,u,20),EN,s*54),2.3),disk(add(add(e,u,20),EN,s*42),EN,16,3.6,8),disk(add(add(e,u,20),EN,s*46.4),EN,16,3.6,8),cubuk(add(e,EN,s*27),add(add(e,EN,s*27),v,0.1),1.7)]
        return [(30,o)]
    for k in(A,B):J=solve(k);x,h=daire(P,c0,y=y(J));k.update(hand=(x+.5,h+5.5,28),elbow=(-.6,-.3,1))
    return milli(Anim([A,B],[f,sb(yas((-52,35,0),ILERI,EN,13,28,3.4),tup((-52,3,-18),(-52,31,-18),2.6),tup((-52,3,18),(-52,31,18),2.6),tup((-64,2.6,-22),(-64,2.6,22),2.4),*[tup((-64,2.6,s*22),(-52,2.6,s*34),2) for s in(1,-1)],*[tup((-52,2.6,s*34),(82,2.6,s*34),2.4) for s in(1,-1)],*[tup((P[0],3,s*34),(P[0],P[1],s*34),2.6) for s in(1,-1)],tup((P[0],2.6,-34),(P[0],2.6,34),2.4),levha((50,1.2,0),ILERI,EN,15,30,1.1)),floor(-75,95)],yaw=35))
def kemersquat():
    """belt squat: kemer, bacakların arasından öndeki milden dönen kola bağlı"""
    a=squat('none',w=20,tout=22,d=52);PV=(80,14)
    for k in a.keys:k.pop('arm',None);k.update(torso=(k.get('torso') or 0)*.5,hand=(44,96,15),elbow=(0,-1,.4))
    def kol(J,t):
        c=add(J['pel'],(17,-7+3*t,0));y=c[1]-34;e=(PV[0]-math.sqrt(66**2-(y-14)**2),y,0);u=nrm(sub(e,(*PV,0)));w=add((*PV,0),u,24)
        return [(20,[*[cubuk(add(J['pel'],a),add(J['pel'],b),1.5) for s in(1,-1) for a,b in(((-2,7,s*18),(11.5,4+7*t,s*11)),((11.5,4+7*t,s*11),(17,-7+3*t,0)))],cubuk(c,e,.7),tup((*PV,0),add(e,u,3),2.2),disk((*PV,0),EN,6,7,7),cubuk(add(w,EN,-16),add(w,EN,16),2.3),*[disk(add(w,EN,z),EN,12,3.4,8) for z in(-10.4,-6.4,6.4,10.4)]])]
    return ekle(a,kol,sb(*[cubuk((44,96,s*8),(44,96,s*24),1.6) for s in(1,-1)],*[tup((44,3,s*26),(44,97,s*26),2.4) for s in(1,-1)],*[tup((44,96,s*24),(44,96,s*27),1.8) for s in(1,-1)],*[tup((44,2.6,s*26),(PV[0]+4,2.6,s*26),2.4) for s in(1,-1)],tup((PV[0],2.6,-26),(PV[0],2.6,26),2.4),tup((PV[0],3,0),(PV[0],PV[1],0),2.8),tup((44,60,26),(PV[0],4,26),2),tup((44,60,-26),(PV[0],4,-26),2)))
def ghr():
    def K(t,h=0):return dict(hip=(42*math.sin(rad(t)),62+42*math.cos(rad(t))),torso=t,head=h,leg=(-t,4,-90,2,0))
    R_=((-35.4,53.6),(-36.6,70.6))   # ayak bileğinin altındaki ve üstündeki rulo; tabanlar arkadaki levhada
    return Anim([gogusel(K(*q),13,13,5) for q in((90,-8),(64,0),(38,0),(12,0))],[box([(2,50,17),(2,50,-17),(-8,52,17),(-8,52,-17)],r=5),sb(tup((-3,3,0),(-3,46,0),2.8),*[merdane(c,-17,17,3.8) for c in R_],levha((-48.6,60,0),YUKARI,EN,17,19,1.2),*[tup((-51,y,0),(x,y,0),1.6) for x,y in R_],tup((-52,3,0),(-52,76,0),2.4),tup((-52,2.6,0),(24,2.6,0),2.6),tup((-52,2.6,-22),(-52,2.6,22),2.4),tup((22,2.6,-22),(22,2.6,22),2.4),tup((-3,30,0),(-52,30,0),2.2)),floor(-80,95)],yaw=35)
# ---- kol ----
def preacher(P,on=40):
    """preacher tezgâhı: eğik kol yastığı, oturak ve gövde"""
    return sb(yas((-6,42,0),ILERI,EN,15,14,3.2),yas((26,70.75,0),nrm((26,-20.5,0)),EN,16.5,24,3),tup((26,3,0),(26,64,0),2.8),tup((-30,2.6,0),(on,2.6,0),2.6),tup((-4,3,0),(-4,38,0),2.6),tup((-26,2.6,-20),(-26,2.6,20),2.4),tup((on,2.6,-24),(on,2.6,24),2.4),tup((26,58,-29),(26,58,29),2.2),*[tup((26,58,s*29),(P[0],P[1],s*29),2.2) for s in(1,-1)])
def _dirsekkolu(J,t,kor=0):
    """dirsek hizasındaki milden kulpa kol"""
    e=mid(J['elL'],J['elR']);h=mid(J['haL'],J['haR']);o=[]
    for s in(1,-1):o+=[tup((e[0],e[1],s*29),(h[0],h[1],s*29),2.1),disk((e[0],e[1],s*29),EN,6,5,7)]
    return o,h
def makinecurl():
    a=curl('none','scott');E=mid(*[solve(a.keys[0])[q] for q in('elL','elR')])
    def f(J,t):o,h=_dirsekkolu(J,t);return [(3,o+[cubuk((h[0],h[1],-29),(h[0],h[1],29),1.6)])]
    a.props=[f,preacher(E,72),*yigin(74,kalk=26),floor(-45,95)];return milli(a)
def makext():
    a=curl('none','scott');a.keys=[M(a.keys[0],arm=(52,3,150,0)),M(a.keys[0],arm=(52,3,56,2))];E=mid(*[solve(a.keys[0])[q] for q in('elL','elR')])
    def f(J,t):
        o,h=_dirsekkolu(J,t)
        for q in 'LR':s=1 if q=='L' else -1;H=J['ha'+q];u=nrm(sub(H,J['el'+q]));v=(-u[1],u[0],0);o+=[cubuk(add(H,v,-6.5),add(H,v,6.5),1.7),cubuk(add(H,v,-6.5),add((H[0],H[1],s*29),v,-6.5),1.5),cubuk(add((H[0],H[1],s*29),v,-6.5),(H[0],H[1],s*29),1.5)]
        return [(3,o)]
    a.props=[f,preacher(E,72),*yigin(74,kalk=26),floor(-45,95)];return milli(a)
# ---- karın ----
def crunchmak():
    """karın makinesi: kulplar ve göğüs desteği bel hizasındaki milde öne döner"""
    P=(2,74)
    def K(t,c):k=M(SEAT,hip=(0,51),torso=t,curl=c,head=c*.3);J=solve(M(k,arm=(0,5,4,4)));H=J['he1'];d=nrm(sub(J['he2'],J['he1']));return M(k,hand=(H[0]+d[1]*6,H[1]-d[0]*6+2,16),elbow=(.7,-1,.4))
    A,B=K(-6,2),K(16,42);h0=A['hand'];r=math.dist(h0[:2],P);b=B['hand'];w=math.atan2(b[1]-P[1],b[0]-P[0]);B['hand']=(P[0]+r*math.cos(w),P[1]+r*math.sin(w),16)
    def f(J,t):
        c=mid(J['haL'],J['haR']);u=nrm((c[0]-P[0],c[1]-P[1],0));v=(u[1],-u[0],0);o=[]
        for q in 'LR':s=1 if q=='L' else -1;h=J['ha'+q];o+=[tup((*P,s*31),(h[0],h[1],s*31),2.1),cubuk((h[0],h[1],s*9.5),(h[0],h[1],s*31),1.6),disk((*P,s*31),EN,6,5,7)]
        g=add(add((*P,0),u,25),v,21);return [(4,o+[merdane((g[0],g[1]),-17,17,4.4),*[tup(add(add((*P,0),u,25),EN,s*31),add(g,EN,s*31),1.6) for s in(1,-1)],cubuk(add(g,EN,-31),add(g,EN,31),1.4)])]
    a=Anim([A,B],[f,koltuk(-14,20,sirt=(40,84),on=26),sb(*[tup((-34,3,s*35),(-34,P[1],s*35),2.4) for s in(1,-1)],*[tup((-34,P[1],s*35),(P[0]+2,P[1],s*35),2.4) for s in(1,-1)],tup((-34,3,-35),(-34,3,35),2.4),merdane((52,16),-16,16,4.2),tup((24,16,0),(50,16,0),2),tup((24,3,0),(24,16,0),2)),*yigin(-60,kalk=22),floor(-70,65)],yaw=44);return yay(a,P)
def govdemak():
    """gövde dönüş makinesi: göğüs yastığı ve kulplar tepedeki dik milde döner, kalça yerinde kalır"""
    def K(w):
        k=M(SEAT,hip=(0,51),twist=w,foot=(38,AN,14));S=ordan(k);f=(math.cos(rad(w)),0,-math.sin(rad(w)));y=(math.sin(rad(w)),0,math.cos(rad(w)));return M(k,hand=[tuple(add(add((0,82,0),f,24),y,s*19)) for s in(1,-1)],elbow=(0,-1,.6))
    def f(J,t):
        a=nrm(sub(J['haL'],J['haR']));g=(a[2],0,-a[0]);p=lambda x,y,z:add(add((0,y,0),g,x),a,z);o=[cubuk((0,136,0),(0,152,0),2.6),tup(p(0,138,-25),p(0,138,25),2.2),*[tup(p(0,138,s*25),p(31,138,s*25),2) for s in(1,-1)],*[tup(p(31,138,s*25),p(31,81,s*25),2) for s in(1,-1)],tup(p(31,82,-25),p(31,82,25),2),yas(p(19.5,92,0),YUKARI,a,10,12,3),tup(p(22,92,0),p(31,92,0),1.8)]
        for s in(1,-1):o+=[cubuk(p(24,75,s*19),p(24,90,s*19),1.7),cubuk(p(24,82,s*19),p(31,82,s*19),1.5)]
        return [(3,o)]
    a=milli(Anim([K(-34),K(34)],[f,koltuk(-15,18,sirt=None,on=26),sb(tup((-34,3,0),(-34,156,0),2.8),tup((-34,155,0),(3,155,0),2.8),tup((-34,3,-22),(-34,3,22),2.6),tup((26,3,0),(26,46,0),2.2),yas((33,52,0),ILERI,YUKARI,8,6,3.4),tup((-34,154,0),(-58,154,0),2)),*yigin(-58,kalk=22),floor(-70,50)],yaw=-50,pitch=22));a.el={'*':'notr'};return a
def kaptan(duz=False):
    k=dict(hip=(0,96),torso=0,hand=(28,116,22),elbow=(-1,-1,.3));o=[yas((-13,119,0),YUKARI,EN,31,13,3.2),tup((-22,118,0),(-14,118,0),2.4)]
    for s in(1,-1):o+=[yas((8,112.5,s*22),ILERI,EN,16,4.5,3),tup((-22,108,s*22),(30,108,s*22),2.2),cubuk((29,108,s*22),(29,123,s*22),1.6),tup((-22,3,s*22),(-22,156,s*22),2.6),tup((-46,2.6,s*22),(34,2.6,s*22),2.4),tup((-46,3,s*22),(-22,64,s*22),2),levha((20,24,s*30),ILERI,EN,8,7,1.1),tup((20,3,s*30),(20,23,s*30),1.8),tup((20,2.6,s*22),(20,2.6,s*32),2)]
    return Anim([M(k,leg=(4,4,2,2,70)),M(k,curl=12,leg=(118,0,14,1,100) if not duz else (92,4,90,2,165))],[sb(*o,tup((-22,152,-22),(-22,152,22),2.4),tup((-22,118,-22),(-22,118,22),2.4),tup((-46,2.6,-22),(-46,2.6,22),2.4)),floor(-50,50)],yaw=-42)
def destek(a,y=205):
    """destekli barfiks ve dips: dizin altındaki yastık yığından gelen güçle yukarı iter"""
    dip=max(max(h[1] for h in _es(k['hand'])) for k in a.keys)<150;X=46
    def f(J,t):n=mid(J['knL'],J['knR']);c=(n[0]-2,n[1]-10.2,0);return [(-30,[yas(c,ILERI,EN,14,15,3.6),cubuk((c[0]+4,c[1]-4.6,0),(X,c[1]-4.6,0),2.4,7),blok((X,c[1]-4.6,0),(4.4,6,4.4),3)])]
    yk=[]
    def ust(J,t):
        if not yk:yk.extend((lambda Y:(min(Y),max(Y)))([mid(solve(a.pose(i/6))['knL'],solve(a.pose(i/6))['knR'])[1] for i in range(7)]))
        return 1-(mid(J['knL'],J['knR'])[1]-yk[0])/max(1,yk[1]-yk[0])
    o=[tup((X,3,0),(X,190 if not dip else 150,0),2.8),tup((X,2.6,-30),(X,2.6,30),2.4),tup((-30,2.6,-30),(X,2.6,-30),2.4),tup((-30,2.6,30),(X,2.6,30),2.4)]
    for s in(1,-1):
        if not dip:o+=[tup((X,3,s*46),(X,y+6,s*46),2.6),tup((X,y+5,s*46),(0,y,s*46),2.4),tup((X,2.6,s*30),(X,2.6,s*46),2.4)]
        else:o+=[tup((X,3,s*34),(X,98,s*34),2.6),tup((X,96,s*34),(34,96,s*25),2),tup((X,2.6,s*30),(X,2.6,s*34),2.4)]
        o+=[levha((-22,26,s*27),ILERI,EN,9,7,1.1),tup((-22,3,s*30),(-22,25,s*30),2)]
    if dip:o.append(tup((X,96,-34),(X,96,34),2.2))
    else:o.append(tup((X,188,-46),(X,188,46),2.2))
    a.props=list(a.props)+[f,sb(*o),*yigin(X+22,kalk=40,iler=ust,tepe=186 if not dip else 146),floor(-45,85)];return a
# ---- kardiyo ----
def ekran(x,y,z=0,egim=70,w=13,h=8):
    """gösterge paneli"""
    u=(math.cos(rad(egim)),math.sin(rad(egim)),0);return levha((x,y,z),u,EN,h,w,1.6,4)
def kranks(C,r,n=(8,-7.3),pd=9):
    """krank kolları ve pedallar; n: bileğe göre pedalın yeri"""
    def f(J,t):
        o=[disk((*C,0),EN,9,2.6,3)]
        for q in 'LR':
            s=1 if q=='L' else -1;p=add(J['an'+q],(*n,0));o+=[cubuk((C[0],C[1],s*4.5),(p[0],p[1],s*4.5),1.5),cubuk((p[0],p[1],s*4.5),(p[0],p[1],s*13),.9)]
            f_=nrm(sub(J['to'+q],J['hl'+q]));o.append((4,[(add(add((p[0],p[1],s*pd),f_,i*4),EN,j*3.4),1.1) for i in(1,-1) for j in(1,-1)]))
        return [('on',o)]
    return f
def ayaktaban(x0,x1,w=22):return [tup((x0,2.6,-w),(x0,2.6,w),2.4),tup((x1,2.6,-w),(x1,2.6,w),2.4),tup((x0,3,0),(x1,3,0),2.6)]
SELE=(4,[((-22,80,7),3),((-22,80,-7),3),((-10,80,4),3),((-10,80,-4),3),((4,80,1),3),((4,80,-1),3)])
def bisiklet(dik=False):
    """spin bisikleti; dik: dik oturulan kondisyon bisikleti"""
    C=(20,22.7);tut=dict(torso=38,head=-24,hand=(44,106.3,13)) if not dik else dict(torso=12,head=-4,hand=(36,116.3,16))
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(12+s*17*math.cos(a),30+s*17*math.sin(a));return dict(tut,hip=(-12,92),elbow=(-.2,-1,.3),foot=[(*p(1),9),(*p(-1),-9)],knee=(1,.4,0))
    x,y,_=tut['hand']
    a=milli(don_(Anim([K(i) for i in range(9)],[kranks(C,17),sb(SELE,*ayaktaban(-34,64),tup((-22,3,0),(20,23,0),2.4),tup((20,23,0),(-11,77,0),2.4),tup((20,23,0),(38,84,0),2.6),tup((38,82,0),(44,y-1.5,0),2),tup((38,60,0),(60,3,0),2.4),disk((52,27,0),EN,23,4,3),*[tup((38,60,s*4.5),(52,27,s*4.5),1.2) for s in(1,-1)],*([cubuk((44,y,-19),(44,y,19),1.6),*[cubuk((44,y,s*19),(56,y+4,s*17),1.6) for s in(1,-1)]] if not dik else [cubuk((44,y,-16),(44,y,16),1.6),*[cubuk((44,y,s*16),(28,y,s*16),1.6) for s in(1,-1)]]),ekran(48,y+8,0,64,8 if not dik else 11,5 if not dik else 7)),floor(-45,75)],yaw=26,n=16),1000));a.el={'*':'notr'};return a
def havabisiklet():
    C=(20,22.7)
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(12+s*17*math.cos(a),30+s*17*math.sin(a));u=math.sin(a)
        return dict(hip=(-12,92),torso=10,hand=[(32+13*u,116,17),(32-13*u,116,-17)],elbow=(-.6,-1,.4),foot=[(*p(1),9),(*p(-1),-9)],knee=(1,.4,0))
    def kol(J,t):
        o=[]
        for q in 'LR':s=1 if q=='L' else -1;h=J['ha'+q];g=(36,48,s*17);u=nrm(sub(h,g));o+=[cubuk(g,add(h,u,8),1.7,7),cubuk(add(h,u,-7),add(h,u,8),1.9,4),disk(g,EN,4.6,4,7),tup(g,(30,31,s*17),1.4)]
        return [('arka',o)]
    ka=lambda J,t:[('arka',[cubuk(add((56,36,0),(math.cos(6.283*(t*2+i/8)),math.sin(6.283*(t*2+i/8)),0),6),add((56,36,0),(math.cos(6.283*(t*2+i/8)),math.sin(6.283*(t*2+i/8)),0),28),1.6) for i in range(8)])]
    halka=[cubuk((56+31*math.cos(i*math.pi/12),36+31*math.sin(i*math.pi/12),s*5),(56+31*math.cos((i+1)*math.pi/12),36+31*math.sin((i+1)*math.pi/12),s*5),.8,7) for i in range(24) for s in(1,-1)]
    a=milli(don_(Anim([K(i) for i in range(9)],[kranks(C,17),kol,ka,sb(SELE,*halka,*ayaktaban(-34,72),tup((-22,3,0),(20,23,0),2.4),tup((20,23,0),(-11,77,0),2.4),tup((20,23,0),(36,48,0),2.6),tup((36,48,0),(46,112,0),2),cubuk((36,48,-17),(36,48,17),2),tup((36,46,0),(56,36,0),1.6),ekran(47,116,0,64,8,5)),floor(-45,95)],yaw=26,n=16),1000));a.el={'*':'notr'};return a
def yatikbisiklet():
    C=(60.7,43)
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(52+s*15*math.cos(a),44+s*15*math.sin(a));return dict(hip=(-16,46),torso=-22,head=10,hand=(-10,40,21),elbow=(-1,0,.4),foot=[(*p(1),9),(*p(-1),-9)],toe=-50,knee=(.2,1,.05))
    return milli(don_(Anim([K(i) for i in range(9)],[kranks(C,15,(8.7,-1)),sb(yas((-16,37,0),ILERI,EN,14,16,3.4),yas((-41,66,0),nrm((-22*.4,22,0)),EN,20,15,3.2),tup((-34,42,0),(-48,80,0),2.2),tup((-18,8,0),(-18,33,0),2.8),*ayaktaban(-44,88),tup((-44,7,0),(72,17,0),2.6),(7,[((x,y,z),3) for x,y in((44,12),(82,12),(82,58),(50,58)) for z in(-1.4,1.4)]),tup((68,58,0),(60,112,0),2),ekran(58,114,0,64),cubuk((58,96,-16),(58,96,16),1.5),tup((62,96,0),(58,96,0),1.5),tup((-16,34,-21),(-16,34,21),1.8),*[cubuk((-18,40,s*21),(-2,40,s*21),1.6) for s in(1,-1)],*[tup((-16,34,s*21),(-16,40,s*21),1.4) for s in(1,-1)]),floor(-60,95)],yaw=32,n=16),1100))
def _kosuband(egim=0,x0=-68,x1=64):
    """koşu bandı: kayış, yan basamaklar, motor kapağı, direkler ve ekran"""
    s=math.tan(rad(egim));u=(math.cos(rad(egim)),math.sin(rad(egim)),0);c=((x0+x1)/2,(x0+x1)/2*s-1.6,0);L=(x1-x0)/2/u[0];o=[levha(c,u,EN,L,21,1.4,4)]
    for z in(1,-1):o+=[levha(add(add(c,(-u[1],u[0],0),.8),EN,z*25.5),u,EN,L+3,4.4,1.8),tup((x1-6,x1*s+1,z*29),(x1+5,118+x1*s,z*29),2.4),tup((x1+4,110+x1*s,z*29),(x1-26,104+x1*s,z*29),1.9)]
    y=x1*s;return sb(*o,(7,[((x1+a,y+b,z*24),3) for a,b in((2,3),(18,3),(16,12),(4,14)) for z in(1,-1)]),tup((x1+4,112+y,-29),(x1+4,112+y,29),2),ekran(x1+2,124+y,0,72,20,10),*([tup((x1+6,2.6,z*24),(x1+6,y,z*24),2.4) for z in(1,-1)] if egim>3 else []))
def kosband():
    a=kos();a.props=[_kosuband(),floor(-72,82)];return a
def egimyuru(g=9):
    a=kos('yuru')
    for k in a.keys:k['torso']=8 if g>3 else 3
    a.bag=lambda k,t:adim(k,t,g);a.props=[_kosuband(g),floor(-72,82)];return a
def ayakbagi(x,y,z,egim):
    """ayaklıktaki ayağın tarağını saran kayış"""
    f=(math.cos(rad(egim)),math.sin(rad(egim)),0);n=(-f[1],f[0],0);c=add((x,y,z),f,8);q=[add(add(c,n,a),EN,b) for a,b in((-7,6.4),(-3.6,6),(-.9,3.4),(-.5,0),(-.9,-3.4),(-3.6,-6),(-7,-6.4))];return [(4,[(add(p,f,i*1.6),.7) for p in(a,b) for i in(1,-1)]) for a,b in zip(q,q[1:])]
def kurek():
    """kürek makinesi: oturak rayda kayar, ayaklar basamakta, kulp volana bağlı"""
    f=dict(foot=(66,24,9),toe=-46,knee=(.1,1,.1));u=lambda k,y:(lambda S:M(k,hand=(S[0]+math.sqrt(KOL**2-(S[1]-y)**2-9),y,13),elbow=(0,-1,.3)))(omuz_(k)['shL'])
    K=[u(M(f,hip=(22,30),torso=22),54),u(M(f,hip=(-12,30),torso=20),54),u(M(f,hip=(-14,30),torso=-14),54),M(f,hip=(-14,30),torso=-20,hand=(-4,60,14),elbow=(-1,-.2,.3))]
    ot=lambda J,t:[(-30,[yas((J['pel'][0],20.4,0),ILERI,EN,12,13,2.6),tup((J['pel'][0]-7,14.5,0),(J['pel'][0]+7,14.5,0),2.6)])];ka=lambda J,t:[('arka',[cubuk((112,44,0),mid(J['haL'],J['haR']),.5)]),(4,[cubuk(add(mid(J['haL'],J['haR']),EN,-22),add(mid(J['haL'],J['haR']),EN,22),1.5)])]
    o=Anim(K,[ka,ot,sb(tup((-84,11,0),(72,11,0),2.6),tup((-80,3,0),(-80,11,0),2.4),tup((-80,2.6,-20),(-80,2.6,20),2.4),tup((72,11,0),(128,11,0),3),tup((122,2.6,-24),(122,2.6,24),2.4),tup((122,3,0),(122,11,0),2.4),*[ayaklik(66,24,s*9,46,14,6) for s in(1,-1)],*ayakbagi(66,24,9,46),*ayakbagi(66,24,-9,46),tup((72,16,-13),(72,16,13),2),tup((72,11,0),(72,18,0),2),disk((116,34,0),EN,23,11,7),disk((116,34,0),EN,15,13,4),tup((116,52,0),(104,84,0),1.8),ekran(103,88,0,108,11,8)),floor(-95,145)],yaw=30,n=12);o.bag=lambda k,t:u(k,54) if t<=2/3+1e-6 else k;return milli(o)
def kayak():
    k=dict(foot=(0,8.2,11));return Anim([M(k,hip=(0,91),torso=4,arm=(146,5,158,0)),M(k,hip=(-12,84),torso=30,head=-10,arm=(70,5,96,2)),M(k,hip=(-24,78),torso=52,head=-20,arm=(-18,10,-22,8),knee=(1,0,.15))],[lambda J,t:[('arka',[cubuk((46,203,s*9),J['ha'+q],.5) for q,s in(('L',1),('R',-1))])],sb((7,[((x,y,z),2.4) for x in(50,60) for y in(4,208) for z in(-7,7)]),tup((46,206,-14),(46,206,14),2.2),*[disk((46,203,s*9),EN,4,2.4,3) for s in(1,-1)],disk((60,150,0),ILERI,24,9,7),disk((60,150,0),ILERI,15,11,4),ekran(47,128,0,84,10,8),levha((8,1.2,0),ILERI,EN,46,24,1.1),tup((66,2.6,-24),(66,2.6,24),2.4)),floor(-50,80)],yaw=36,n=10)
def kolergo():
    """kol ergometresi: eller karşılıklı kranklarda daire çizer"""
    C=(50,100);k=M(SEAT,hip=(-8,51),torso=4)
    def K(i):
        a=-2*math.pi*i/8;p=lambda s:(C[0]+s*13*math.cos(a),C[1]+s*13*math.sin(a));return M(k,twist=7*math.cos(a),hand=[(*p(1),15),(*p(-1),-15)],elbow=(-.5,-1,.6))
    def f(J,t):
        o=[disk((*C,0),EN,16,9,7),disk((*C,0),EN,10,11,4)]
        for q in 'LR':s=1 if q=='L' else -1;h=J['ha'+q];o+=[cubuk((*C,s*6),(h[0],h[1],s*7.5),1.5),cubuk((h[0],h[1],s*7.5),(h[0],h[1],s*21),1.6)]
        return [('on',o)]
    return milli(don_(Anim([K(i) for i in range(9)],[f,koltuk(-24,8,42,sirt=(46,86),on=62),sb(tup((62,3,0),(62,100,0),2.8),tup((62,100,0),(50,100,0),2.6),tup((62,2.6,0),(80,2.6,0),2.6),tup((78,2.6,-22),(78,2.6,22),2.4),tup((62,100,0),(62,124,0),1.8),ekran(60,126,0,104,11,8)),floor(-55,90)],yaw=34,n=16),1100))
def tirman():
    """dikey tırmanma makinesi: kulp ve basamaklar çapraz iner çıkar"""
    def K(s):
        h=lambda u:134+18*u;f=lambda u:30+15*u;return dict(hip=(-6,104),torso=5,hand=[(30,h(s),17),(30,h(-s),-17)],elbow=(-.6,-1,.4),foot=[(10,f(-s),10),(10,f(s),-10)],toe=0,knee=(1,0,.1))
    def f(J,t):
        o=[]
        for q in 'LR':s=1 if q=='L' else -1;h=J['ha'+q];a=J['an'+q];o+=[cubuk((h[0],h[1],s*11),(h[0],h[1],s*22),1.6),blok((36,h[1],s*11),(3.4,6,3),3),cubuk((h[0],h[1],s*11),(36,h[1],s*11),1.5),levha((a[0]+4,a[1]-7.3,s*10),ILERI,EN,13,6,1.2,4),tup((a[0]+15,a[1]-7.3,s*10),(36,a[1]-7.3,s*10),1.7),blok((36,a[1]-7.3,s*10.5),(3.4,6,3),3)]
        return [('arka',o)]
    return milli(don_(Anim([K(math.sin(2*math.pi*i/8)) for i in range(9)],[f,sb(*[tup((40,3,s*10.5),(40,190,s*10.5),2.2) for s in(1,-1)],tup((40,188,-10.5),(40,188,10.5),2.2),tup((40,100,-10.5),(40,100,10.5),1.8),tup((-34,2.6,0),(56,2.6,0),2.6),tup((-34,2.6,-24),(-34,2.6,24),2.4),tup((54,2.6,-24),(54,2.6,24),2.4),tup((40,130,0),(76,3,0),2.2),ekran(37,172,0,100,9,7)),floor(-50,85)],yaw=32,n=16),1500))
# ---- 1.3 ile gelen makineler ----
def sirtlik(J,yarim=29,plaka=(-12,17)):
    """gövdeyle dönen sırtlık, omuz yastıkları ve tutamaklar; p yerel eksenlerde nokta verir"""
    S,U=ordan_(J),nrm(sub(J['nek'],J['wai']));N=(U[1],-U[0],0);p=lambda a,b,z=0:add(add(add(S,U,a),N,b),EN,z);o=[yas(p(-24,-13.4),U,EN,27,15,3)]
    for s in(1,-1):o+=[yas(p(9.5,-3,s*15.5),N,EN,8.5,5.5,3.4),tup(p(9.5,-19,s*15.5),p(9.5,-10,s*15.5),2),tup(p(-50,-19.5,s*13),p(16,-19.5,s*13),2.2)]
    if plaka:
        for s in(1,-1):o+=[cubuk(p(plaka[0],-19.5,s*13),p(plaka[0],-19.5,s*(yarim+18)),2.3),disk(p(plaka[0],-19.5,s*(yarim+8)),EN,plaka[1],3.6,8),disk(p(plaka[0],-19.5,s*(yarim+12.2)),EN,plaka[1],3.6,8)]
    for q in 'LR':s=1 if q=='L' else -1;H=J['ha'+q];o+=[cubuk(add(H,EN,-s*6),add(H,EN,s*6.5),1.6),cubuk(add(H,EN,s*6.5),p(9.5,-3,s*21),1.5)]
    return o,p
def kolluskat(P,R,f0,f1,t0,ayak,toe,yaw=38):
    """sırtlığı uzun bir kolun ucunda taşıyan squat makinesi: beden P milinin çevresinde kolla birlikte döner"""
    def G(k,t):
        f=rad(f0+(f1-f0)*t);k=dict(hip=(P[0]+R*math.cos(f),P[1]+R*math.sin(f)),torso=t0+(f0-f1)*t,head=-6*t,foot=ayak,toe=toe,tout=12,knee=(1,.2,.3));S=ordan(k);J=omuz_(k);U=nrm(sub(J['nek'],J['wai']));N=(U[1],-U[0],0);h=add(add(S,N,14.7),U,-3.9);return M(k,hand=(h[0],h[1],17),elbow=(.4*N[0]-U[0],.4*N[1]-U[1],.3))
    def f(J,t):
        o,p=sirtlik(J);a=p(-30,-19.5)
        for s in(1,-1):o+=[tup((P[0],P[1],s*27),p(-30,-19.5,s*27),2.6),disk((P[0],P[1],s*27),EN,7,5.6,7)]
        u=nrm(sub((P[0],P[1],0),a));c=add((P[0],P[1],0),u,30);return [(3,o+[tup(p(-30,-19.5,-29),p(-30,-19.5,29),2.2),*[tup((P[0],P[1],s*27),(c[0],c[1],s*27),2.6) for s in(1,-1)],cubuk((c[0],c[1],-30),(c[0],c[1],30),2.3),*[disk((c[0],c[1],s*z),EN,13,3.6,8) for s in(1,-1) for z in(14,18.4)]])]
    d=(math.cos(rad(toe)),-math.sin(rad(toe)),0);n=(-d[1],d[0],0);n=n if n[1]<0 else tuple(-x for x in n);c=add(add((*ayak[:2],0),n,7.2),d,5)
    a=Anim([G(0,0),G(0,1)],[f,sb(levha(c,d,EN,20,30,1.2),*[tup((P[0],3,s*36),(P[0],P[1],s*36),2.8) for s in(1,-1)],*[tup((P[0],P[1],s*36),(P[0],P[1],s*29),2.2) for s in(1,-1)],*[tup((P[0]-34,2.6,s*36),(c[0]+18,2.6,s*36),2.4) for s in(1,-1)],*[tup((P[0]-32,3,s*36),(P[0],P[1]*.8,s*36),2) for s in(1,-1)],tup((P[0]-34,2.6,-36),(P[0]-34,2.6,36),2.4),tup((c[0]+18,2.6,-36),(c[0]+18,2.6,36),2.4)),floor(P[0]-40,55)],yaw=yaw);a.bag=G;return milli(a)
def pendulum():return kolluskat((-81.8,65.6),84,13,-15,-20,(25,9.5,12),-10)
def vsquat():return kolluskat((-102,110),105,-13,-34,-4,(10,9.5,15),-10)
def dikeylegpress():
    """dikey leg press: sırt yerde, kızak iki dik rayda ayaklarla itilir"""
    k=dict(hip=(0,18.6),torso=-90,head=6,toe=180,knee=(-1,.15,.3),hand=(-6,18,32.5),elbow=(-.4,-.4,1))
    def f(J,t):
        a=mid(J['anL'],J['anR']);a=(4,a[1],0);y=a[1]+8.5;o=[levha((a[0]-5,y,0),ILERI,EN,18,28,1.4),tup((a[0]-5,y+3.4,-34),(a[0]-5,y+3.4,34),2.4),tup((a[0]-5,y+3.4,0),(a[0]-5,y+16,0),2.4),cubuk((a[0]-5,y+14,-26),(a[0]-5,y+14,26),2.3)]
        for s in(1,-1):o+=[blok((a[0]-5,y+3.4,s*36.5),(3.2,7,3.2),3),disk((a[0]-5,y+14,s*13),EN,16,3.8,8),disk((a[0]-5,y+14,s*17.6),EN,16,3.8,8)]
        return [(3,o)]
    o=[yas((-26,6,0),ILERI,EN,38,16,3.4),yas((-58,14.6,0),ILERI,EN,7,12,2.4)]
    for s in(1,-1):o+=[cubuk((-1,5,s*36.5),(-1,146,s*36.5),1.6,7),tup((-15,3,s*36.5),(-15,148,s*36.5),2.6),tup((-15,146,s*36.5),(1,146,s*36.5),1.8),tup((-60,2.6,s*36.5),(38,2.6,s*36.5),2.4),cubuk((-14,18,s*32.5),(4,18,s*32.5),1.6),tup((-13,18,s*32.5),(-15,18,s*36),1.4)]
    return milli(Anim([M(k,foot=(-3,97,11)),M(k,foot=(-3,75,11))],[f,sb(*o,tup((-15,146,-36.5),(-15,146,36.5),2.2),tup((36,2.6,-36),(36,2.6,36),2.4),tup((-60,2.6,-36),(-60,2.6,36),2.4)),floor(-75,55)],yaw=36))
def otulegpress(baldir=False):
    """oturarak leg press: ayaklık sabit, koltuk rayda geriye kayar"""
    k=dict(torso=-28,head=6,knee=(.1,1,.18));h=lambda x:dict(hip=(x,36),hand=(x+5,33,24),elbow=(-1,-.2,.4));fA=(70,46,12)
    if not baldir:K=[M(k,h(24),foot=fA,toe=-82),M(k,h(-6),foot=fA,toe=-82)]
    else:
        K=[];to=(78,57)
        for toe in(-62,-112):
            f=(66,46)
            for _ in range(5):
                x=f[0]-math.sqrt(80.5**2-(f[1]-36)**2);q=M(k,h(x),foot=(*f,9),toe=toe);J=solve(q);e=mid(J['toL'],J['toR']);f=(f[0]+to[0]-e[0],f[1]+to[1]-e[1])
            K.append(q)
    def kol(J,t):
        x,y,_=J['pel'];u=nrm((-math.sin(rad(28)),math.cos(rad(28)),0));b=add((x-9.5,y+1,0),u,27);o=[yas((x+4,y-11,0),nrm((1,.1,0)),EN,14,16,3.4),yas(b,u,EN,28,15,3.2),tup((x-2,y-22,0),(x-2,y-14,0),3),tup((x-24,y-21,0),(x+16,y-21,0),2.6),tup((x-20,y-20,0),(x-34,y+30,0),2.4)]
        for s in(1,-1):o+=[cubuk((x-3,y-3,s*24),(x+12,y-3,s*24),1.6),tup((x+2,y-4,s*24),(x+2,y-14,s*17),1.5)]
        return [(3,o)]
    d=(math.cos(rad(82)),math.sin(rad(82)),0);n=(d[1],-d[0],0);c=add(add((*fA[:2],0),n,7.6),d,4)
    return milli(Anim(K,[kol,sb(levha(c,d,EN,22,28,1.4) if not baldir else levha(add((80.5,63,0),d,7.2),d,EN,16.8,28,1.4),*[tup((-52,9.5,s*9),(86,9.5,s*9),2.2) for s in(1,-1)],tup((86,3,0),(86,72,0),3),tup((-48,2.6,-26),(-48,2.6,26),2.4),*[tup((-48,3,s*9),(-48,9,s*9),2) for s in(1,-1)],tup((86,2.6,-28),(86,2.6,28),2.4),tup((86,68,0),(106,68,0),2.2)),*yigin(106,kalk=26),floor(-60,120)],yaw=36))
def kickbackmak():
    """kalça geri itme makinesi: göğüs yastıkta, ayak tepedeki milden sarkan levhayı geriye iter"""
    P=(-38,128);r=88.4;don=lambda x,y,a:(x*math.cos(rad(a))-y*math.sin(rad(a)),x*math.sin(rad(a))+y*math.cos(rad(a)));k=dict(hip=(-4,86),torso=46,head=-20,hand=(52,96,14),elbow=(-.1,-1,.4));g=lambda a:(P[0]+r*math.sin(rad(a)),P[1]-r*math.cos(rad(a)))
    def G(_,t):a=17-36*t;f=g(a);o=don(2,5,-36*t);return M(k,foot=[(f[0]+o[0],f[1]+o[1],9),(-4,AN,-9)],toe=[34+36*t,0],knee=[(1,-.35,.1),(1,0,.1)])
    def f(J,t):
        a=17-36*t;e=g(a);d=nrm(sub(J['toL'],J['hlL']));s_=nrm(sub(J['hlL'],J['anL']));n=nrm(sub(s_,tuple(x*dot(s_,d) for x in d)));c=add(add(J['anL'],n,7.4),d,4.5);w=nrm(sub((*P,0),(*e,0)));m=(c[0],c[1],27);return [(3,[levha((c[0],c[1],9),d,EN,13,9,1.3),tup(add((c[0],c[1],9),n,1.8),add(m,n,1.8),1.9),tup(add(m,n,1.8),(*P,27),2.3),disk((*P,27),EN,7,5,7)])]
    a=Anim([G(0,0),G(0,1)],[f,sb(yas((31.4,97.4,0),(.72,.69,0),EN,17,12,3.2),tup((33.6,95,0),(44,85,0),2.4),tup((44,3,0),(44,88,0),2.8),tup((44,86,0),(52,96,0),2),*[cubuk((52,96,s*3),(52,96,s*22),1.6) for s in(1,-1)],tup((-38,3,34),(-38,132,34),2.8),tup((-38,128,34),(-38,128,27),2.2),tup((-38,2.6,34),(46,2.6,34),2.4),tup((-38,2.6,-24),(-38,2.6,34),2.4),tup((44,2.6,-24),(44,2.6,34),2.4),tup((44,40,0),(68,40,0),2.2)),*yigin(70,kalk=26),floor(-85,85)],yaw=34);a.bag=G;return milli(a)
def cokkalca(yon='arka'):
    """çok yönlü kalça makinesi: rulo uyluğu iter, mil kalça ekleminin hizasında. arka: geriye, yan: dışa"""
    H=99.6;k=dict(hip=(0,H),hand=(33,112,18),elbow=(-.2,-1,.4));s=(0,3,0,3,90)
    if yon=='arka':L=[(42,3,30,2,120),(-20,3,-26,2,52)];k['torso']=6
    else:L=[(0,2,0,4,90),(0,36,0,38,90)]
    def f(J,t):
        h,n=J['hiL'],J['knL'];u=nrm(sub(n,h))
        if yon=='arka':b=nrm((u[1],-u[0],0));b=b if b[0]<0 else tuple(-x for x in b);c=add(add(h,u,35),b,11.8);z=34;m=(h[0],h[1],z);e=add(add(m,(u[0],u[1],0),35),b,11.8);return [(3,[merdane((e[0],e[1]),0,22,4.6),cubuk((e[0],e[1],2),(e[0],e[1],z),1.5),tup(m,(e[0],e[1],z),2.2),disk(m,EN,8,5,7)])]
        b=nrm((0,-u[2],u[1]));b=b if b[2]>0 else tuple(-x for x in b);x0=-26;m=(x0,h[1],h[2]);e=add(add(m,u,35),b,11.6);return [(3,[silindir(add(e,ILERI,15),add(e,ILERI,36),4.6),cubuk(e,add(e,ILERI,35),1.5),tup(m,e,2.2),disk(m,ILERI,8,5,7)])]
    o=[levha((2,8.6,-10),ILERI,EN,17,10,1.3),tup((2,3,-10),(2,7.5,-10),4),tup((36,3,0),(36,114,0),2.8),cubuk((33,112,-25),(33,112,25),1.6),tup((36,112,0),(33,112,0),1.8)]
    if yon=='arka':o+=[tup((0,3,42),(0,H+2,42),2.8),tup((0,H,42),(0,H,37),2.2),tup((0,2.6,42),(36,2.6,42),2.4),tup((36,2.6,-24),(36,2.6,42),2.4),tup((-2,2.6,-14),(-2,2.6,42),2.4)];y=yigin(68,kalk=24)
    else:o+=[tup((-34,3,10),(-34,H+2,10),2.8),tup((-34,H,10),(-29,H,10),2.2),tup((-34,2.6,0),(36,2.6,0),2.4),tup((-34,2.6,-22),(-34,2.6,24),2.4),tup((36,2.6,-24),(36,2.6,24),2.4)];y=yigin(-58,kalk=24)
    return milli(Anim([M(k,leg=[L[0],s]),M(k,leg=[L[1],s])],[f,sb(*o,tup((36 if yon=='arka' else -34,60,0),(66 if yon=='arka' else -56,60,0),2)),*y,floor(-60,80)],yaw=34 if yon=='arka' else 62))
def sirtmak():
    """bel makinesi: rulo kürek kemiklerinin arkasında, kollar kalça hizasındaki milde döner"""
    k=M(SEAT,hip=(0,51));K=[gogusel(M(k,torso=t),13,14,7) for t in(40,-14)]
    def f(J,t):
        U=nrm(sub(J['nek'],J['wai']));N=(U[1],-U[0],0);h=(0,53);L=dot(sub(ordan_(J),(*h,0)),U)-4;c=add(add((*h,0),U,L),N,-15.4);o=[merdane((c[0],c[1]),-18,18,5),cubuk((c[0],c[1],-30),(c[0],c[1],30),1.5)]
        for s in(1,-1):o+=[tup((*h,s*30),(c[0],c[1],s*30),2.2),disk((*h,s*30),EN,6.5,5,7)]
        return [(3,o)]
    d=(math.cos(rad(28)),math.sin(rad(28)),0)
    for q in K:q.update(foot=(48,14,12),toe=-28,knee=(.2,1,.15))
    return milli(Anim(K,[f,koltuk(-15,17,on=52),sb(yas((-18,50,0),YUKARI,EN,8,13,3),*[tup((0,53,s*36),(-30,53,s*36),2.4) for s in(1,-1)],*[tup((0,53,s*36),(0,53,s*32),2) for s in(1,-1)],*[tup((-30,3,s*36),(-30,53,s*36),2.4) for s in(1,-1)],tup((-30,2.6,-36),(-30,2.6,36),2.4),levha(add(add((48,14,0),(d[1],-d[0],0),7.2),d,5),d,EN,14,22,1.2),tup((52,3,0),(52,8,0),2.4),merdane((33,66.4),-17,17,4.4),*[tup((33,66.4,s*22),(18,40,s*22),1.6) for s in(1,-1)],cubuk((33,66.4,-22),(33,66.4,22),1.4),tup((18,40,-22),(18,40,22),1.8)),*yigin(-56,kalk=24),floor(-70,70)],yaw=48))
def basta(J,y,z):
    """dik duran başta y yükseklikteki, orta eksenin z cm önündeki nokta: baş eğilince nerede. (nokta, başın ekseni)"""
    o=lambda v:(v[1],-v[0],0);u=nrm(sub(J['nek'],J['wai']));d=nrm(sub(J['ne2'],J['nek']));h=nrm(add(u,d));b=add(add(J['nek'],u,3.6),o(u),-1.1);k=add(add(b,h,8.6),o(h),2.8);return add(add(k,d,y-152.2),o(d),z-1.7),d
def boyunmak(yon='on'):
    """boyun makinesi: yastık alında (on) ya da kafatasının arkasında (arka) durur, mil başın döndüğü yerdedir"""
    k=M(SEAT,hip=(0,51),hand=(14,66,24),elbow=(-.6,-.6,.8));s=1 if yon=='on' else -1;K=[M(k,torso=0,head=h) for h in((-22,30) if yon=='on' else (32,-18))]
    yer=lambda J:basta(J,162.6,14.8) if yon=='on' else basta(J,159.5,-12.6)
    (a,_),(b,_)=[yer(solve(q)) for q in K];w=-rad(K[1]['head']-K[0]['head'])/2;P=(sum((a[0],b[0]))/2-(b[1]-a[1])/2/math.tan(w),(a[1]+b[1])/2+(b[0]-a[0])/2/math.tan(w))   # yastığın döndüğü nokta
    def f(J,t):
        n=P;c,U=yer(J);N=(U[1],-U[0],0);h=add(add(c,N,s*4.4),U,2.2 if yon=='on' else 0);o=[yas(c,U,EN,1.2 if yon=='on' else 2,6,2.7),tup(h,add(h,EN,29),1.8),tup(h,add(h,EN,-29),1.8)]
        for z in(29,-29):o+=[tup((n[0],n[1],z),add(h,EN,z),1.9),disk((n[0],n[1],z),EN,5.5,4.4,7)]
        return [(3,o)]
    n=P;return milli(Anim(K,[f,bagla(-60,(n[0],n[1],38),-40,14),koltuk(-14,20,sirt=(44,90),on=26),sb(*[tup((-36,3,z),(-36,n[1],z),2.4) for z in(34,-34)],*[tup((-36,n[1],z),(n[0]+2,n[1],z),2.4) for z in(34,-34)],tup((-36,2.6,-34),(-36,2.6,34),2.4),*[cubuk((14,59,z*24),(14,73,z*24),1.6) for z in(1,-1)],*[tup((14,59,z*24),(4,40,z*18),1.6) for z in(1,-1)],tup((4,40,-18),(4,40,18),1.8)),*yigin(-60,kalk=14),floor(-75,50)],yaw=48 if yon!='on' else -48))
def makesek():
    """donkey calf makinesi: yastık belin altına oturur, önkollar destekte"""
    P=(-92,96);kol=(20,4,94,-6);S0=omuz_(omuzy(dict(hip=(-6,95)),104,50,120))['shL']   # omuz ve ön kol yerinde kalır, yalnız kalça yükselir
    def G(_,t):
        a,q=topuk(t,13.5);k=dict(hip=(-6,a[1]+81.6),head=-14,foot=(*a,9),toe=q,tout=4,arm=kol);k=omuzy(k,S0[1],50,120);return M(k,hip=(k['hip'][0]+S0[0]-omuz_(k)['shL'][0],k['hip'][1]))
    def f(J,t):
        c=(J['pel'][0]-7,J['pel'][1]+12.4);c=daire(P,(-13,107),y=c[1]+.6);u=nrm(sub((*c,0),(*P,0)));v=(-u[1],u[0],0);e=add((*c,0),v,4.4);o=[yas((*c,0),u,EN,9,15,3.6),tup(add(e,EN,-25),add(e,EN,25),2)]
        for s in(1,-1):o+=[tup(add(e,EN,s*25),(*P,s*25),2.2),disk((*P,s*25),EN,6,5,7)]
        w=add(e,u,-36);return [(3,o+[cubuk((w[0],w[1],-42),(w[0],w[1],42),2.3),*[disk((w[0],w[1],s*z),EN,15,3.6,8) for s in(1,-1) for z in(31,35.4)]])]
    S=solve(G(0,0));y=S['elL'][1]-.8;return kalk(G,[f,sb(yas((S['haL'][0]-10,y-6,0),ILERI,EN,16,20,3),tup((S['haL'][0]-10,3,0),(S['haL'][0]-10,y-9,0),2.8),tup((P[0],2.6,0),(S['haL'][0]+10,2.6,0),2.4),*[tup((P[0],3,s*31),(P[0],P[1],s*31),2.6) for s in(1,-1)],*[tup((P[0],P[1],s*31),(P[0],P[1],s*26),2) for s in(1,-1)],tup((P[0],2.6,-31),(P[0],2.6,31),2.4),tup((S['haL'][0]-10,2.6,-24),(S['haL'][0]-10,2.6,24),2.4)),basamak(),floor(-100,70)],38)
def tibmak():
    """tibialis makinesi: topuk basamakta, ayak sırtı yastıklı kolu yukarı çeker"""
    k=dict(hip=(0,62),knee=(.4,1,.05),tout=0,torso=-6,hand=(-6,49,20),elbow=(-1,0,.4))
    def f(J,t):
        a=mid(J['anL'],J['anR']);d=nrm(sub(mid(J['toL'],J['toR']),mid(J['hlL'],J['hlR'])));n=(-d[1],d[0],0);c=add(add(a,d,11.5),n,4.4);o=[merdane((c[0],c[1]),-15,15,4),cubuk((c[0],c[1],-20),(c[0],c[1],20),1.4)]
        for s in(1,-1):o+=[tup((a[0],a[1],s*20),(c[0],c[1],s*20),1.9),disk((a[0],a[1],s*20),EN,5,4,7)]
        w=add(a,d,30);v=add(a,d,12);return [(3,o+[tup((v[0]+n[0]*4,v[1]+n[1]*4,20),(w[0],w[1],20),1.8),cubuk((w[0],w[1],14),(w[0],w[1],32),2),disk((w[0],w[1],25),EN,11,3.4,8),disk((w[0],w[1],29),EN,11,3.4,8)])]
    return milli(Anim([M(k,foot=(43,18.2,8),toe=30),M(k,foot=(43,19.7,8),toe=-20)],[f,koltuk(-14,20,53,sirt=(48,84),on=30),sb((4,[((x,y,z),1.2) for x in(35,42) for y in(4,12) for z in(-15,15)]),tup((38,2.6,-24),(38,2.6,24),2.4),*[tup((43,3,s*25.5),(43,19,s*25.5),2) for s in(1,-1)],*[tup((43,19,s*25.5),(43,19,s*22),1.6) for s in(1,-1)],tup((30,2.6,0),(43,2.6,0),2.4),tup((43,2.6,-25.5),(43,2.6,25.5),2.2),*[cubuk((-12,49,s*20),(2,49,s*20),1.6) for s in(1,-1)],*[tup((-5,48,s*13),(-5,48,s*20),1.4) for s in(1,-1)]),floor(-50,85)],yaw=42))
# ---- Smith ve kablo ekleri ----
def smithgeri():
    """Smith geri lunge: bar düz iner, bir ayak geriye adım atar"""
    kn=(1,-.2,.05);K=[dict(hip=(0,84),torso=2,foot=[(20,AN,9),(20,AN,-9)],toe=[0,0]),dict(hip=(0,80),torso=4,foot=[(20,AN,9),(-14,20,-9)],toe=[0,38],knee=kn),dict(hip=(0,70),torso=6,foot=[(20,AN,9),(-50,14.5,-9)],toe=[0,50],knee=kn),dict(hip=(0,50),torso=8,foot=[(20,AN,9),(-50,14,-9)],toe=[0,58],knee=kn)];bx=lambda k:BACK(omuz_(k))[0];X=bx(K[0])
    for k in K:
        for _ in range(3):k['hip']=(k['hip'][0]+X-bx(k),k['hip'][1])
    return sirtbar(Anim([sirtel(k) for k in K],[bar(r=16,L=60,at=lambda J:(X,BACK(J)[1],0)),rail(X),floor(-65,50)],yaw=38,n=12))
def smithsinav(y=81):
    """Smith barında eğimli şınav: bar sabit, göğüs bara iner"""
    X=20.5;d=math.hypot(X+78,y-14.5);q=math.degrees(math.atan2(y-14.5,X+78));lo=govde(q+math.degrees(math.asin(14.6/d)));a,b=45,80
    for _ in range(24):   # üstte kollar düz
        m=(a+b)/2;S=omuz_(govde(m))['shL']
        if math.dist(S,(X,y,25))<58.4:a=m
        else:b=m
    k=dict(hand=(X,y,25),head=-6);return milli(Anim([M(govde(m),k,elbow=(-.8,-.1,.9)),M(lo,k,elbow=(-.8,-.1,.9))],[bar(L=60,plate=False,at=lambda J:(X,y,0)),rail(X),floor(-95,75)],yaw=26))
def kabloy():
    a=raise_('y');a.props=[cable([(66,6,13),(66,6,-13)],to='LR'),floor(-45,75)];return a
def kablogoblet():
    a=squat('goblet');a.props=[cable((64,5,0),grip=8),floor(-50,75)]
    for k in a.keys:k['hand']=(k['hand'][0],k['hand'][1]+2,9)
    return a
def kablordl():
    a=rdl('bar');a.props=[cable((66,5,0),grip=12),floor(-50,75)];return a
def caprazarka():
    """çapraz kablo arka omuz: iki el karşı makaranın kablosunu tutar, kollar öne çaprazdan yana açılır"""
    k=dict(hip=(0,88),torso=2);return Anim([M(k,arm=(84,-26,88,-32)),M(k,arm=(86,80,90,76))],[cable((44,146,-100),to='L'),cable((44,146,100),to='R'),floor(-45,70)],yaw=62)
def smithsumo():return squat('smith',w=34,tout=35,d=54,torso=22)
def smithcalfotur():
    a=calf('bar','otur');X=solve(a.bag(0,.5))['haL'][0];y=lambda J:J['haL'][1];G0=a.bag;G=lambda _,t:(lambda k:M(k,hand=(X,*k['hand'][1:])))(G0(0,t));a.bag=G;a.keys=[G(0,0),G(0,1)];a.props[0]=bar(r=13,L=60,at=lambda J:(X,y(J),0));a.props.insert(1,rail(X));return a
