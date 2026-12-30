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
def mid(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
def lerp(a,b,t):
    if a is None or b is None:return a if b is None else b
    if isinstance(a,(tuple,list)):return tuple(lerp(x,y,t) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return a+(b-a)*t
    return a
def egri(a,b,p,n,u):
    """a ile b arası, komşu anahtarlar p ve n'ye göre yumuşak geçer: anahtarda hız birden değişmez, değer iki anahtarın dışına taşmaz"""
    if isinstance(a,(tuple,list)) and isinstance(b,(tuple,list)):
        g=lambda v,i:v[i] if isinstance(v,(tuple,list)) and len(v)==len(a) else None
        return tuple(egri(x,y,g(p,i),g(n,i),u) for i,(x,y) in enumerate(zip(a,b)))
    if not(isinstance(a,(int,float)) and isinstance(b,(int,float))):return lerp(a,b,u)
    f=b-a;h=lambda e:f if not isinstance(e,(int,float)) else 0 if e*f<=0 else 2*e*f/(e+f)
    k=h(a-p if isinstance(p,(int,float)) else None);m=h(n-b if isinstance(n,(int,float)) else None);return a+u*k+u*u*(3*f-2*k-m)+u*u*u*(k+m-2*f)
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
DIZY=5.5   # yere çökmüş dizin eklem yüksekliği
DIRSEK=math.cos(math.radians(28))   # dirsek en çok 152 derece bükülür
BILEK=126   # parmak ucunda dururken ayakla kaval arasındaki açı bunu aşacaksa topuk kalkar
TABAN=((-6,-5.3),(-3,-5.9),(9,-6),(14,-5.9),(16.5,-5.2),(16,-4.5),(12,-2.9),(6,.4),(3,1.6))   # ayağın yandan görünüşü: bilekten öne ve yukarı uzaklık
def ayakalt(A,v,n):
    """ayağın en alt noktası: v parmak yönü, n ayak sırtının yönü"""
    return min(A[1]+a*v[1]+b*n[1] for a,b in TABAN)
def solve(k,_n=0):
    """k: hip, torso, curl, lean, twist, head | arm=(ua,uo,fa,fo) ya da hand=(x,y,z)+elbow | leg=(ta,to,sa,so) ya da foot=(x,y,z)+knee | toe"""
    J={};AY=[];DZ=[];h=k.get('hip',(0,89));h=(h[0],h[1],h[2] if len(h)>2 else 0);J['pel']=h
    def up(t,l):t,l=rad(t),rad(l);return(math.sin(t)*math.cos(l),math.cos(t)*math.cos(l),math.sin(l))
    t=k.get('torso',0);l=k.get('lean',0);c=k.get('curl',0);u1=up(t,k.get('lean0',l*.4));u2=up(t+c,l)
    J['wai']=add(h,u1,SP*.42);ch=add(J['wai'],u2,SP*.58)
    f=(math.cos(rad(t+c)),-math.sin(rad(t+c)),0);ax=nrm(cross(f,u2));w=rad(k.get('twist',0));ax=nrm(add(tuple(x*math.cos(w) for x in ax),f,math.sin(w)))
    if ax[2]<0 and abs(ax[2])>.3:ax=tuple(-x for x in ax)
    hax=k.get('hipaxis',(0,0,1));hax=nrm(hax)
    sh=k.get('shrug',0);hd=up(t+c+k.get('head',0),l+k.get('headlean',0));J['nek']=add(ch,u2,3);J['ne2']=add(J['nek'],hd,4);J['he1']=add(J['nek'],hd,11);J['he2']=add(J['nek'],hd,16)
    hf=(math.cos(rad(t+c+k.get('head',0))),-math.sin(rad(t+c+k.get('head',0))),0);bd=rad(k.get('basdon',0));hf=(hf[0]*math.cos(bd),hf[1]*math.cos(bd),-math.sin(bd));J['he1']=add(J['he1'],hf,2);J['nos']=add(add(J['he1'],hf,8.5),hd,2.5)
    for s,q in((1,'L'),(-1,'R')):
        S=add(add(ch,ax,s*SHW),u2,sh-2);J['sh'+q]=S
        J['tw'+q]=add(add(J['wai'],ax,s*7),u1,2);J['hb'+q]=add(h,hax,s*7)
        hand=pr(s,k.get('hand'));arm=pr(s,k.get('arm'))
        if hand is not None:
            T=(hand[0],hand[1],s*hand[2] if not isinstance(k.get('hand'),list) else hand[2]);po=pr(s,k.get('elbow',(-.3,-1,.5)));po=(po[0],po[1],s*po[2]);dz=pr(s,k.get('duz',0)) or 0
            T=add(T,k.get('avuc',(-2,-1.7,0)),dz);l2=FA+HD*(1-dz);e=math.dist(S,T)-UA-l2+.1;y=math.sqrt(UA*UA+l2*l2-2*UA*l2*DIRSEK)
            if e+UA+l2-.1<y:T=add(S,nrm(sub(T,S)),y)   # dirsek etin izin verdiğinden çok kapanmaz
            if e>0:S=add(S,nrm(sub(T,S)),min(e,3.5));J['sh'+q]=S   # kürek kemiği hedefe doğru kayar
            E,W=ik(S,T,UA,l2,po)
        else:
            a=arm or (0,6,8,2);E=add(S,D(a[0],a[1],s),UA);W=add(E,D(a[2],a[3],s),FA+HD)
        d=nrm(sub(W,E));J['el'+q]=E;wr=add(W,d,-HD*(1-(dz if hand is not None else 0)));J['wr'+q]=wr;b=rad(pr(s,k.get('wrist',0)));d=(d[0]*math.cos(b)-d[1]*math.sin(b),d[0]*math.sin(b)+d[1]*math.cos(b),d[2])
        if hand is not None and dz:py=pr(s,k.get('parmak',(1,0,.12)));d=nrm(lerp(d,nrm((py[0],py[1],s*py[2])),dz))
        J['ha'+q]=add(wr,d,HD)
        H=add(h,hax,s*HPW);J['hi'+q]=H;leg=pr(s,k.get('leg'));toe=pr(s,k.get('toe',0));tout=pr(s,k.get('tout',8))
        if leg is not None:
            K=add(H,D(leg[0],leg[1],s),TH);kd=D(leg[2],leg[3],s)
            if abs(leg[2]+90)<3.6 and -79<leg[0]<110 and -1<K[1]<11.5:DZ.append(K[1]);kd=nrm((kd[0],-.036,kd[2]))   # yere diz çökmüş: kaval boylu boyunca yerde
            A=add(K,kd,SH);fd=leg[2]+90 if len(leg)<5 else leg[4]
            fv=D(fd,0,s);on_=D(leg[0]+90,0,s)
        else:
            F=pr(s,k.get('foot',(0,AN,11)));F=(F[0],F[1],s*F[2] if not isinstance(k.get('foot'),list) else F[2]);po=pr(s,k.get('knee',(1,0,.2)));po=(po[0],po[1],s*po[2]);
            if toe>8 and F[1]<16:F=(F[0],max(F[1],13.5*math.sin(rad(toe))+6*math.cos(rad(toe))),F[2])   # parmak ucunda: bilek, ayak yere batmayacak kadar yüksek
            K,A=ik(H,F,TH,SH,po)
            for _ in range(8 if 8<toe<86 else 0):
                e=math.degrees(math.acos(max(-1,min(1,dot(nrm(sub(A,K)),(math.cos(rad(toe))*math.cos(rad(tout)),math.sin(rad(-toe)),s*math.cos(rad(toe))*math.sin(rad(tout))))))))-BILEK
                if e<.3:break
                y=min(86,toe+e);w=lambda a:(13.5*math.cos(rad(a))+6*math.sin(rad(a)),13.5*math.sin(rad(a))+6*math.cos(rad(a)));(x0,y0),(x1,y1)=w(toe),w(y);F=(F[0]+(x0-x1)*math.cos(rad(tout)),F[1]+y1-y0,F[2]+(x0-x1)*s*math.sin(rad(tout)));toe=y;K,A=ik(H,F,TH,SH,po)   # parmak kökü yerinde kalır
            AY.append((q,F));on_=po
            fv=(math.cos(rad(toe))*math.cos(rad(tout)),math.sin(rad(-toe)),s*math.cos(rad(toe))*math.sin(rad(tout)))
        J['kn'+q]=K;J['an'+q]=A;sd=nrm(sub(A,K))
        # ayak bileği: ayakla kaval arasındaki açı (90 dik, 20 uzatılmış, 130 iyice çekilmiş) insan sınırında kalır; bilekac verilirse açı doğrudan odur
        ut=nrm(sub(K,H));cf=sub(ut,tuple(x*dot(ut,sd) for x in sd));cf=nrm(cf) if dot(cf,cf)>.03 else nrm(sub(on_,tuple(x*dot(on_,sd) for x in sd)));yn=cross(cf,sd)
        e_=math.degrees(math.atan2(dot(fv,cf),dot(fv,sd)));e_=e_+360 if e_<-105 else e_;ba=pr(s,k.get('bilekac'));e2=ba if ba is not None else min(138,max(24,e_))
        if e2!=e_:yb=dot(fv,yn) if ba is None else 0;c_=math.sqrt(max(0,1-yb*yb));fv=nrm(tuple(c_*(math.cos(rad(e2))*a+math.sin(rad(e2))*b)+yb*c for a,b,c in zip(sd,cf,yn)))
        # açıyla yazılmış bacakta (diz üstü, yüzüstü) ayak yere batmaz; kaval yerde yatıyorsa bilek uzanır, ayak sırtı yere değer
        if leg is not None and 0<=A[1]<17 and K[1]<30 and sd[1]<.5 and ba is None:
            yb=dot(fv,yn);c_=math.sqrt(max(0,1-yb*yb));f_=lambda e:nrm(tuple(c_*(math.cos(rad(e))*a+math.sin(rad(e))*b)+yb*c for a,b,c in zip(sd,cf,yn)))
            alt=lambda e:ayakalt(A,f_(e),nrm(tuple(math.cos(rad(e))*b-math.sin(rad(e))*a for a,b in zip(sd,cf))))
            yat=max(0,min(1,(9-A[1])/3.5)) if abs(sd[1])<.16 and cf[1]<-.5 else 0
            if yat:e2+=(min(range(24,100,2),key=lambda e:abs(alt(e)))-e2)*yat;fv=f_(e2)
            if alt(e2)<-.4:fv=f_(min(range(8,140,2),key=lambda e:max(0,-.4-alt(e))*100+abs(e-e2)))
        n=nrm(sub(fv,tuple(x*dot(fv,sd) for x in sd)));J['ca'+q]=add(add(K,sd,13),n,-2.2);J['th'+q]=add(H,sub(K,H),.5)
        dn=nrm(sub(sd,tuple(x*dot(sd,fv) for x in fv)));J['hl'+q]=add(add(A,fv,-3.5),dn,2.8);J['to'+q]=add(add(A,fv,13.5),dn,3.4)
    # ayak hedefe yetişmiyorsa gövde o kadar yaklaşır
    if DZ and abs(dy:=DIZY-min(DZ))>.05 and _n<4:return solve({**k,'hip':(h[0],h[1]+dy,h[2])},_n+1)   # diz kapağı yere değer
    e=max(((math.dist(J['an'+q],F),sub(F,J['an'+q])) for q,F in AY),default=(0,0))
    if .15<e[0]<8 and _n<4:return solve({**k,'hip':add(h,e[1],1.02)},_n+1)
    return J
def tabanalt(J,q):
    """ayağın en alt noktası (eklemlerden)"""
    v=nrm(sub(J['to'+q],J['hl'+q]));sd=nrm(sub(J['an'+q],J['kn'+q]));c=dot(v,sd);cf=nrm(sub(v,tuple(x*c for x in sd)));z=math.sqrt(max(0,1-c*c));return ayakalt(J['an'+q],v,tuple(c*a-z*b for a,b in zip(cf,sd)))
def ayakyonu(J,q):
    """çözülmüş ayağın yönü -> toe, tout"""
    v=nrm(sub(J['to'+q],J['hl'+q]));s=1 if q=='L' else -1;a=math.degrees(math.asin(max(-1,min(1,-v[1]))));g=1 if v[0]>=0 else -1;t=a if g>0 else (180-a if a>0 else -180-a);return t,math.degrees(math.atan2(s*g*v[2],abs(v[0]))) if math.hypot(v[0],v[2])>.05 else 8
class Anim:
    """a, b: anahtar duruşlar (ya da liste). props: her karede eklem sözlüğünden parça üreten işlevler. bag(k,t): ara duruşu son anda düzelten işlev."""
    def __init__(s,keys,props=(),yaw=35,pitch=None,front=(),back=(),n=8,ease=True):
        s.keys=[{a:(*b,0) if a=='hip' and len(b)==2 else b for a,b in k.items() if b is not None} for k in(keys if isinstance(keys,list) else [keys])];s.dongu=False;s.sure=0;s.bag=None;s.props=props;s.yaw=yaw;s.pitch=pitch if pitch is not None else 26 if all(55<=abs(k.get('torso') or 0)<=125 for k in s.keys) else 12;s.front=front;s.back=back;s.n=n
        # açıyla yazılmış uzuvları, başka anahtarda hedef noktası varsa noktaya çevir
        for tgt,ang,pole,(a,m,e) in(('hand','arm','elbow',('sh','el','ha')),('foot','leg','knee',('hi','kn','an'))):
            if len(s.keys)>1 and any(tgt in k for k in s.keys) and not all(tgt in k for k in s.keys) and any(ang in k for k in s.keys):
                for i,k in enumerate(s.keys):
                    if tgt in k:continue
                    J=solve(k);k=dict(k);k[tgt]=[J[e+'L'],J[e+'R']];P=[nrm(sub(J[m+q],mid(J[a+q],J[e+q]))) for q in 'LR'];k[pole]=[P[0],(P[1][0],P[1][1],-P[1][2])];k.pop(ang,None)
                    if tgt=='foot' and 'toe' not in k:Y=[ayakyonu(J,q) for q in 'LR'];k['toe'],k['tout']=[y[0] for y in Y],[y[1] for y in Y]   # ayağın yönü de taşınır
                    s.keys[i]=k
    def pose(s,t):
        K=s.keys
        if len(K)==1:return dict(K[0])
        x=t*(len(K)-1);i=min(int(x),len(K)-2);a,b=K[i],K[i+1];u=x-i;o={};P=K[i-1] if i else K[-2] if s.dongu else {};N=K[i+2] if i+2<len(K) else K[1] if s.dongu else {}
        for k in set(a)|set(b):
            va,vb=a.get(k),b.get(k)
            if isinstance(va,list) or isinstance(vb,list):
                va,vb=[0 if v is None and k=='duz' else v for v in(va,vb)]
                es=lambda v:v if isinstance(v,list) else [v,(v[0],v[1],-v[2])] if v and k in('hand','foot') else [v,v]
                p_,n_=[es(v) if v is not None else [None]*2 for v in(P.get(k),N.get(k))];o[k]=[egri(x_,y_,p_[j],n_[j],u) for j,(x_,y_) in enumerate(zip(es(va),es(vb)))]
            elif va is None or vb is None:
                v=va if vb is None else vb;o[k]=v if not isinstance(v,(int,float)) else lerp(va or 0,vb or 0,u)
            else:o[k]=egri(va,vb,P.get(k),N.get(k),u)
        return o
