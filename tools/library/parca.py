"""Ekipman parçaları: barlar, sehpalar, kablolar ve makine takımı (boyalı boru, döşeme, ağırlık yığını, kablo kulesi, Smith kafesi)."""
from body import *
EN=(0,0,1);ILERI=(1,0,0);YUKARI=(0,1,0)
def ring(c,r,axis=(0,0,1),n=40):
    a=nrm(axis);u=nrm(cross(a,(0,1,0))) if abs(a[1])<.9 else nrm(add((1,0,0),a,-a[0]));v=cross(a,u)
    return [(add(add(c,u,r*math.cos(2*math.pi*i/n)),v,r*math.sin(2*math.pi*i/n)),1.2) for i in range(n)]
# ---- parçalar ----
def tup(a,b,w=2.4,f=7):
    """a'dan b'ye kare boru, w yarı kalınlık"""
    u=nrm(sub(b,a));n=(1,0,0) if abs(u[1])>.95 else nrm(cross(u,(0,1,0)));m=cross(u,n);k=w-.7;return (f,[(add(add(p,n,s*k),m,q*k),.7) for p in(a,b) for s in(1,-1) for q in(1,-1)])
def cubuk(a,b,r=1.6,f=3):return (f,[(a,r),(b,r)])
def yas(c,u,v,hu,hv,r=3):
    """döşeme: c orta, u ve v kenar yönleri, hu ve hv yarı boylar"""
    return (4,[(add(add(c,u,i*hu),v,j*hv),r) for i in(1,-1) for j in(1,-1)])
def disk(c,ax,r,kal=2.6,f=4):
    """düz yüzlü disk: c orta, kal kalınlık. f: 4 kauçuk, 8 makine plakası, 3 metal, 7 boyalı"""
    u=nrm(ax);k=max(.05,kal/2-1.2);n=16 if r<9 else 28;return (f,ring(add(c,u,-k),max(.4,r-1.2),u,n)+ring(add(c,u,k),max(.4,r-1.2),u,n))
def levha(c,u,v,hu,hv,r=1.1,f=7):
    """ince levha: basamak, ayak tabanlığı, kapak"""
    return (f,[(add(add(c,u,i*(hu-r)),v,j*(hv-r)),r) for i in(1,-1) for j in(1,-1)])
def merdane(c,z0,z1,r=4.6):return silindir((c[0],c[1],z0),(c[0],c[1],z1),r)
def sb(*p):
    """yerinde duran parçalar"""
    return lambda J,t:[('arka',list(p))]
def blok(c,h,f=8,r=.5):return (f,[(tuple(c[i]+s[i]*max(0,h[i]-r) for i in range(3)),r) for s in((a,b,d) for a in(1,-1) for b in(1,-1) for d in(1,-1))])
def yigin(x,z=0,kalk=24,iler=None,n=9,m=4,yan=False,tepe=None,direk_=True):
    """ağırlık yığını: n plaka durur, m plaka seçilidir ve hareketle kalkar. yan: plakalar x boyunca geniş"""
    d=4.3;son=9+(n+m)*d;tp=tepe or son+kalk+12;g=lambda w,y,e=0:(x+w,y,z+e) if yan else (x+e,y,z+w);H=(11.5,1.95,6) if yan else (6,1.95,11.5)
    def f(J,t):
        s=kalk*max(0,min(1.6,iler(J,t) if iler else t));o=[blok((x,9+i*d+(s if i>=n else 0),z),H) for i in range(n+m)]
        return [('arka',o+[cubuk(g(0,son-2+s),g(0,son+6+s),1.3),cubuk(g(0,son+6+s),g(0,tp),.5)])]
    p=[cubuk(g(w,4),g(w,tp),.95) for w in(6.5,-6.5)]+[tup(g(-17 if direk_ else -12,3),g(17 if direk_ else 12,3))]
    if direk_:p+=[tup(g(w,3),g(w,tp+2)) for w in(16.5,-16.5)]+[tup(g(-17,tp+2),g(17,tp+2))]
    return [f,sb(*p)]
def bagla(x,P,taban,kalk=24,alt=10,r=4.2):
    """yığından mile giden kablo: tepedeki makaradan iner, yere yakın gelir, P'deki göbeğe çıkar. taban: iskeletin yerdeki borusunun ucu"""
    s=1 if P[0]>x else -1;tp=76.9+kalk;a=x+s*2*r;c=(a+s*r,alt,0);z=P[2];K=lambda p,q:cubuk(p,q,.5);mk=lambda c:disk(c,EN,r+.6,2.2,3)
    o=[tup((x,2.6,0),(taban,2.6,0)),tup((x,tp+2,0),(x+s*r,tp+2,0),1.4),mk((x+s*r,tp,0)),K((a,tp,0),(a,alt,0)),tup((c[0],2.6,0),c,1.4),mk(c)]
    if P[1]<26:return sb(*o,K((c[0],alt-r,0),(P[0],P[1]-r,z)),mk(P))
    return sb(*o,K((c[0],alt-r,0),(P[0],alt-r,z)),tup((P[0],2.6,0),(P[0],2.6,z),2),tup((P[0],2.6,z),(P[0],alt,z),1.4),mk((P[0],alt,z)),K((P[0]+s*r,alt,z),(P[0]+s*r,P[1],z)),mk(P))
def baglust(x,P,y,kalk=24,z=0,r=4.2):
    """mili yukarıda olan makine: yığının kablosu tepeye çıkar, y yüksekliğinde mile gider. z: iki göbeğin orta çizgiden uzaklığı"""
    s=1 if P[0]>x else -1;c=(x+s*r,y-r,0);return sb(cubuk((x,72+kalk,0),(x,y-r,0),.5),disk(c,EN,r+.6,2.2,3),tup(c,(c[0],y+4,0),1.4),*[cubuk((c[0],y,0),(P[0],y,q),.5) for q in({z,-z})])
def koltuk(x0,x1,y=42,w=14,sirt=None,on=None,govde_=True,kalin=3.2):
    """makine oturağı: döşeme, sırtlık ve boyalı ayaklar. sirt=(uzunluk, açı)"""
    xm=(x0+x1)/2;o=[yas((xm,y,0),ILERI,EN,(x1-x0)/2,w,kalin)];on=x1+4 if on is None else on
    if govde_:o+=[tup((xm+2,3,0),(xm+2,y-3.5,0),2.8),tup((x0-26,2.6,0),(on,2.6,0),2.6),tup((on,2.6,-21),(on,2.6,21),2.6)]
    if sirt:
        L,a=sirt;u=(-math.cos(rad(a)),math.sin(rad(a)),0);b=add((x0,y+5,0),u,L/2);n=(-u[1],u[0],0);o.append(yas(b,u,EN,L/2-3,w,kalin))
        if govde_:h=add(b,n,5.4);o+=[tup(add(h,u,-L*.36),add(h,u,L*.3),2.2),tup(add(h,u,-L*.05),(x0-24,3,0),2.4)]
    return sb(*o)
def bar(r=15,L=48,ez=0,plate=True,at=None):
    """ez: kıvrımlı bar; 1 alttan, -1 üstten tutuş. Tutulan bölüm başparmak tarafı yüksek duracak şekilde eğimlidir"""
    def f(J,t):
        c=at(J) if at else mid(J['haL'],J['haR']);a=(0,0,1);U=L-2.5 if plate else L+8;o=[(-1 if at else 0,[cubuk(add(c,a,-U),add(c,a,U),1.15)])]
        if ez:
            z=abs(J['haL'][2]-J['haR'][2])/2;d=nrm(sub(J['haL'],J['wrL']));p=nrm((-d[1],d[0],0));Y=[(max(z-11,1.5),0),(z-6,-2.7*ez),(z+6,2.7*ez),(z+11,0),(U,0)];g=lambda s,v:add(add(c,a,s*v[0]),p,v[1])
            o=[(0,[cubuk(g(-1,Y[0]),g(1,Y[0]),1.15)]+[cubuk(g(s,u),g(s,v),1.15) for s in(1,-1) for u,v in zip(Y,Y[1:])])]
        if plate:
            # kovan, bilezik, plaka ve göbeği
            for s in(1,-1):g=lambda v:add(c,a,s*v);o.append((s*30,[cubuk(g(L-1.5),g(L+11),2.35),disk(g(L-2.4),a,3.6,.6,3),disk(g(L+1.6),a,r,2.6),disk(g(L+1.6),a,3.4,3.4,3)]))
        return o
    return f
def db(axis=None,side='LR',r=5.2,L=8):
    """axis(J,q,t) dambılın yönü; varsayılan yan"""
    def f(J,t):
        o=[]
        for q in side:
            h=J['ha'+q];a=nrm(axis(J,q,t)) if callable(axis) else nrm(axis or (0,0,1))
            o.append((8,[(3,[(add(h,a,-L),1.4),(add(h,a,L),1.4)]),(4,ring(add(h,a,L),r-.8,a,16)+ring(add(h,a,L+4),r-.8,a,16)),(4,ring(add(h,a,-L),r-.8,a,16)+ring(add(h,a,-L-4),r-.8,a,16))]))
        return o
    return f
def silindir(a,b,r):
    """iki ucu düz silindir"""
    e=nrm(sub(b,a));return (4,ring(a,r,e,16)+ring(b,r,e,16))
def cable(frm,to='mid',grip=9,z='arka'):
    def f(J,t):
        if to=='anL':u=nrm(sub(J['knL'],J['anL']));b=add(J['anL'],u,7)
        T={'mid':lambda:[mid(J['haL'],J['haR'])],'LR':lambda:[J['haL'],J['haR']],'L':lambda:[J['haL']],'R':lambda:[J['haR']],'anL':lambda:[b]}[to]();F=frm if isinstance(frm,list) else [frm]*len(T)
        o=[(z,[(3,[(a,.5),(b,.5)])]) for a,b in zip(F,T)]
        if to=='anL':o.append(('arka',[silindir(add(J['anL'],u,4.6),add(J['anL'],u,9.4),4.7)]))   # bileklik
        if to=='mid' and grip:c=T[0];g=max(grip,abs(J['haL'][2]-J['haR'][2])/2)+5;o.append((6,[(3,[(add(c,(0,0,1),-g),1.3),(add(c,(0,0,1),g),1.3)])]))
        return o
    f.uc=frm if isinstance(frm,list) else [frm];return f
def box(pts,r=3,fill=4,z=None):
    """sabit parça: noktaların dışbükey zarfı"""
    return lambda J,t:[(z if z is not None else -20,[(fill,[(p if len(p)>2 else (*p,0),r) for p in pts])])]
def bench(x0,x1,y=42,w=13,back=None,z='arka',legs=True):
    """düz sehpa; back=(uzunluk, açı) sırtlık, x0 ucunda"""
    o=[(4,[((x,y,s*w),2.8) for x in(x0,x1) for s in(1,-1)])]
    if legs:
        o.append(tup((x0+3,y-5,0),(x1-3,y-5,0),2.2));A=[x0+8,x1-8]
        for x in A:o+=[tup((x,4.5,0),(x,y-7,0),2.2),tup((x,2.2,-17),(x,2.2,17),2.2)]
        o.append(tup((A[0],3.4,0),(A[1],3.4,0),1.8))
    if back:
        L,a=back;u=(-math.cos(rad(a)),math.sin(rad(a)),0);n=(-u[1],u[0],0);p=(x0,y+1,0);o.append((4,[(add(add(p,u,l),EN,s*w),2.8) for l in(0,L) for s in(1,-1)]))
        if legs:
            q=add(p,n,4.9);e=add(q,u,L*.5);E=(min(e[0]+2,x0-14),3.4,0);o+=[tup(add(q,u,3),add(q,u,L*.86),2),tup(e,E,1.9),tup(E,(x0+8,3.4,0),1.8),tup((E[0],2.2,-17),(E[0],2.2,17),2.2)]
    return lambda J,t:[(z,o)]
def rail(x=0,z=52,y=205):
    """Smith kafesi: barın kaydığı iki dik ray, arkasında taşıyıcı direkler. Kızaklar ellerin yüksekliğindedir"""
    o=[]
    for s in(1,-1):o+=[cubuk((x,5,s*z),(x,y-3,s*z),1.5,7),tup((x-13,3,s*z),(x-13,y,s*z),2.6),tup((x-13,y-3,s*z),(x+2,y-3,s*z),1.8),tup((x-46,2.6,s*z),(x+42,2.6,s*z),2.4)]
    o+=[tup((x-13,y-2,-z),(x-13,y-2,z),2.2),tup((x-46,2.6,-z),(x-46,2.6,z),2.2)]
    f=lambda J,t:[('arka',o+[blok((x,(J['haL'][1]+J['haR'][1])/2,s*z),(2.7,5.5,2.7),3) for s in(1,-1)])];f.ray=True;return f
def kule(F,e,uz,H=None):
    """ayarlı kablo kulesi: F makaranın yeri, e kulenin durduğu yön, uz(J,t) kablonun dışarı çekilen boyu (cm)"""
    P=lambda a,y,s=0:(F[0]+e[0]*a+e[2]*s,y,F[2]+e[2]*a+e[0]*s);H=H or max(206,F[1]+9);k=(e[2],0,e[0]);y=max(5,F[1])
    o=[disk(P(2.4,y),k,4.8,2.4,3),blok(P(7.6,y),(3.4,4.6,3.4),3),tup(P(11,3),P(11,H),2.6),tup(P(4,2.6),P(40,2.6),2.4),tup(P(6,2.6,-21),P(6,2.6,21),2.4),tup(P(11,H),P(28,H),2.2)]
    c=P(28,0);return [*yigin(c[0],c[2],60,lambda J,t:uz(J,t)/60,yan=abs(e[2])>.5,tepe=H-4),sb(*o)]
def kuleler(a):
    """hareketteki her kablonun sabit ucuna kule koyar"""
    def boylar(p):
        """kablo boyları: en kısa hâline göre uzama"""
        kis=[]
        def L(J,t,i):A,B=[c for _,q in p(J,t) for f,c in q if f==3 and len(c)==2 and c[0][1]<=.5][i];return math.dist(A[0],B[0])
        def uz(i):
            def f(J,t):
                if not kis:
                    K=[a.pose(k/8) if not a.bag else a.bag(a.pose(k/8),k/8) for k in range(9)];JJ=[solve(k) for k in K];kis.extend(min(L(j,m/8,n) for m,j in enumerate(JJ)) for n in range(len(p.uc)))
                return max(0,L(J,t,i)-kis[i])
            return f
        return uz
    o=[];n=0
    for p in a.props:
        for i,F in enumerate(getattr(p,'uc',())):
            e=(0,0,math.copysign(1,F[2])) if abs(F[2])>max(25,abs(F[0])*.9) else (math.copysign(1,F[0]),0,0);o+=kule(F,e,boylar(p)(i));n+=abs(e[2])
        if len(getattr(p,'uc',()))==2 and n==2:F=p.uc[0];z=abs(F[2])+11;H=max(206,F[1]+9);o.append(sb(tup((F[0],H,-z),(F[0],H,z),2.2)))
    a.props=list(a.props)+o;return a
def floor(x0=-45,x1=45,w=32):return lambda J,t:[(-2000,[(5,[((x,0,z),2) for x in(x0,x1) for z in(-w,w)])])]
