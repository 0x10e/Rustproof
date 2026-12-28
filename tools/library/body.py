"""Eklemli manken: iki anahtar duruştan ara duruşları hesaplar, tools/karakter bunları bedene giydirir.
Eksenler: x ileri (yüzün baktığı yön), y yukarı, z sola (+) / sağa (-). Birim yaklaşık cm. Kemik boyları hiç değişmez."""
import math
UA,FA,HD=27,24,8; TH,SH,AN=42,41,6; SP=48; SHW,HPW=18,10
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b,k=1):return tuple(x+y*k for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def nrm(a):
    l=math.sqrt(dot(a,a)) or 1;return tuple(x/l for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def lerp(a,b,t):
    if a is None or b is None:return a if b is None else b
    if isinstance(a,(tuple,list)):return tuple(lerp(x,y,t) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return a+(b-a)*t
    return a
rad=math.radians
def D(a,o=0,s=1):
    """a: 0 aşağı, 90 ileri, 180 yukarı, -90 geri. o: dışa açılma."""
    a,o=rad(a),rad(o);return(math.sin(a)*math.cos(o),-math.cos(a)*math.cos(o),s*math.sin(o))
def ik(a,t,l1,l2,pole):
    d=sub(t,a);L=math.sqrt(dot(d,d));m=l1+l2-.05
    if L>m:t=add(a,nrm(d),m);L=m
    L=max(L,abs(l1-l2)+.05);u=nrm(sub(t,a));c=(l1*l1+L*L-l2*l2)/(2*l1*L);p=sub(pole,tuple(x*dot(pole,u) for x in u))
    p=nrm(p) if dot(p,p)>1e-6 else (0,0,1)
    return add(add(a,u,l1*c),p,l1*math.sqrt(max(0,1-c*c))),t
def pr(s,v):
    """(sol, sağ) çifti ya da ikisi için ortak değer"""
    return v[0 if s>0 else 1] if isinstance(v,list) else v
def solve(k,_n=0):
    """k: hip, torso, curl, lean, twist, head | arm=(ua,uo,fa,fo) ya da hand=(x,y,z)+elbow | leg=(ta,to,sa,so) ya da foot=(x,y,z)+knee | toe"""
    J={};AY=[];h=k.get('hip',(0,89));h=(h[0],h[1],h[2] if len(h)>2 else 0);J['pel']=h
    def up(t,l):t,l=rad(t),rad(l);return(math.sin(t)*math.cos(l),math.cos(t)*math.cos(l),math.sin(l))
    t=k.get('torso',0);l=k.get('lean',0);c=k.get('curl',0);u1=up(t,k.get('lean0',l*.4));u2=up(t+c,l)
    J['wai']=add(h,u1,SP*.42);ch=add(J['wai'],u2,SP*.58)
    f=(math.cos(rad(t+c)),-math.sin(rad(t+c)),0);ax=nrm(cross(f,u2));w=rad(k.get('twist',0));ax=nrm(add(tuple(x*math.cos(w) for x in ax),f,math.sin(w)))
    if ax[2]<0 and abs(ax[2])>.3:ax=tuple(-x for x in ax)
    hax=k.get('hipaxis',(0,0,1));hax=nrm(hax)
    sh=k.get('shrug',0);hd=up(t+c+k.get('head',0),l+k.get('headlean',0));J['nek']=add(ch,u2,3);J['ne2']=add(J['nek'],hd,4);J['he1']=add(J['nek'],hd,11);J['he2']=add(J['nek'],hd,16)
    hf=(math.cos(rad(t+c+k.get('head',0))),-math.sin(rad(t+c+k.get('head',0))),0);J['he1']=add(J['he1'],hf,2);J['nos']=add(add(J['he1'],hf,8.5),hd,2.5)
    for s,q in((1,'L'),(-1,'R')):
        S=add(add(ch,ax,s*SHW),u2,sh-2);J['sh'+q]=S
        J['tw'+q]=add(add(J['wai'],ax,s*7),u1,2);J['hb'+q]=add(h,hax,s*7)
        hand=pr(s,k.get('hand'));arm=pr(s,k.get('arm'))
        if hand is not None:
            T=(hand[0],hand[1],s*hand[2] if not isinstance(k.get('hand'),list) else hand[2]);po=pr(s,k.get('elbow',(-.3,-1,.5)));po=(po[0],po[1],s*po[2]);dz=pr(s,k.get('duz',0)) or 0
            T=add(T,k.get('avuc',(-2,-1.7,0)),dz);l2=FA+HD*(1-dz);e=math.dist(S,T)-UA-l2+.1
            if e>0:S=add(S,nrm(sub(T,S)),min(e,3.5));J['sh'+q]=S   # kürek kemiği hedefe doğru kayar
            E,W=ik(S,T,UA,l2,po)
        else:
            a=arm or (0,6,8,2);E=add(S,D(a[0],a[1],s),UA);W=add(E,D(a[2],a[3],s),FA+HD)
        d=nrm(sub(W,E));J['el'+q]=E;wr=add(W,d,-HD*(1-(dz if hand is not None else 0)));J['wr'+q]=wr;b=rad(pr(s,k.get('wrist',0)));d=(d[0]*math.cos(b)-d[1]*math.sin(b),d[0]*math.sin(b)+d[1]*math.cos(b),d[2])
        if hand is not None and dz:py=pr(s,k.get('parmak',(1,0,.12)));d=nrm(lerp(d,nrm((py[0],py[1],s*py[2])),dz))
        J['ha'+q]=add(wr,d,HD)
        H=add(h,hax,s*HPW);J['hi'+q]=H;leg=pr(s,k.get('leg'));toe=pr(s,k.get('toe',0));tout=pr(s,k.get('tout',8))
        if leg is not None:
            K=add(H,D(leg[0],leg[1],s),TH);A=add(K,D(leg[2],leg[3],s),SH);fd=leg[2]+90 if len(leg)<5 else leg[4]
            fv=D(fd,0,s);on_=D(leg[0]+90,0,s)
        else:
            F=pr(s,k.get('foot',(0,AN,11)));F=(F[0],F[1],s*F[2] if not isinstance(k.get('foot'),list) else F[2]);po=pr(s,k.get('knee',(1,0,.2)));po=(po[0],po[1],s*po[2]);
            if toe>8 and F[1]<16:F=(F[0],max(F[1],13.5*math.sin(rad(toe))+6*math.cos(rad(toe))),F[2])   # parmak ucunda: bilek, ayak yere batmayacak kadar yüksek
            K,A=ik(H,F,TH,SH,po);AY.append((q,F));on_=po
            fv=(math.cos(rad(toe))*math.cos(rad(tout)),math.sin(rad(-toe)),s*math.cos(rad(toe))*math.sin(rad(tout)))
        J['kn'+q]=K;J['an'+q]=A;sd=nrm(sub(A,K))
        # ayak bileği: ayakla kaval arasındaki açı (90 dik, 20 uzatılmış, 130 iyice çekilmiş) insan sınırında kalır; bilekac verilirse açı doğrudan odur
        ut=nrm(sub(K,H));cf=sub(ut,tuple(x*dot(ut,sd) for x in sd));cf=nrm(cf) if dot(cf,cf)>.03 else nrm(sub(on_,tuple(x*dot(on_,sd) for x in sd)));yn=cross(cf,sd)
        e_=math.degrees(math.atan2(dot(fv,cf),dot(fv,sd)));e_=e_+360 if e_<-105 else e_;ba=pr(s,k.get('bilekac'));e2=ba if ba is not None else min(138,max(12,e_))
        if e2!=e_:yb=dot(fv,yn) if ba is None else 0;c_=math.sqrt(max(0,1-yb*yb));fv=nrm(tuple(c_*(math.cos(rad(e2))*a+math.sin(rad(e2))*b)+yb*c for a,b,c in zip(sd,cf,yn)))
        # açıyla yazılmış bacakta (diz üstü, yüzüstü) ayak yere batmaz: bilek uzanır, ayak sırtı yere yatar
        if leg is not None and 0<=A[1]<17 and K[1]<30 and sd[1]<.5 and ba is None:
            alt=lambda v:A[1]+min(13.5*v[1]-5.6*math.sqrt(max(0,1-v[1]**2)),21*v[1]-2.5*math.sqrt(max(0,1-v[1]**2)))
            if alt(fv)<-.4:
                yb=dot(fv,yn);c_=math.sqrt(max(0,1-yb*yb));f_=lambda e:nrm(tuple(c_*(math.cos(rad(e))*a+math.sin(rad(e))*b)+yb*c for a,b,c in zip(sd,cf,yn)));fv=f_(min(range(8,140,2),key=lambda e:max(0,-.4-alt(f_(e)))*100+abs(e-e2)))
        n=nrm(sub(fv,tuple(x*dot(fv,sd) for x in sd)));J['ca'+q]=add(add(K,sd,13),n,-2.2);J['th'+q]=add(H,sub(K,H),.5)
        dn=nrm(sub(sd,tuple(x*dot(sd,fv) for x in fv)));J['hl'+q]=add(add(A,fv,-3.5),dn,2.8);J['to'+q]=add(add(A,fv,13.5),dn,3.4)
    # ayak hedefe yetişmiyorsa gövde o kadar yaklaşır
    e=max(((math.dist(J['an'+q],F),sub(F,J['an'+q])) for q,F in AY),default=(0,0))
    if .15<e[0]<8 and _n<4:return solve({**k,'hip':add(h,e[1],1.02)},_n+1)
    return J
def tabanalt(J,q):
    """ayak tabanının en alt noktası"""
    v=nrm(sub(J['to'+q],J['hl'+q]));c=6*math.sqrt(max(0,1-v[1]**2));y=J['an'+q][1];return min(y+13.5*v[1]-c,y-3.5*v[1]-c)
class Anim:
    """a, b: anahtar duruşlar (ya da liste). props: her karede eklem sözlüğünden parça üreten işlevler. bag(k,t): ara duruşu son anda düzelten işlev."""
    def __init__(s,keys,props=(),yaw=35,pitch=None,front=(),back=(),n=8,ease=True):
        s.keys=[{a:b for a,b in k.items() if b is not None} for k in(keys if isinstance(keys,list) else [keys])];s.dongu=False;s.sure=0;s.bag=None;s.props=props;s.yaw=yaw;s.pitch=pitch if pitch is not None else 26 if all(55<=abs(k.get('torso') or 0)<=125 for k in s.keys) else 12;s.front=front;s.back=back;s.n=n
        # açıyla yazılmış uzuvları, başka anahtarda hedef noktası varsa noktaya çevir
        for tgt,ang,pole,(a,m,e) in(('hand','arm','elbow',('sh','el','ha')),('foot','leg','knee',('hi','kn','an'))):
            if len(s.keys)>1 and any(tgt in k for k in s.keys) and not all(tgt in k for k in s.keys) and any(ang in k for k in s.keys):
                for i,k in enumerate(s.keys):
                    if tgt in k:continue
                    J=solve(k);k=dict(k);k[tgt]=[J[e+'L'],J[e+'R']];P=[nrm(sub(J[m+q],mid(J[a+q],J[e+q]))) for q in 'LR'];k[pole]=[P[0],(P[1][0],P[1][1],-P[1][2])];k.pop(ang,None);s.keys[i]=k
    def pose(s,t):
        K=s.keys
        if len(K)==1:return dict(K[0])
        x=t*(len(K)-1);i=min(int(x),len(K)-2);a,b=K[i],K[i+1];u=x-i;o={}
        for k in set(a)|set(b):
            va,vb=a.get(k),b.get(k)
            if isinstance(va,list) or isinstance(vb,list):
                va,vb=[0 if v is None and k=='duz' else v for v in(va,vb)]
                es=lambda v:v if isinstance(v,list) else [v,(v[0],v[1],-v[2])] if v and k in('hand','foot') else [v,v]
                o[k]=[lerp(p,q,u) for p,q in zip(es(va),es(vb))]
            elif va is None or vb is None:
                v=va if vb is None else vb;o[k]=v if not isinstance(v,(int,float)) else lerp(va or 0,vb or 0,u)
            else:o[k]=lerp(va,vb,u)
        return o
# ---------- araçlar ----------
def ring(c,r,axis=(0,0,1),n=40):
    a=nrm(axis);u=nrm(cross(a,(0,1,0))) if abs(a[1])<.9 else (1,0,0);v=cross(a,u)
    return [(add(add(c,u,r*math.cos(2*math.pi*i/n)),v,r*math.sin(2*math.pi*i/n)),1.2) for i in range(n)]
def mid(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
def bar(r=15,L=48,ez=0,plate=True,at=None):
    """ez: kıvrımlı bar; 1 alttan, -1 üstten tutuş. Tutulan bölüm başparmak tarafı yüksek duracak şekilde eğimlidir"""
    def f(J,t):
        c=at(J) if at else mid(J['haL'],J['haR']);a=(0,0,1);o=[(-1 if at else 0,[(3,[(add(c,a,-L-8),1.1),(add(c,a,L+8),1.1)])])]
        if ez:
            z=abs(J['haL'][2]-J['haR'][2])/2;d=nrm(sub(J['haL'],J['wrL']));p=nrm((-d[1],d[0],0));Y=[(max(z-11,1.5),0),(z-6,-2.7*ez),(z+6,2.7*ez),(z+11,0),(L+8,0)];g=lambda s,v:add(add(c,a,s*v[0]),p,v[1])
            o=[(0,[(3,[(g(-1,Y[0]),1.1),(g(1,Y[0]),1.1)])]+[(3,[(g(s,u),1.1),(g(s,v),1.1)]) for s in(1,-1) for u,v in zip(Y,Y[1:])])]
        if plate:
            for s in(1,-1):o.append((s*30,[(4,ring(add(c,a,s*L),r)),(3,[(add(c,a,s*L),1.6)])]))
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
        T={'mid':lambda:[mid(J['haL'],J['haR'])],'LR':lambda:[J['haL'],J['haR']],'L':lambda:[J['haL']],'R':lambda:[J['haR']],'anL':lambda:[J['anL']]}[to]();F=frm if isinstance(frm,list) else [frm]*len(T)
        o=[(z,[(3,[(a,.5),(b,.5)])]) for a,b in zip(F,T)]
        if to=='mid' and grip:c=T[0];g=max(grip,abs(J['haL'][2]-J['haR'][2])/2)+5;o.append((6,[(3,[(add(c,(0,0,1),-g),1.3),(add(c,(0,0,1),g),1.3)])]))
        return o
    return f
def box(pts,r=3,fill=4,z=None):
    """sabit parça: noktaların dışbükey zarfı"""
    return lambda J,t:[(z if z is not None else -20,[(fill,[(p if len(p)>2 else (*p,0),r) for p in pts])])]
def bench(x0,x1,y=42,w=13,back=None,z='arka',legs=True):
    """düz sehpa; back=(uzunluk, açı) sırtlık, x0 ucunda"""
    def f(J,t):
        o=[]
        if legs:
            for x in(x0+8,x1-8):o.append((z,[(3,[((x,y-3,0),1.6),((x,2,0),1.6)]),(3,[((x,1.5,-12),1.6),((x,1.5,12),1.6)])]))
        o.append((z,[(4,[((x,y,s*w),2.8) for x in(x0,x1) for s in(1,-1)])]))
        if back:
            L,a=back;e=(x0-L*math.cos(rad(a)),y+L*math.sin(rad(a)));o.append((z,[(4,[((*p,s*w),2.8) for p in((x0,y+1),e) for s in(1,-1)])]))
        return o
    return f
def floor(x0=-45,x1=45,w=32):return lambda J,t:[(-2000,[(5,[((x,0,z),2) for x in(x0,x1) for z in(-w,w)])])]
