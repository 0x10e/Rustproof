"""Hareketin (library/anims.py) her karesi için 27 kemiğin dönüşünü ve ekipman parçalarını üretir."""
import math
import numpy as np
import govde as G
from govde import KEM,KI,birim,cevir,don
import body as B
V=lambda p:np.array([p[2],p[1],p[0]],float)
def dik(v,u):return v-u*(v@u)
def F(y,z):
    """y kesin, z yaklaşık -> sütunları x,y,z olan dönüş"""
    y=birim(y);z=birim(dik(z,y));return np.stack([np.cross(y,z),y,z],1)
def yum(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def orta(A,B_,t):
    """iki dönüş arası"""
    R=A.T@B_;c=np.clip((np.trace(R)-1)/2,-1,1);an=math.acos(c)
    if an<1e-6:return A
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);
    if np.linalg.norm(v)<1e-6:return A
    return A@don(v,an*t)
def quat(R):
    t=np.trace(R)
    if t>0:s=math.sqrt(t+1)*2;q=[s/4,(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s]
    else:
        i=int(np.argmax(np.diag(R)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k]))*2;q=[0]*4;q[0]=(R[k,j]-R[j,k])/s;q[i+1]=s/4;q[j+1]=(R[j,i]+R[i,j])/s;q[k+1]=(R[k,i]+R[i,k])/s
    return birim(np.array(q))
def tasi(C,D,d0):
    """C[i]: aday yön, D[i]: güven, d0(i): hiç güvenilir kare yoksa varsayılan. eksenler U ile birlikte taşınır"""
    def f(U):
        n=len(U);m=max(D);o=[None]*n
        if m<.35:i0=int(np.argmin([d0(i)[1] for i in range(n)]));o[i0]=d0(i0)[0];kes=[i0]
        else:
            kes=[i for i in range(n) if D[i]>.999] or [int(np.argmax(D))]
            for i in kes:o[i]=C[i]
        ks=set(kes);ara={}
        for i in sorted(set(range(n))-ks,key=lambda i:min(abs(i-k) for k in ks)):
            y=[]
            for k in(max((k for k in ks if k<i),default=None),min((k for k in ks if k>i),default=None)):   # iki yandaki güvenilir kareden taşınır
                if k is None:continue
                v=o[k];st=1 if i>k else -1
                for j in range(k,i,st):v=cevir(U[j],U[j+st])@v
                y.append((abs(i-k),birim(dik(v,U[i])),k))
            v=y[0][1]
            if len(y)>1:w=y[1][1];b=ara.setdefault((y[0][2],y[1][2]),math.atan2(np.cross(v,w)@U[i],v@w));v=don(U[i],b*y[0][0]/(y[0][0]+y[1][0]))@v   # arada pürüzsüz geçiş
            if D[i]>0 and m>=.35:v=birim(D[i]*C[i]+(1-D[i])*birim(dik(v,U[i])))
            o[i]=birim(dik(v,U[i]))
        return o
    return f
class Iskelet:
    def __init__(s,m):
        s.m=m;J=s.J=m['J'];s.R={}
        for q in 'LR':
            u=birim(J['el'+q]-J['sh'+q]);f=birim(J['wr'+q]-J['el'+q]);c=birim(dik(f,u));h=np.cross(u,c);s.R['ua'+q]=F(u,c);s.R['fa'+q]=F(f,np.cross(h,f));s.R['el'+q]=np.stack([J['ey'+q],J['en'+q],J['er'+q]],1)
            u=birim(J['kn'+q]-J['hi'+q]);v=birim(J['an'+q]-J['kn'+q]);z=np.array([0,0,1.]);h=np.cross(u,birim(dik(z,u)));s.R['th'+q]=F(u,z);s.R['sh'+q]=F(v,np.cross(h,v));fv=J['fv'+q];s.R['ft'+q]=F(np.array([0,1,0.]),fv)
            # avuç içinde barın geçtiği yer
            s.R['gc'+q]=J['wr'+q]+J['ey'+q]*8.4+J['en'+q]*2.6
def kareler(a):
    return [a.pose(i/a.n) if not a.bag else a.bag(a.pose(i/a.n),i/a.n) for i in range(a.n+1)]
def ritim(a,JJ):
    """Kol kalktıkça kürek kemiği de döner: omuz eklemi yükselir ve boyna yaklaşır (kol tepede 5 cm). Yükü elinde taşıyan kol bütünüyle birlikte kayar;
    el sabit bir şeyi tutuyorsa (barfiks barı) el yerinde kalır, asılı beden omuzdan aşağı iner. -> yeni eklemler"""
    n=len(JJ);D={};top=0
    for q in 'LR':
        s=1 if q=='L' else -1;D[q]=[]
        for J in JJ:
            j=lambda k:V(J[k]);u=birim(j('nek')-j('wai'));c=(j('shL')+j('shR'))/2-j('nek');k=float(yum(38,172,math.degrees(math.acos(np.clip(-(birim(j('el'+q)-j('sh'+q))@u),-1,1)))));var=5+(j('sh'+q)-j('nek'))@u   # var: harekette zaten yazılmış silkme
            D[q].append((u*max(0,min(5.2*k,7.5-max(var,0)))-birim(dik(j('sh'+q)-j('nek'),u))*2.2*k));top=max(top,k)
    if top<.04:return JJ
    P=parcalar(a,JJ);G_=[]
    for d in(0,5):   # el oynayınca yerinde kalan parça sabittir
        J2=[{k:(v[0],v[1]+d,v[2]+d) if k[:2] in('ha','wr') else v for k,v in J.items()} for J in JJ];G_.append(parcalar(a,J2))
    def sabit(i,q):
        A=V(JJ[i]['ha'+q])
        for x,pc in enumerate(P[i]):
            for y,(f,c) in enumerate(pc):
                if f==5 or c[0][1]<.75:
                    if f!=5:continue
                C=np.array([V(p) for p,_ in c])
                if x>=len(G_[1][i]) or y>=len(G_[1][i][x]) or np.abs(np.array([p for p,_ in G_[0][i][x][y][1]])-np.array([p for p,_ in G_[1][i][x][y][1]])).max()>.5:continue
                if f==5:
                    if A[1]<9:return True
                elif len(C)<=2 and yakin(A,C[0],C[-1])<c[0][1]+4 or len(C)>2 and (A>C.min(0)-c[0][1]-5).all() and (A<C.max(0)+c[0][1]+5).all():return True
        return False
    KK=kareler(a);O=[dict(J) for J in JJ];g=lambda v:(float(v[2]),float(v[1]),float(v[0]));KOL=('sh','el','wr','ha')
    sb={q:getattr(a,'sabitel',False) or np.mean([sabit(i,q) for i in range(0,n,max(1,n//6))])>.5 for q in 'LR'}
    for i,J in enumerate(JJ):
        yerde=min(J['toL'][1],J['toR'][1],J['knL'][1]-3,J['knR'][1]-3,J['pel'][1]-8)<9 or KK[i].get('foot') is not None
        kay=np.zeros(3)
        if (sb['L'] or sb['R']) and not yerde:
            u=birim(V(J['nek'])-V(J['wai']));m=[(D[q][i]@u) for q in 'LR' if sb[q]];kay=-u*np.mean(m)
            for k in J:
                if k[:2] not in('el','wr','ha'):O[i][k]=g(V(J[k])+kay)
        for q in 'LR':
            d=D[q][i]
            if not sb[q]:
                for k in KOL:O[i][k+q]=g(V(J[k+q])+d+kay)
                continue
            S=V(J['sh'+q]);E=V(J['el'+q]);W=V(J['wr'+q]);l1,l2=np.linalg.norm(E-S),np.linalg.norm(W-E);S2=S+kay+(d if kay.any() else d*.45);x=W-S2;L=np.linalg.norm(x);x/=L;x0=birim(W-S);p=dik(E-S,x0)
            if L>l1+l2-.02:S2=W-x*(l1+l2-.02);L=l1+l2-.02
            c=(l1*l1+L*L-l2*l2)/(2*l1*L);p=dik(p if np.linalg.norm(p)>.8 else np.array([.4*(1 if q=='L' else -1),-.3,.2]),x);O[i]['sh'+q]=g(S2);O[i]['el'+q]=g(S2+x*l1*c+birim(p)*l1*math.sqrt(max(0,1-c*c)))
    return O
def yakin(p,a,b):
    d=b-a;L=d@d;t=np.clip((p-a)@d/L,0,1) if L>1e-9 else 0;return np.linalg.norm(p-a-d*t)
def parcalar(a,JJ):return [[pc for pf in a.props for _,pc in pf(J,i/a.n)] for i,J in enumerate(JJ)]
def yumusat(v,dongu,g=1.2):
    """kareler boyunca süzgeç; döngüde baş ve son birleşir"""
    n=len(v)
    if n<3:return v
    w=np.exp(-.5*(np.arange(-3,4)/g)**2);w/=w.sum();ix=np.arange(n)[:,None]+np.arange(-3,4);ix=ix%(n-1) if dongu else np.clip(ix,0,n-1);return (v[ix]*w.reshape((1,7)+(1,)*(v.ndim-1))).sum(1)
def ayna(J,K=('sh','el','wr','ha','hi','kn','an','to')):return max(math.dist(J[k+'L'],(*J[k+'R'][:2],-J[k+'R'][2])) for k in K)
def noktalar(c):
    """parçanın yoklanacak noktaları ve yarıçapları"""
    C=np.array([V(p) for p,_ in c]);r=np.array([x for _,x in c],float);n=len(C)
    if n==1:return C,r
    if n==2:u=np.linspace(0,1,max(2,int(np.linalg.norm(C[1]-C[0])/2.5)+1));return C[0]+(C[1]-C[0])*u[:,None],r[0]+(r[1]-r[0])*u
    if n<20:m=C.mean(0);return np.concatenate([C,m+(C-m)*.5]),np.r_[r,r]
    h=n//2;H=[C] if np.linalg.svd(C-C.mean(0),compute_uv=False)[2]<.05 else [C[:h],C[h:]];o=[x.mean(0)+(x[j::2]-x.mean(0))*k for x in H for k,j in((1,0),(1,1),(.55,0))]
    if len(H)>1:o.append((H[0]+H[1])/2)
    o=np.concatenate(o);return o,np.full(len(o),r[0])
def ayir(isk,a,JJ,Q):
    """Kolu ve elde taşınan yükü bedenden ve yerden dışarı iter: dirsek omuz-bilek çizgisi çevresinde döner; bir şey tutmayan ve yere basmayan el derinin üstüne çıkar;
    elle birlikte giden yük (dambıl, bar, kettlebell) bedene giriyorsa onu tutan el ya da eller kayar. Bakışımlı duruş bakışımlı kalır.
    Yüzey, derinin seyreltilmiş halidir. -> değişen eklemler ya da None"""
    n=len(JJ);KK=kareler(a);m=isk.m;W=m['W'];kol=W[:,[KI[k+q] for q in 'LR' for k in('ua1','ua2','fa1','fa2','el')]].sum(1);se=np.where(kol<.02)[0][::3];W=W[se];P0=m['P'][se];N0=m['N'][se]
    PP=parcalar(a,JJ);zem=any(f==5 for pc in PP[0] for f,_ in pc);Y=[];bak=max(ayna(J) for J in JJ)<.3
    from scipy.spatial import cKDTree
    for f in Q:
        R=np.array([x for x,_ in f]);t=np.array([x for _,x in f]);X=np.einsum('vk,kij,vj->vi',W,R,P0,optimize=True)+W@t;Nn=np.einsum('vk,kij,vj->vi',W,R,N0,optimize=True);Y.append((cKDTree(X),X,Nn/(np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9)))
    def gir(i,p,r):
        """p noktalarının (r yarıçaplı) yüzeye girme miktarı ve dışarı yönü"""
        tr,X,Nn=Y[i];d,j=tr.query(p,k=5);sd=np.median(((p[:,None]-X[j])*Nn[j]).sum(2),1);nn=Nn[j].mean(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;v=np.where((d[:,0]<13)&(sd<r),r-sd,0)
        return v,nn
    # parçaların hangi elle ne kadar gittiği (kare, parça, yüz): 1 elle birlikte, .5 iki elin ortasında, 0 yerinde
    ANA=[[(x,y) for x,pc in enumerate(P) for y,(f,c) in enumerate(pc) if f!=5] for P in PP];ot=np.array([3.,2.,0.]);G_={}
    for q in 'LR':
        P2=parcalar(a,[{k:tuple(np.array(v)+ot) if k in('ha'+q,'wr'+q) else v for k,v in J.items()} for J in JJ]);G_[q]=[{k:(np.mean([p for p,_ in P2[i][k[0]][k[1]][1]],0)-np.mean([p for p,_ in PP[i][k[0]][k[1]][1]],0))@ot/13. if k[0]<len(P2[i]) and k[1]<len(P2[i][k[0]]) else 0. for k in ANA[i]} for i in range(n)]
    # yerinden oynamayan parçalar (sehpa, direk): el gezerken yanından geçse de tutulmuş sayılmaz
    orta_=[{k:np.mean([p for p,_ in PP[i][k[0]][k[1]][1]],0) for k in ANA[i]} for i in range(n)];sabit={k for k,v in orta_[0].items() if all(k in o and np.abs(o[k]-v).max()<.5 for o in orta_)}
    ray=any(getattr(p,'ray',False) for p in a.props) or getattr(a,'sabitel',False)
    yuk=[{k:tuple(G_[q][i][k]>.2 for q in 'LR') for k in ANA[i] if G_['L'][i][k]+G_['R'][i][k]>.8} for i in range(n)]
    degis=False;K={}
    for q in 'LR':
        g=lambda k:np.array([V(J[k+q]) for J in JJ]);s=1 if q=='L' else -1;o=K[q]=dict(s=s,S=g('sh'),E=g('el'),W=g('wr'),A=g('ha'),duz=np.array([float(B.pr(s,k.get('duz',0)) or 0) for k in KK]));A=o['A']
        gezer=np.ptp(A,axis=0).max()>12
        def tutar(i):
            """eldeki parçalar"""
            y=[]
            for x,pc in enumerate(PP[i]):
                for z,(f,c) in enumerate(pc):
                    if f==5 or gezer and (x,z) in sabit:continue
                    C=np.array([V(p) for p,_ in c]);r=max(x for _,x in c)
                    if len(C)<=2 and yakin(A[i],C[0],C[-1])<r+3.5 or len(C)>2 and (np.linalg.norm(C-A[i],axis=1).min()<r+6 or np.linalg.norm(C.mean(0)-A[i])<6+(b if (b:=np.linalg.norm(C-C.mean(0),axis=1).min())<26 else -6)):y.append((x,z))
            return y
        T=[tutar(i) for i in range(n)];o['bagli']=np.mean([bool(t) for t in T])>.4 or getattr(a,'sabitel',False);o['yerde']=(o['duz']>.5)&(A[:,1]<9)
        o['serbest']=not ray and (not o['bagli'] or np.mean([all(k in yuk[i] or PP[i][k[0]][k[1]][0]==3 and max(r for _,r in PP[i][k[0]][k[1]][1])<=.75 for k in T[i]) for i in range(n)])>.9)
        o['l1'],o['l2']=np.linalg.norm(o['E']-o['S'],axis=1),np.linalg.norm(o['W']-o['E'],axis=1);o['fi']=np.zeros(n);o['dd']=np.zeros((n,3))
    # iki elin birlikte tuttuğu yükte eller aynı kadar kayar
    ortak=all(o['bagli'] for o in K.values()) and np.mean([any(all(v) for v in y.values()) for y in yuk])>.4
    u1=np.linspace(.5,1,4);u2=np.linspace(.12,1,6);geri=lambda v:(float(v[2]),float(v[1]),float(v[0]))
    def kur(o,i):
        """kaydırma ve dönüş uygulanmış dirsek, bilek"""
        S,E,W_,dd,fi,l1,l2=o['S'],o['E'],o['W'],o['dd'],o['fi'],o['l1'],o['l2'];w=W_[i]+dd[i];d=w-S[i];L=np.linalg.norm(d);x=d/L;M_=l1[i]+l2[i]-.05
        if L>M_:w=S[i]+x*M_;L=M_
        c=(l1[i]**2+L*L-l2[i]**2)/(2*l1[i]*L);p=dik(E[i]-S[i],x)
        if np.linalg.norm(p)<.6:
            if abs(fi[i])<1e-3 and not dd[i].any():return E[i],W_[i],x,None
            p=dik(np.array([.4*o['s'],-.5,-1.]),x)
        p=don(x,fi[i])@birim(p);return S[i]+x*l1[i]*c+p*l1[i]*math.sqrt(max(0,1-c*c)),w,x,p
    def yeni(kare=None):
        o_=[dict(J) for J in JJ]
        for q,o in K.items():
            for i in range(n) if kare is None else kare:e,w,_,_=kur(o,i);o_[i]['el'+q]=geri(e);o_[i]['wr'+q]=geri(w);o_[i]['ha'+q]=geri(w+(o['A'][i]-o['W'][i]))
        return o_
    TS=np.array([-1.,1,1]);yakl=lambda v:np.where(np.abs(yumusat(v,a.dongu))>np.abs(v)*.8,yumusat(v,a.dongu),v*.8)
    def yaklv(v):s=yumusat(v,a.dongu);return np.where(np.linalg.norm(s,axis=1)[:,None]>np.linalg.norm(v,axis=1)[:,None]*.8,s,v*.8)
    def esle(d,ters):
        """bakışımlı harekette iki yanın itmesi eşitlenir: büyük olan geçerli"""
        l,r=d['L'],d['R']*ters;k=np.abs(l).reshape(n,-1).sum(1)>=np.abs(r).reshape(n,-1).sum(1);v=np.where(k.reshape((n,)+(1,)*(l.ndim-1)),l,r);return {'L':v,'R':v*ters}
    kir=np.ones(n,bool);yukvar=any(o['serbest'] and o['bagli'] for o in K.values())
    for tur in range(14):
        say=0;dfi={q:np.zeros(n) for q in 'LR'};d2={q:np.zeros((n,3)) for q in 'LR'};ks=np.where(kir)[0];kir[:]=False   # yalnızca yeri değişen ya da daha temizlenmemiş kareler yoklanır
        J3=yeni(ks) if yukvar else None
        for i in ks:
            iz=[];p_=[];r_=[];n_=0
            for q,o in K.items():
                S,A,W_,duz,bagli=o['S'],o['A'],o['W'],o['duz'],o['bagli'];e,w,x,p=kur(o,i);h=birim(A[i]-W_[i]);elr=[2.4,2.2,1.6] if duz[i]>.3 else [2.8,3.2,2.4]
                p_.append(np.concatenate([S[i]+(e-S[i])*u1[:,None],e+(w-e)*u2[:,None],w+h*np.array([4,8,13 if duz[i]>.3 or not bagli else 9])[:,None]]));r_.append(np.array([4.3,4.2,4.1,4.]+[4.1,3.9,3.6,3.2,2.9,2.7]+elr)-np.array([1.6]*4+[1.]*6+[.4]*3));iz.append((q,e,x,p))
            pay=[]
            if yukvar:
                P3=[pc for pf in a.props for _,pc in pf(J3[i],i/a.n)]
                for (x,y),el in yuk[i].items():
                    if x>=len(P3) or y>=len(P3[x]):continue
                    k=[q for q,z in zip('LR',el) if z and K[q]['serbest'] and K[q]['bagli'] and not K[q]['yerde'][i]]
                    if not k:continue
                    p,r=noktalar(P3[x][y][1]);pay.append((k,len(p)));p_.append(p);r_.append(r-.35)
            v_,nn_=gir(i,np.concatenate(p_),np.concatenate(r_));v0,nn0=v_[:26],nn_[:26]
            if zem:z=np.maximum(0,np.concatenate(r_[:2])-np.concatenate(p_[:2])[:,1]);b=z>v0;v0=np.where(b,z,v0);nn0[b]=[0,1,0]
            for no,(q,e,x,p) in enumerate(iz):
                o=K[q];v,nn=v0[no*13:no*13+13],nn0[no*13:no*13+13]
                if v.max()<.25:continue
                say+=1;kir[i]=True
                if p is not None and np.linalg.norm(e-o['S'][i]-x*((e-o['S'][i])@x))>2.5:   # dirsek dönüşü
                    ag=np.r_[u1,1-u2*.8];k=np.argmax(v[:10]*ag);tg=np.cross(x,p);y=np.linalg.norm(e-o['S'][i]-x*((e-o['S'][i])@x));z=nn[k]@tg
                    if abs(z)<.2 and nn[k]@p<-.3:z=.5*(1 if tg@[o['s'],0,0]>0 else -1)
                    dfi[q][i]=np.clip(v[k]*ag[k]*z/y,-.22,.22)
                if o['serbest'] and not o['yerde'][i] and not(o['bagli'] and ortak):
                    k=4+np.argmax(v[4:]*np.r_[u2,1,1,1]);y=1. if k>9 else u2[k-4];d2[q][i]=nn[k]*min(v[k]*y,2.5)
            b0=26
            for k,m_ in pay:
                v,nn=v_[b0:b0+m_],nn_[b0:b0+m_];b0+=m_
                if v.max()<.25:continue
                say+=1;kir[i]=True;yn=(nn*v[:,None]).sum(0);yn=birim(yn) if np.linalg.norm(yn)>.35*v.sum() else nn[np.argmax(v)];b=yn*min(v.max(),2.5)
                for q in k:
                    if np.linalg.norm(b)>np.linalg.norm(d2[q][i]):d2[q][i]=b
        if not say:break
        degis=True
        if bak:dfi=esle(dfi,-1);d2=esle(d2,TS)
        if ortak:c=d2['L']+d2['R'];l,r=(np.linalg.norm(d2[q],axis=1) for q in 'LR');c*=(np.maximum(l,r)/(np.linalg.norm(c,axis=1)+1e-9)*(np.linalg.norm(c,axis=1)>.2))[:,None];d2={'L':c,'R':c}
        for q,o in K.items():
            f0,g0=o['fi'],o['dd'];o['fi']=np.clip(o['fi']+yakl(dfi[q]),-1.3,1.3);dd=o['dd']+yaklv(d2[q]);b=np.linalg.norm(dd,axis=1)[:,None];o['dd']=dd*np.minimum(1,14/(b+1e-9));kir|=(np.abs(o['fi']-f0)>.004)|(np.abs(o['dd']-g0).max(1)>.05)
    if not degis:return None
    for o in K.values():
        if n>4:
            o['fi']=yumusat(o['fi'],a.dongu,.9);o['dd']=yumusat(o['dd'],a.dongu,.9)
            for _ in range(20):   # itme yönü birden ters dönerse dirsek sıçramasın
                if np.abs(np.diff(o['fi'])).max()<.16:break
                o['fi']=yumusat(o['fi'],a.dongu,1.5);o['dd']=yumusat(o['dd'],a.dongu,1.5)
    return yeni() if any(np.abs(o['fi']).max()>.01 or np.abs(o['dd']).max()>.1 for o in K.values()) else None
def coz(isk,a,JJ=None):
    """-> Q [kare][kemik] (R,t), eller, ham eklemler"""
    KK=kareler(a);JJ=JJ or ritim(a,[B.solve(k) for k in KK]);n=len(KK);R=[{} for _ in KK];O=[{} for _ in KK];J0=isk.J;eld={}
    P=parcalar(a,JJ)
    for i,J in enumerate(JJ):
        j=lambda k:V(J[k]);r,o=R[i],O[i];u1=birim(j('wai')-j('pel'));hx=j('hiL')-j('hiR');X=birim(dik(hx,u1));r['pel']=np.stack([X,u1,np.cross(X,u1)],1);o['pel']=j('pel')
        u2=birim(j('nek')-j('wai'));X=birim(dik(j('shL')-j('shR'),u2));g=r['gov']=np.stack([X,u2,np.cross(X,u2)],1);o['gov']=o['bel']=j('wai');r['bel']=orta(r['pel'],g,.5)
        hd=birim(j('ne2')-j('nek'));hf=birim(j('nos')-j('he1')-2.5*hd);r['kaf']=F(hd,hf);ch=j('nek')-3*u2;o['boy']=ch+u2*(J0['boy'][1]-137)+g[:,2]*J0['boy'][2];r['boy']=orta(g,r['kaf'],.5)
        o['kaf']=o['boy']+r['boy']@(J0['kaf']-J0['boy'])
    rest={'pel':np.array([0,89,0.]),'gov':np.array([0,109.16,0]),'bel':np.array([0,109.16,0]),'boy':J0['boy'],'kaf':J0['kaf']}
    el_=getattr(a,'el',None) or {};kulplar=[]
    for q in 'LR':
        s=1 if q=='L' else -1;j=lambda i,k:V(JJ[i][k+q]);S=[j(i,'sh') for i in range(n)];E=[j(i,'el') for i in range(n)];W=[j(i,'wr') for i in range(n)];A=[j(i,'ha') for i in range(n)]
        U=[birim(E[i]-S[i]) for i in range(n)];Fa=[birim(W[i]-E[i]) for i in range(n)];bk=[math.degrees(math.acos(np.clip(U[i]@Fa[i],-1,1))) for i in range(n)]
        C=[birim(dik(Fa[i],U[i])) if bk[i]>1 else None for i in range(n)];D=[float(yum(6,17,b)) for b in bk]
        def d0(i):
            g=R[i]['gov'];d=-g[:,1];return birim(dik(cevir(d,U[i])@birim(g[:,2]-.25*s*g[:,0]),U[i])),math.acos(np.clip(d@U[i],-1,1))
        C=tasi(C,D,d0)(U)
        if a.dongu and max(D)<.35:   # düz kol daire çizince biriken burulma tura yayılır, baş ve son aynı olur
            v=cevir(U[-1],U[0])@C[-1];w=math.atan2(np.cross(C[0],v)@U[0],C[0]@v);C=[don(U[i],-w*i/(n-1))@C[i] for i in range(n)]
        ou=birim(J0['el'+q]-J0['sh'+q]);H=[np.cross(U[i],C[i]) for i in range(n)];rd=None
        kls=G_kla(isk,q)
        tau=[]
        for i in range(n):
            r,o,g=R[i],O[i],R[i]['gov'];r['ua2'+q]=F(U[i],C[i])@isk.R['ua'+q].T;Rs=cevir(g@ou,U[i])@g;d=Rs.T@r['ua2'+q];ax=ou;tau.append((Rs,math.atan2(np.array([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]])@ax/2,np.clip((np.trace(d)-1)/2,-1,1))))
        i0=int(np.argmin([math.acos(np.clip(U[i]@(R[i]['gov']@ou),-1,1)) for i in range(n)]));T=[t for _,t in tau]
        for st in(1,-1):
            for i in range(i0+st,n if st>0 else -1,st):T[i]+=2*math.pi*round((T[i-st]-T[i])/(2*math.pi))
        for i in range(n):
            r,o,g=R[i],O[i],R[i]['gov'];r['ua1'+q]=don(U[i],T[i]*.5)@tau[i][0];o['ua1'+q]=o['ua2'+q]=S[i]
            ic=o['gov']+g@(kls-rest['gov']);k=cevir(g@(J0['sh'+q]-kls),S[i]-ic)@g;r['kla'+q]=orta(np.eye(3),cevir(g@ou,U[i]),.16)@k;o['kla'+q]=S[i]
        # ---- el ----
        hint=el_.get(q,el_.get('*'))
        aday=[]
        for i in range(n):
            b={}
            for a_,pc in enumerate(P[i]):
                for b_,(f,c) in enumerate(pc):
                    if f in(3,6) and len(c)==2 and .75<c[0][1]<2.3:
                        x,y=V(c[0][0]),V(c[1][0]);d=yakin(A[i],x,y)
                        if np.linalg.norm(y-x)>4 and d<2.6 and abs(birim(y-x)@Fa[i])<.86:b[a_,b_]=(d,birim(y-x))
            aday.append(b)
        say={};[say.setdefault(k,[]).append(v[0]) for b in aday for k,v in b.items()]
        en=min(say,key=lambda k:(-len(say[k]),sum(say[k]))) if say else None   # el hareket boyunca aynı parçayı tutar
        tut=[b[en][1] if en in b else None for b in aday]
        kablo=sum(any(f==3 and len(c)==2 and c[0][1]<=.75 and min(np.linalg.norm(V(p)-A[i]) for p,_ in c)<1.2 for pc in P[i] for f,c in pc) for i in range(n))>n*.6 and not any(t is not None for t in tut)
        if kablo and hint is None:hint='notr'
        kulp=[]
        kav=sum(t is not None for t in tut)>n*.5 or hint in('alt','ust','notr','kavra');duz=[float(B.pr(s,KK[i].get('duz',0)) or 0) for i in range(n)];eld[q]=0 if kav else 2 if max(duz)>.5 else 1
        if hint=='gevsek':eld[q]=1;kav=False
        rf=isk.R['fa'+q];mr=1 if q=='L' else -1
        RH=[F(Fa[i],np.cross(H[i],Fa[i]))@rf.T for i in range(n)];bur=[]
        if kav and any(t is not None for t in tut):   # barın görünmediği karede eksen en yakın kareden ön kolla taşınır
            dolu=[i for i in range(n) if tut[i] is not None]
            for i in range(n):
                if tut[i] is None:k=min(dolu,key=lambda v:abs(v-i));tut[i]=RH[i]@RH[k].T@tut[k]
        if kav:   # avucun yönü: kareler arası kesintisiz; hangi yüzün kavradığına dirseğin en büküldüğü karede bakılır (düz kolda ön kolun dönüşü belirsizdir)
            KV=[]
            for i in range(n):
                cf=birim(np.cross(H[i],Fa[i]));m=H[i]*mr;y=birim(A[i]-W[i]);rr=tut[i]
                if rr is None:sg=math.radians({'alt':80,'ust':-80}.get(hint,0));rr=np.cross(cf*math.sin(sg)+m*math.cos(sg),y)*s   # kulp ekseni avuç yönünden
                yy=birim(dik(y,rr));nn=np.cross(yy,rr)*s
                if KV and nn@KV[-1][1]<0:nn=-nn
                KV.append((yy,nn));bk_=max(bk);k0=next(i for i in range(n) if bk[i]>=bk_-3)
            ey=next(((i,KK[i]['elyon']) for i in range(n) if duz[i]>.5 and KK[i].get('elyon') is not None),None)
            if ey:cev=KV[ey[0]][1]@V(B.pr(s,ey[1]))<0
            elif isinstance(hint,tuple):g=R[round(hint[0]*(n-1))]['gov'];f,u,ic=hint[1];cev=KV[round(hint[0]*(n-1))][1]@(g[:,2]*f+g[:,1]*u-g[:,0]*s*ic)<0   # avucun gövdeye göre yönü doğrudan yazılmış
            else:
                nn=birim(dik(KV[k0][1],Fa[k0]));a1=math.degrees(math.atan2(nn@np.cross(H[k0],Fa[k0]),nn@(H[k0]*mr)))
                cev=(a1>0)!=(hint=='alt') if hint in('alt','ust') else not -118<a1<=62   # yazılmamışsa: nötr ya da avuç aşağı
            if cev:KV=[(yy,-nn) for yy,nn in KV]
        for i in range(n):
            r,o=R[i],O[i];h=H[i];cf=birim(np.cross(h,Fa[i]));Rh=RH[i];m=h*mr;y=birim(A[i]-W[i]);o['fa1'+q]=o['fa2'+q]=E[i]
            yo=Rh@isk.R['el'+q]   # doğal: ön kolla birlikte
            if kav:
                yy,nn=KV[i]
                rr=np.cross(nn,yy)*s;M=np.stack([yy,nn,rr],1);kulp.append((A[i]-rr*5.6,A[i]+rr*5.6,1.35,1.35))
            else:
                Q=Rh@don(isk.J['wr'+q]-isk.J['el'+q],0)@isk.R['el'+q];M=cevir(Fa[i],y)@Q
                if hint in('alt','ust','notr') or isinstance(hint,(int,float)):
                    sg=math.radians({'alt':80,'ust':-80,'notr':0}.get(hint,hint));nn=birim(dik(cf*math.sin(sg)+m*math.cos(sg),y));M=np.stack([y,nn,np.cross(nn,y)*s],1)
                if duz[i]>0:
                    z=birim(V(B.pr(s,KK[i].get('elyon',(0,-1,0)))));yy=birim(dik(y if duz[i]>.98 else y,z));nn=z;M2=np.stack([yy,nn,np.cross(nn,yy)*s],1);M=orta(M,M2,duz[i])
            Re=M@isk.R['el'+q].T;r['el'+q]=Re;o['el'+q]=(A[i],isk.R['gc'+q]) if kav else W[i]
            w=quat(Re@Rh.T);bur.append(2*math.atan2(w[1:]@Fa[i],w[0]))   # elin ön kol ekseni çevresindeki burulması
        bur=[(b+math.pi)%(2*math.pi)-math.pi for b in bur];i0=int(np.argmin(np.abs(bur)))
        for st in(1,-1):
            for i in range(i0+st,n if st>0 else -1,st):bur[i]+=2*math.pi*round((bur[i-st]-bur[i])/(2*math.pi))
        for i in range(n):R[i]['fa1'+q]=don(Fa[i],bur[i]*.25)@RH[i];R[i]['fa2'+q]=don(Fa[i],bur[i]*.72)@RH[i]
        if kablo and kav:kulplar.append((0,0,kulp))
        for k in('ua1','ua2'):rest[k+q]=J0['sh'+q]
        rest['kla'+q]=J0['sh'+q];rest['fa1'+q]=rest['fa2'+q]=J0['el'+q];rest['el'+q]=J0['wr'+q]
        # ---- bacak ----
        H_=[j(i,'hi') for i in range(n)];K=[j(i,'kn') for i in range(n)];A=[j(i,'an') for i in range(n)];U=[birim(K[i]-H_[i]) for i in range(n)];Vs=[birim(A[i]-K[i]) for i in range(n)];bk=[math.degrees(math.acos(np.clip(U[i]@Vs[i],-1,1))) for i in range(n)]
        C=[birim(-dik(Vs[i],U[i])) if bk[i]>1 else None for i in range(n)];D=[float(yum(8,22,b)) for b in bk]
        def e0(i):
            g=R[i]['pel'];d=-g[:,1];return birim(dik(cevir(d,U[i])@birim(g[:,2]+.1*s*g[:,0]),U[i])),math.acos(np.clip(d@U[i],-1,1))
        C=tasi(C,D,e0)(U);ou=birim(J0['kn'+q]-J0['hi'+q]);tau=[]
        for i in range(n):
            r,g=R[i],R[i]['pel'];r['th2'+q]=F(U[i],C[i])@isk.R['th'+q].T;Rs=cevir(g@ou,U[i])@g;d=Rs.T@r['th2'+q];tau.append((Rs,math.atan2(np.array([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]])@ou/2,np.clip((np.trace(d)-1)/2,-1,1))))
        T=[t for _,t in tau]
        for i in range(1,n):T[i]+=2*math.pi*round((T[i-1]-T[i])/(2*math.pi))
        for i in range(n):
            r,o=R[i],O[i];r['th1'+q]=don(U[i],T[i]*.5)@tau[i][0];o['th1'+q]=o['th2'+q]=H_[i];h=np.cross(U[i],C[i]);r['sh'+q]=F(Vs[i],np.cross(h,Vs[i]))@isk.R['sh'+q].T;o['sh'+q]=K[i]
            fd=birim(j(i,'to')-j(i,'hl'));cf=birim(np.cross(h,Vs[i]));up=dik(-Vs[i],fd);up=-up if fd@Vs[i]>0 and up@cf<0 else up;up=up+dik(cf,fd)*(1-float(yum(.12,.4,np.linalg.norm(up))));ft=F(birim(dik(up,fd)),fd)@isk.R['ft'+q].T;r['ft'+q]=ft;o['ft'+q]=A[i]
            tp=o['tp'+q]=A[i]+ft@(J0['tp'+q]-J0['an'+q]);pit=math.asin(np.clip(-fd[1],-1,1));ayak=KK[i].get('foot') is not None and B.pr(s,KK[i].get('foot')) is not None and B.pr(s,KK[i].get('leg')) is None
            x=birim(np.cross(ft[:,1],ft[:,2]));w=(.95 if ayak else .2)*float(yum(.15,.4,pit))*min(pit,1.05);r['tp'+q]=don(ft[:,0],-w)@ft
        rest['th1'+q]=rest['th2'+q]=J0['hi'+q];rest['sh'+q]=J0['kn'+q];rest['ft'+q]=J0['an'+q];rest['tp'+q]=J0['tp'+q]
    out=[]
    for i in range(n):
        f=[]
        for k in KEM:
            r,o,o0=R[i][k],O[i][k],rest[k]
            if isinstance(o,tuple):o,o0=o
            f.append((r,o-r@o0))
        out.append(f)
    return out,eld,JJ,P,kulplar
def G_kla(isk,q):s=1 if q=='L' else -1;return np.array([2.2*s,137.6,0.])
# ---------- ekipman ----------
def yonler():
    o=set()
    for i in range(-3,4):
        for j in range(-3,4):
            for k in range(-3,4):
                if max(abs(i),abs(j),abs(k))==3 and (i%3==0)+(j%3==0)+(k%3==0)>=1:
                    v=np.array([i,j,k],float);o.add(tuple((v/np.linalg.norm(v)).round(6)))
    return np.array(sorted(o))
YON=yonler()
def kabuk(P,r):
    """kürelerin dışbükey zarfı -> tepe, normal, üçgen"""
    from scipy.spatial import ConvexHull
    pts=[];nr=[]
    halka=len(P)>=20
    if halka:   # disk ya da silindir: eksene göre yön
        c=P.mean(0);_,_,vt=np.linalg.svd(P-c);ax=vt[2] if np.linalg.svd(P-c,compute_uv=False)[2]<.05 else None
        if ax is None:
            d=P[len(P)//2:].mean(0)-P[:len(P)//2].mean(0);ax=birim(d)
        for p,q in zip(P,r):
            e=p-c;e=birim(e-ax*(e@ax))
            for t in(-90,-50,-20,0,20,50,90):t=math.radians(t);v=e*math.cos(t)+ax*math.sin(t);pts.append(p+v*q);nr.append(v)
    else:
        c=P.mean(0);_,_,vt=np.linalg.svd(P-c,full_matrices=True)
        # kutu kenarlarına uyan eksenler
        E=[];
        for i in range(len(P)):
            for j in range(i+1,len(P)):E.append(P[j]-P[i])
        E=sorted(E,key=np.linalg.norm);ax=[birim(E[0])]
        for e in E:
            v=birim(e)
            if len(ax)==1 and abs(v@ax[0])<.02:ax.append(v)
        if len(ax)==1:ax.append(birim(np.cross(ax[0],[0,1,0] if abs(ax[0][1])<.9 else [1,0,0])))
        ax.append(np.cross(*ax));M=np.array(ax);nx=YON@M
        # zarfın düz yüzlerinin normalleri de eklenir
        if len(P)>=4:
            try:
                h=ConvexHull(P+np.random.RandomState(1).normal(0,1e-4,P.shape));nx=np.concatenate([nx,h.equations[:,:3]])
            except Exception:pass
        for p,q in zip(P,r):
            for v in nx:pts.append(p+v*q);nr.append(v)
    pts,nr=np.array(pts),np.array(nr);h=ConvexHull(pts,qhull_options='QJ Pp' if False else 'Qt');T=h.simplices.copy();f=np.cross(pts[T[:,1]]-pts[T[:,0]],pts[T[:,2]]-pts[T[:,0]]);ters=(f*h.equations[:,:3]).sum(1)<0;T[ters]=T[ters][:,[0,2,1]]
    u=np.unique(T);y=np.full(len(pts),-1);y[u]=range(len(u));return pts[u],nr[u],y[T]
def oturt(A,B_):
    """A noktalarını B'ye götüren katı dönüş; kalan hata"""
    a,b=A.mean(0),B_.mean(0);U,_,Vt=np.linalg.svd((A-a).T@(B_-b));d=np.sign(np.linalg.det(Vt.T@U.T)) or 1;R=Vt.T@np.diag([1,1,d])@U.T;t=b-R@a;return R,t,np.abs((A@R.T+t)-B_).max()
def kutumu(A):
    """noktalar dikdörtgen ya da dikdörtgenler prizması köşeleriyse (eksenler, yarı ölçüler)"""
    if len(A) not in(4,8):return None
    D=sorted((A[j]-A[i] for i in range(len(A)) for j in range(i+1,len(A))),key=np.linalg.norm);ax=[]
    for d in D:
        if np.linalg.norm(d)<.05:return None
        v=birim(d)
        if all(abs(v@a)<.02 for a in ax):ax.append(birim(v-sum(((v@a)*a for a in ax),np.zeros(3))))
        if len(ax)==3:break
    if len(ax)<2:return None
    if len(ax)==2:ax.append(np.cross(*ax))
    M=np.array(ax);M[2]*=np.sign(np.linalg.det(M));K=A@M.T;h=np.abs(K).max(0)
    return (M.T,h) if np.abs(np.abs(K)-h).max()<.12 and len({tuple(q) for q in np.sign(np.where(h>.1,K,0)).astype(int)})==len(A) else None
# malzeme: 0 metal, 1 lastik (plaka, dambıl), 2 döşeme/kutu, 3 kablo, 4 duvar, 5 boyalı makine iskeleti (f 7), 6 ağırlık plakası (f 8)
def koseler(h,y):
    """kutunun köşe noktaları, yuvarlağın merkezinde"""
    return np.array([[a,b,c] for a in(-1,1) for b in(-1,1) for c in(-1,1)])*h
def ekipman(P,sekil):
    """-> [(tür, malzeme, veri)], tür 0 çubuk/küre: kare başına (a,b,r); tür 1 katı parça: (şekil no, kare başına R,t); tür 2 yuvarlak köşeli kutu: ((yarı ölçü, yuvarlak), kare başına R,t)"""
    o=[];m=len(P[0])
    for k in range(m):
        for g in range(len(P[0][k])):
            f,c=P[0][k][g];H=[np.array([V(p) for p,_ in P[i][k][g][1]]) for i in range(len(P))];r=np.array([x for _,x in c],float)
            if f==5:continue
            if len(c)<=2:
                mal=f-2 if f in(7,8) else 3 if f==6 or f==3 and r.max()<.75 else 0 if f==3 else 1;o.append((0,mal,[(h[0],h[-1],r[0],r[-1]) for h in H]));continue
            if len(c)>=20:   # disk ya da silindir: ortak şekil, yalnız ekseni döner
                m2=len(c)//2;ik=np.linalg.svd(H[0]-H[0].mean(0),compute_uv=False)[2]>.05;X=[];ax0=None
                for h in H:
                    ax=birim(h[m2:].mean(0)-h[:m2].mean(0)) if ik else birim(np.cross(h[len(c)//4]-h[0],h[m2]-h[0]))
                    if ax0 is None:R=cevir([0,0,1.],ax)
                    else:R=cevir(ax0,ax)@R
                    ax0=ax;X.append((R,h.mean(0)))
                an=('disk',ik,round(float(np.linalg.norm(H[0][0]-H[0][:m2 if ik else None].mean(0))),1),round(float(np.linalg.norm(H[0][m2:].mean(0)-H[0][:m2].mean(0))),1) if ik else 0,round(float(r[0]),1))
                if an not in sekil:sekil[an]=(len(sekil),(H[0]-X[0][1])@X[0][0],r)
                o.append((1,f-2 if f in(7,8) else 0 if f==3 else 1,sekil[an][0],X));continue
            A=H[0]-H[0].mean(0);X=[oturt(A,h) for h in H]
            if max(x[2] for x in X)>.35:print('   esneyen parça',max(x[2] for x in X).round(1),len(c))
            mal=f-2 if f in(7,8) else 1 if len(c)>=20 else 4 if np.ptp(H[0][:,1])>90 and len(c)==4 else 2;kt=kutumu(A) if np.ptp(r)<.01 else None
            if kt:o.append((2,mal,(kt[1],float(r[0])),[(x[0]@kt[0],x[1]) for x in X]));continue
            an=(tuple(A.round(1).ravel()),tuple(r.round(2)))
            if an not in sekil:sekil[an]=(len(sekil),A,r)
            o.append((1,mal,sekil[an][0],[(x[0],x[1]) for x in X]))
    return o

def adim(Q):
    """ardışık iki kare arasında en çok dönen kemiğin açısı"""
    A=np.array([[r for r,_ in f] for f in Q]);t=np.einsum('ikab,ikab->ik',A[:-1],A[1:]);return math.degrees(np.arccos(np.clip((t-1)/2,-1,1)).max()) if len(Q)>1 else 0
def cozsik(isk,a,en=16,ust=96):
    """çizici kareler arasını düz geçtiği için kareleri dönüş küçülene dek sıklaştırır"""
    o=coz(isk,a)
    while (g:=adim(o[0]))>en and a.n<ust:a.n=min(ust,math.ceil(a.n*(2 if g>en*1.5 else 1.5)));o=coz(isk,a)
    Y=ayir(isk,a,o[2],o[0]) if not getattr(a,'serbest',False) else None
    return coz(isk,a,Y) if Y else o
