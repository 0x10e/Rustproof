"""MakeHuman (CC0) gövdesinden, iskeletimizle aynı ölçüde, derisi kemiklere bağlı bir manken üretir."""
import json,os
import numpy as np
YOL=os.path.dirname(os.path.abspath(__file__));KY=YOL+'/kaynak/'
def obj():
    V=[];F=[];g=None
    for l in open(KY+'base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ':g=l[2:].strip()
        elif l[:2]=='f ':F.append((g,[int(q.split('/')[0])-1 for q in l.split()[1:]]))
    return np.array(V),F
def hedef(V,ad,w):
    for l in open(KY+ad+'.target'):
        if l[0]!='#' and l.strip():
            q=l.split();V[int(q[0])]+=w*np.array([float(x) for x in q[1:4]])
# atletik ölçü: baldırdan önce uyluk, omuz ve sırt büyür
EKHEDEF={'upperleg-muscle-incr':1.,'lowerleg-muscle-incr':.12,'upperarm-shoulder-muscle-incr':.75,'upperarm-muscle-incr':.35,'lowerarm-muscle-incr':.3,'torso-muscle-dorsi-incr':.6,'torso-muscle-pectoral-incr':.35,'torso-vshape-incr':.25,'stomach-tone-incr':1.,'buttocks-volume-incr':.35,'mouth-angles-up':.7}
def ham(kas=1.,oran=.75,yalin=.45):
    V,F=obj();hedef(V,'caucasian-male-young',1);hedef(V,'universal-male-young-averagemuscle-averageweight',1-kas);hedef(V,'universal-male-young-maxmuscle-averageweight',kas*(1-yalin));hedef(V,'universal-male-young-maxmuscle-minweight',kas*yalin);hedef(V,'male-young-maxmuscle-averageweight-idealproportions',oran)
    for k,w in EKHEDEF.items():
        for f in([k] if os.path.exists(KY+k+'.target') else ['l-'+k,'r-'+k]):hedef(V,f,w)
    return V,F
# ---------- iskelet ----------
# Çizim eksenleri: X sola, Y yukarı, Z öne (body.py'deki z, y, x). Birim cm. Ölçüler body.py ile aynı olmalı.
import sys;sys.path.insert(0,YOL+'/../library')
import body as B
KEM=['pel','bel','gov','boy','kaf']+[k+q for q in 'LR' for k in('kla','ua1','ua2','fa1','fa2','el','th1','th2','sh','ft','tp')];KI={k:i for i,k in enumerate(KEM)}
def sahip(b):
    """MakeHuman kemiği -> bizim kemik"""
    q=b[-1] if b[-2:] in('.L','.R') else '';n=b[:-2] if q else b
    T={'root':'pel','pelvis':'pel','spine05':'pel','spine04':'bel','spine03':'bel','spine02':'gov','spine01':'gov','breast':'gov','neck01':'boy','neck02':'boy','neck03':'boy','clavicle':'kla','shoulder01':'kla','upperarm01':'ua1','upperarm02':'ua2','lowerarm01':'fa1','lowerarm02':'fa2','wrist':'el','upperleg01':'th1','upperleg02':'th2','lowerleg01':'sh','lowerleg02':'sh','foot':'ft'}
    if n in T:return T[n]+(q if T[n] not in('pel','bel','gov','boy') else '')
    if n[:4]=='meta' or n[:6]=='finger':return 'el'+q
    if n[:3]=='toe':return 'tp'+q
    return 'kaf'
OLC=165.2/17.4813
def birim(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def taban(y,x):
    """y ekseni kesin, x'e en yakın dik eksen -> 3x3 (sütunlar x,y,z)"""
    y=birim(np.asarray(y,float));x=np.asarray(x,float);x=birim(x-y*(x@y));return np.stack([x,y,np.cross(x,y)],1)
def hazirla():
    V,F=ham();s=json.load(open(KY+'default.mhskel'));W=json.load(open(KY+'default_weights.mhw'))['weights'];y0=V[[i for g,f in F if g=='body' for i in f]][:,1].min()
    V=(V-[0,y0,0])*OLC;V[:,2]-=.8;J={k:V[v].mean(0) for k,v in s['joints'].items()};jb=lambda n,e='head':J[s['bones'][n][e]]
    F=[(g,f) for g,f in F if g in('body','helper-l-eye','helper-r-eye') or 'lashes-2' in g];f=[f for _,f in F];u=sorted({i for q in f for i in q});m={i:k for k,i in enumerate(u)};f=[[m[i] for i in q] for q in f];n=len(u)
    w=np.zeros((n,len(KEM)));ham_=np.zeros((n,));ince={}
    for b,l in W.items():
        k=KI[sahip(b)]
        for i,x in l:
            if i in m:w[m[i],k]+=x
        if b[:6]=='finger' or b[:4]=='meta':ince[b]=[(m[i],x) for i,x in l if i in m]
    yuz=np.zeros((n,4))   # göz küresi, kirpik, üst dudak, alt dudak
    for g,q in F:
        if g!='body':ix=[m[i] for i in q];w[ix]=0;w[ix,KI['kaf']]=1;yuz[ix,int('lash' in g)]=1
    for k,t in((2,'upper'),(3,'lower')):
        D=np.zeros_like(V);hedef(D,f'mouth-{t}lip-volume-incr',1);D=np.linalg.norm(D,axis=1)[u];yuz[:,k]=D/D.max()
    w/=w.sum(1,keepdims=True)
    return dict(P=V[u],F=f,W=w,jb=jb,ince=ince,s=s,yuz=yuz)
# ---------- kas haritası (ham gövde, santimetre) ----------
def pol(u,v,P):
    """noktaların çokgene işaretli uzaklığı: içeride artı"""
    P=np.array(P,float);Q=np.roll(P,-1,0);d=np.full(len(u),1e9);ic=np.zeros(len(u),bool)
    for (ax,ay),(bx,by) in zip(P,Q):
        ex,ey=bx-ax,by-ay;t=np.clip(((u-ax)*ex+(v-ay)*ey)/(ex*ex+ey*ey+1e-9),0,1);d=np.minimum(d,np.hypot(u-ax-t*ex,v-ay-t*ey))
        if ay!=by:ic^=((ay>v)!=(by>v))&(u<(bx-ax)*(v-ay)/(by-ay)+ax)
    return np.where(ic,d,-d)
KASLAR=['gogus','sirt','omuz','trapez','biceps','triceps','onkol','karin','bel','kalca','onbacak','arkabacak','icbacak','baldir','boyun','ustgogus','altgogus','onomuz','yanomuz','arkaomuz','kanat','ortasirt','yankarin','duzkarin','kaval','ortakalca','ustkol','kurek','disli','rektus','don']
def kaslar(P,W,jb):
    x=np.abs(P[:,0]);y=P[:,1];z=P[:,2];n=len(P);S={};w=lambda *k:sum(W[:,KI[a+q]] if a+q in KI else W[:,KI[a]] for a in k for q in('LR' if a+'L' in KI else ('',)))
    kol=w('ua1','ua2','fa1','fa2','el');bacak=w('th1','th2','sh','ft','tp');A=lambda b:np.array(jb(b+'.L'))*[1,1,1]
    def uzuv(a,b,on):
        a,b=A(a),A(b);L=np.linalg.norm(b-a);u=(b-a)/L;c=np.array(on,float);c=birim(c-u*(c@u));l=np.cross(u,c);l=l if l[0]>0 else -l;p=np.stack([x,y,z],1)-a
        r=p-np.outer(p@u,u);return p@u/L,np.degrees(np.arctan2(r@l,r@c)),np.linalg.norm(r,axis=1),L
    # gövde ortası: önü arkadan ayıran yüzey
    orta=np.interp(y,[80,100,120,135,142],[-.5,1.5,0,-1.5,1.5]);on,ar=z-orta,orta-z
    t,f,r,L=uzuv('upperarm01','lowerarm01',[0,0,1]);kd=np.where(kol>.02,0,-6);R=.09
    f360=np.where(f<-100,f+360,f)   # arka orta 180
    S['biceps']=pol(t*L,f*R,[(6.5,-1),(9,-4.2),(15,-5.2),(20.5,-4),(23,-1),(22.5,2),(19,5),(13,5.2),(9,3.6)])+kd
    S['triceps']=pol(t*L,(f360-180)*R,[(4.5,1),(6.5,-4.5),(10,-7.4),(16,-7.6),(20.5,-5.2),(22.8,-1.5),(22.8,1.5),(20.5,5),(14,7.4),(7,6.8)])+kd
    # omuz başı: omuz ekleminin dışını saran, kolun ortasında sivrilen üçgen
    s=A('upperarm01');dy=y-s[1];ust=pol(np.where(t<0,t*L*.9,t*L),(f-85)*R,[(-9,-8.5),(-3,-10),(3,-9),(8,-4.6),(12.8,0),(8,4.6),(3,9.5),(-3,10.5),(-9,8.5)])
    S['omuz']=np.minimum(ust,np.minimum((x-s[0])+5.2-np.clip(-dy,0,9)*.1,14-np.linalg.norm(np.stack([x,y,z],1)-s,axis=1)))+np.where(kol+w('kla')>.05,0,-6)
    te,fe,re,Le=uzuv('lowerarm01','wrist',[0,1,0]);S['onkol']=np.where(w('fa1','fa2')>.3,np.minimum(te*Le-1.2,(.8-te)*Le),-6)
    g=np.where(kol>.6,-4,0)
    S['gogus']=np.minimum(pol(x,y,[(.5,119.2),(5,117.2),(10,117.6),(14.5,120.4),(17.4,124.4),(18.8,128),(17,131.2),(12.5,134),(6,134.8),(1.2,133.6),(.5,130)]),on-1)+g
    S['karin']=np.minimum(pol(x,y,[(-1,115.6),(3.5,115.9),(6.6,113.4),(7.6,108),(7.6,100),(6.4,93),(3.5,87),(-1,85)]),on-1)
    yan=g-kol*20+np.minimum(pol(on,y,[(-3,99),(1,97.5),(4.5,98.5),(6.2,103),(5.4,110),(3.2,114.5),(0,113),(-3,108)]),x-7.9);S['karin']=np.maximum(S['karin'],yan)+np.where(bacak>.7,-4,0)
    S['sirt']=np.minimum(np.maximum(pol(x,y,[(1.2,103.5),(4,102),(8,104.5),(12.2,110),(15,116.5),(17.6,122.5),(18.6,126),(15.5,128.4),(9.5,126.4),(5.6,121.8),(2.4,113)]),pol(x,y,[(6.5,124.5),(10,127.4),(15.5,129.4),(11,132.2),(8,131)])),ar-.2)+g
    S['trapez']=np.maximum(np.minimum(pol(x,y,[(-1,146),(3.6,146.5),(5.2,142.3),(10,139.8),(15.4,138.2),(14.6,135),(9.6,133.6),(5.8,127.5),(2.5,118.5),(-1,114.5)]),ar+1.2),np.minimum(pol(x,y,[(4.4,144),(6,141.6),(14.5,138.4),(13.5,137),(5.4,139)]),ar+5))+g
    S['bel']=np.minimum(pol(x,y,[(-1,96.5),(2.6,97.5),(5.4,100),(5.8,106),(4.6,113),(2.8,118),(-1,117)]),ar-.5)
    kaset=np.arctan2(z-(-1),x)  # yana doğru sarma
    S['kalca']=np.minimum(pol(np.where(ar>-4,x,-9),y,[(.7,82),(.7,93),(3,97.2),(8,99),(12.5,98),(15.6,94),(17,88),(16.6,83),(12.5,79),(6.5,78.6)]),ar+1.5-np.clip(y-92,0,9)*.25)
    t,f,r,L=uzuv('upperleg01','lowerleg01',[0,0,1]);R=.14;f360=np.where(f<0,f+360,f);kd=np.where(bacak>.02,0,-6)
    S['onbacak']=pol(t*L,f*R,[(-1,3.5),(4,-1),(12,-4.5),(22,-6.8),(30,-8.4),(35.5,-7.6),(38,-4),(36.6,-1),(37.4,3),(34.5,8),(27,11.8),(14,12.6),(4,10.6),(-1,7.5)])+kd
    S['arkabacak']=pol(t*L,(f360-180)*R,[(6.5,-3),(8,4.5),(16,7.6),(26,7.8),(34,7.4),(40.5,5.6),(41,3),(36,.6),(41,-3),(40.5,-6),(33,-8.2),(22,-9.2),(12,-8.4)])+kd
    S['icbacak']=pol(t*L,f*R,[(-4,-6.5),(3,-4.6),(12,-7),(22,-9.6),(29,-11.8),(26,-14.5),(14,-15.4),(4,-16.5),(-4,-16)])+np.where(w('th1','th2','pel')>.5,0,-6)
    t,f,r,L=uzuv('lowerleg01','foot',[0,0,1]);R=.1;f360=np.where(f<0,f+360,f)
    S['baldir']=pol(t*L,(f360-180)*R,[(1.5,-2),(3,-6.5),(8,-9.4),(15,-9.2),(20.5,-6.4),(24,-2.4),(26,0),(23,2.6),(19,6.6),(12,9),(6,8.4),(2,5.4),(3.2,0)])+np.where(w('sh')>.4,0,-6)
    S['boyun']=np.minimum(np.where(w('boy','kaf','gov')>.5,pol(z-1,y,[(-6,151),(-4.5,142.5),(1,139.5),(6,139),(7,144),(4.5,147),(1,150)]),-6),8-x)
    # ince bölgeler
    S['ustgogus']=np.minimum(S['gogus'],y-(128.6-np.clip(x,0,19)*.12));S['altgogus']=np.minimum(S['gogus'],(127.2-np.clip(x,0,19)*.02)-y)
    t,f,r,L=uzuv('upperarm01','lowerarm01',[0,0,1]);om=S['omuz'];S['onomuz']=np.minimum(om,(62-f)*.11);S['yanomuz']=np.minimum(om,np.minimum((f-30)*.11,(142-f)*.11));S['arkaomuz']=np.minimum(om,np.where(f<-120,6,(f-112)*.11))
    S['kurek']=np.minimum(pol(x,y,[(6.2,130.4),(10,131),(15.5,129),(17.6,127),(14,122),(9.6,117.4),(7,121)]),ar-.2)+g   # kürek kemiğinin üstü: omuz döndürücüler
    S['ustkol']=pol(t*L,(f-88)*.09,[(13.5,-1.5),(16.5,-3),(21.5,-2.6),(24.4,-.6),(23.5,1.6),(17.5,2.4),(14,1)])+np.where(kol>.02,0,-6)
    sr=S['sirt'];S['kanat']=np.minimum(sr,np.maximum(126.6-y,x-15.5));S['ortasirt']=np.minimum(np.maximum(sr,np.minimum(pol(x,y,[(1.4,118),(4.5,121),(8,125),(10.5,128),(9.6,134),(5,135),(1.4,134)]),ar-.2)+g),y-116)
    ka=S['karin'];S['yankarin']=yan+np.where(bacak>.7,-4,0);S['duzkarin']=np.minimum(ka,8.3-x)
    t,f,r,L=uzuv('lowerleg01','foot',[0,0,1]);S['kaval']=pol(t*L,f*.1,[(2.5,1),(6,-1.4),(16,-1.6),(27,-1.8),(34,-2),(34,.6),(25,4),(14,6.4),(6,6),(2.5,3.6)])+np.where(w('sh')>.4,0,-6)
    S['disli']=np.full(n,-6.);S['rektus']=S['onbacak']   # asıl sınırlar anatomi.npz'de
    S['ortakalca']=np.minimum(pol(np.where(ar>-5.5,ar,-9),y,[(-4.5,98),(-3.5,92),(-1,89),(3,92.5),(6,96),(5,99.5),(0,100.5)]),x-7)
    t,f,r,L=uzuv('upperleg01','lowerleg01',[0,0,1]);S['don']=np.minimum(98.6+np.clip(ar,-3,3)*.25-y,(.36-t)*L*np.where(bacak>.02,1,9))
    S['don']=np.where(kol>.3,-6,np.where(y>105,-6,np.where(y<60,-6,S['don'])))
    for k in('karin','yankarin','duzkarin','bel'):S[k]=np.minimum(S[k],-S['don']-.3)  # bel kasları şortun üstüne taşmaz
    return np.stack([np.clip(S[k],-6,6) for k in KASLAR],1)
def boya(x):
    """hareketin asıl ve yardımcı kaslarını çizilecek ince bölgelere çevirir"""
    a,k=x['anim'],x['kas'];genel=k in('esneme','kardiyo','tum');ana=list(x['yan']) if genel else [k];yan=[] if genel else list(x['yan']);ad=x['en'].lower()
    if x.get('boya'):
        q=x['boya'].split('/');return q[0].split('+'),(q[1].split('+') if len(q)>1 and q[1] else [])
    if ad=='suitcase carry':return ['yankarin','onkol','trapez'],['duzkarin']   # yana eğilmeye karşı yan karın direnir
    if genel:
        if 'karin' in ana and any(t in ad for t in('side','twist','rotation')):ana=[('yankarin' if t=='karin' else t) for t in ana]
        return ana,yan
    c=lambda l,e,y:[z for t in l for z in(y if t==e else [t])]
    if k=='gogus':
        if ad=='low cable fly':ana=['ustgogus'];yan=['altgogus']+yan   # eğimli presste göğsün iki parçası da asıl çalışır, üst şerit kol kalkınca omzun altında kalır
        elif any(t in ad for t in('decline','dip','incline push')) or ad=='cable crossover':ana=['altgogus'];yan=['ustgogus']+yan
        yan=c(yan,'omuz',['onomuz'])
    if ad=='copenhagen plank':return ana,['duzkarin','yankarin','omuz']
    if 'side plank' in ad:return ['yankarin'],['duzkarin','ortakalca','onomuz']   # yanda kalçayı havada orta kalça kası tutar
    if ad=='scapular push up':return ['disli'],['altgogus','ortasirt']   # dişli kas kürek kemiğini öne iter
    if ad in('cable hip flexion','standing knee raise'):return ['rektus'],['duzkarin']+[t for t in yan if t!='karin']
    if k=='omuz' and ad.endswith(('external rotation','internal rotation')):return (['kurek'],['arkaomuz']) if 'external' in ad else (['onomuz'],['gogus','kanat'])   # kürekaltı kası önden de arkadan da görünmez
    if k=='omuz':
        arka=any(t in ad for t in('rear','reverse','pull apart','face pull','external rotation'));yn=any(t in ad for t in('lateral raise','upright','cable lateral','side lateral'))
        ana=['arkaomuz'] if arka else ['yanomuz'] if yn else ['onomuz'] if 'front raise' in ad or 'internal' in ad else ['onomuz','yanomuz']
        if yn:yan=['onomuz']+yan
        if not arka and not yn:yan=yan
        yan=c(yan,'sirt',['ortasirt'])
    if k in('sirt',):
        orta=any(t in ad for t in('row',)) ;ana=['kanat','ortasirt'] if orta else ['kanat'];yan=(['ortasirt'] if not orta else [])+c(yan,'omuz',['arkaomuz'])
    if k=='triceps':yan=c(yan,'omuz',['onomuz'])
    if k=='trapez':yan=c(yan,'omuz',['yanomuz'])
    if k=='karin':
        if any(t in ad for t in('side','oblique','twist','rotation','woodchop','pallof','heel touch')):ana=['yankarin'];yan=['duzkarin']+yan
        elif any(t in ad for t in('bicycle',)):ana=['duzkarin','yankarin']
        else:ana=['duzkarin'];yan=['yankarin']+yan
        yan=c(yan,'omuz',['onomuz'])
    if k=='biceps' and any(t in ad for t in('hammer','reverse')):ana=['biceps','ustkol']
    if k=='kalca' and any(t in ad for t in('abduction','clam','side lying','lateral band','fire')):ana=['ortakalca'];yan=['kalca']+[t for t in yan if t!='kalca']
    if 'tibialis' in ad:ana=['kaval'];yan=[]
    if k!='karin':yan=c(yan,'karin',['duzkarin'])
    return ana,[t for t in yan if t not in ana]
def yanlar(ana,yan,kural=''):
    """boya listelerini sol ve sağ yana ayırır, kural veri.TARAF'tan -> (ana sol, ana sağ, yan sol, yan sağ)"""
    o=[list(ana),list(ana),list(yan),list(yan)]
    for r in kural.split():
        q,_,l=r.lstrip('+').partition(':');s=q=='R';l=l.split(',') if l else [k for k in ana+yan if k not in('karin','duzkarin','bel')]
        if r[0]=='+':o[2+s]+=l;continue
        assert set(l)<=set(ana+yan),(kural,ana,yan)
        for g in(0,2):o[g+(not s)]=[k for k in o[g+(not s)] if k not in l]
    return o
# ---------- dinlenme duruşu: kemik boyları body.py ile aynı ----------
def don(a,t):
    """a birim ekseni etrafında t radyan"""
    a=birim(np.asarray(a,float));K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def cevir(a,b):
    """a yönünü b yönüne götüren en kısa dönüş"""
    a,b=birim(np.asarray(a,float)),birim(np.asarray(b,float));c=np.cross(a,b);n=np.linalg.norm(c)
    if n<1e-7:return np.eye(3) if a@b>0 else don(np.cross(a,[1,0,0] if abs(a[0])<.9 else [0,1,0]),np.pi)
    return don(c,np.arctan2(n,a@b))
KAVRA={2:(62,160,225),3:(66,163,230),4:(70,166,232),5:(74,168,234)};GEVSEK={2:(14,34,46),3:(20,44,58),4:(25,50,64),5:(29,54,68)};DUZ={i:(-2,0,2) for i in(2,3,4,5)}
BAS={'kavra':[(.62,.5,.6),(.62,.78,-.06),(.25,.62,-.74)],'gevsek':[(.72,.34,.6),(.86,.36,.36),(.92,.36,.16)],'duz':[(.62,.05,.78),(.72,.0,.68),(.84,.0,.54)]}
def eller(P,g):
    """parmak kemiklerini döndürüp üç el biçimi üretir -> {ad: P}, el eksenleri"""
    jb=g['jb'];O={};EK={}
    for ad,A in(('kavra',KAVRA),('gevsek',GEVSEK),('duz',DUZ)):
        Q=P.copy()
        for q in 'LR':
            j=lambda n,e='head':np.array(jb(n+'.'+q,e));W=j('wrist');k=[j(f'finger{i}-1') for i in(2,3,4,5)];y=birim((k[1]+k[2])/2-W);r=k[0]-k[3];r=birim(r-y*(r@y));n=np.cross(r,y)*(-1 if q=='L' else 1)
            if q not in EK:EK[q]=dict(W=W,y=y,r=r,n=n,k=np.mean(k,0))
            M=np.stack([y,n,r],1)
            for i in(1,2,3,4,5):
                R=np.eye(3);T=np.zeros(3);yeni=[];sap=j(f'finger{i}-1')
                for s in(1,2,3):
                    b=f'finger{i}-{s}';h=j(b);u=birim(j(b,'tail')-h)
                    if i==1:hd=M@birim(np.array(BAS[ad][s-1]))
                    else:
                        a=np.radians(A[i][s-1]);yel=(3.5-i)*(.075 if ad=='duz' else .02);hd=M@birim(np.array([np.cos(a),np.sin(a),yel*np.cos(a)]))
                    R=cevir(u,hd);yh=sap+(h-sap) if s==1 else yeni[-1][3]
                    son=yh+R@(j(b,'tail')-h);yeni.append((b,h,R,son,yh))
                for b,h,R,son,yh in yeni:
                    l=g['ince'].get(b+'.'+q,[]);ix=np.array([a for a,_ in l]);w=np.array([a for _,a in l])
                    if len(ix):Q[ix]+=w[:,None]*((P[ix]-h)@R.T+yh-P[ix])
        O[ad]=Q
    return O,EK
def normal(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for i in range(3):np.add.at(n,T[:,i],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def sikla(P,T,ek,sinir,tur=4):
    """sinir(P, ek, a, b): kenarın en çok uzunluğu. Uzun kenarları eğriye uyan orta noktalarla böler; ek: aynı biçimde ara değeri alınacak diziler"""
    for _ in range(tur):
        N=normal(P,T);E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);E=np.unique(E,axis=0);L=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);E=E[L>sinir(P,ek,*E.T)]
        if not len(E):break
        a,b=E.T;d=P[b]-P[a];m=(P[a]+P[b])/2-((d*N[a]).sum(1)[:,None]*N[a]-(d*N[b]).sum(1)[:,None]*N[b])/8
        ix={(int(x),int(y)):len(P)+i for i,(x,y) in enumerate(E)};P=np.concatenate([P,m]);ek=[np.concatenate([e,(e[a]+e[b])/2]) for e in ek];Y=[]
        for t in T.tolist():
            k=[ix.get((min(t[i],t[(i+1)%3]),max(t[i],t[(i+1)%3]))) for i in range(3)];s=sum(x is not None for x in k)
            if s==0:Y.append(t)
            elif s==3:Y+=[[t[0],k[0],k[2]],[k[0],t[1],k[1]],[k[2],k[1],t[2]],k]
            else:
                while k[0] is None or (s==2 and k[1] is None):t=t[1:]+t[:1];k=k[1:]+k[:1]
                if s==1:Y+=[[t[0],k[0],t[2]],[k[0],t[1],t[2]]]
                else:Y+=[[k[0],t[1],k[1]],[t[0],k[0],k[1]],[t[0],k[1],t[2]]]
        T=np.array(Y)
    return P,T,ek
def harita(P,W):
    """anatomi.py'nin çıktısı, noktalarımıza eşlenmiş. Yüz değişse de geçerlidir; bedenin geri kalanı değişmişse yeniden pişirmek gerekir"""
    from scipy.spatial import cKDTree
    A=np.load(KY+'anatomi.npz');d,i=cKDTree(A['P']).query(P)
    if d[W[:,KI['kaf']]<.3].max()>.03:raise SystemExit('gövde değişmiş: önce anatomi.py ile kas haritasını yeniden pişir')
    return {k:A[k][i] for k in('S','U','d')}
INCE=1.12   # kas sınırlarının düzgün çıkması için gövdede kenar boyu (cm); el, ayak ve baş zaten sık
def ince(P,ek,a,b):
    w=ek[0][:,[KI[k] for k in('kaf','elL','elR','ftL','ftR','tpL','tpR')]].sum(1);L=INCE+(1.9-INCE)*np.clip(w[a]+w[b],0,1);k=ek[0][:,KI['kaf']];y=ek[-1];on=lambda i:(k[i]>.9)&(P[i,2]>6.5)&(P[i,1]<163.5)&(P[i,1]>146);L=np.where(on(a)&on(b),.5,L);return np.where((y[a,0]>.5)&(P[a,2]>10.9),.24,np.where(y[a,1]>.5,1.,L))
def pisir(anatomi=True):
    """-> P, N, T, W, S, eller, dinlenme eklemleri. Hepsi iskelet ölçüsünde, kollar hafif açık."""
    g=hazirla();P,W,jb=g['P'],g['W'],g['jb'];S=kaslar(P,W,jb);H,EK=eller(P,g);T=np.array([t for q in g['F'] for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])) if len(set(t))==3] )
    def govde(p):
        y=p[:,1];z=p[:,2]+1.2-2.4*np.clip((y-89)/43.4,0,1.3);return np.stack([p[:,0]*np.interp(y,[60,89,132,140,150],[.962,.962,.947,.97,1]),np.interp(y,[0,89,132.4,142.2,151.3,300],[0,89,135,143.6,152.2,300.9]),z],1)
    nk=lambda n:np.array(jb(n));bs=govde(nk('head')[None])[0];J={}
    K={k:govde for k in('pel','bel','gov','boy')};K['kaf']=lambda p:(p-nk('head'))+bs
    def eks(a,b,yeni,boy):
        u=birim(b-a);s=boy/np.linalg.norm(b-a)-1;return (lambda p:yeni+(p-a)+np.outer((p-a)@u,u)*s),yeni+u*boy
    for q in 'LR':
        s=1 if q=='L' else -1;n=lambda b,e='head':np.array(jb(b+'.'+q,e));J['sh'+q]=np.array([18.*s,135,0]);f,J['el'+q]=eks(n('upperarm01'),n('lowerarm01'),J['sh'+q],B.UA);K['ua1'+q]=K['ua2'+q]=f;K['kla'+q]=govde
        f,J['wr'+q]=eks(n('lowerarm01'),n('wrist'),J['el'+q],B.FA);K['fa1'+q]=K['fa2'+q]=f;w=n('wrist');K['el'+q]=lambda p,w=w,o=J['wr'+q]:(p-w)*.95+o
        J['hi'+q]=np.array([10.*s,89,0]);f,J['kn'+q]=eks(n('upperleg01'),n('lowerleg01'),J['hi'+q],B.TH);K['th1'+q]=K['th2'+q]=f;f,J['an'+q]=eks(n('lowerleg01'),n('foot'),J['kn'+q],B.SH);K['sh'+q]=f;a=n('foot')
        K['ft'+q]=K['tp'+q]=lambda p,a=a,o=J['an'+q]:(p-a)*.88+o;J['tp'+q]=(n('toe1-1')-a)*.88+J['an'+q];J['tp'+q][0]=J['an'+q][0]-.2*s;d=n('toe3-1')-a;d[1]=0;J['fv'+q]=birim(d)
        e=EK[q];J['ey'+q],J['er'+q],J['en'+q]=e['y'],e['r'],e['n'];J['ek'+q]=(e['k']-e['W'])*.95+J['wr'+q]
    J['kaf']=bs;J['boy']=govde(nk('neck01')[None])[0]
    def tasi(p):return sum(W[:,[KI[k]]]*K[k](p) for k in KEM)
    H={k:tasi(v) for k,v in H.items()};P=tasi(P)
    # don: kumaş gibi hafif dışarıda ve girintileri kapatarak durur
    di=KASLAR.index('don');kom=[set() for _ in P]
    for t in T:
        for i in range(3):kom[t[i]].add(t[(i+1)%3]);kom[t[(i+1)%3]].add(t[i])
    ix=np.where(S[:,di]>.3)[0];Q=P.copy()
    for _ in range(10):Y=Q.copy();Y[ix]=[Q[list(kom[i])].mean(0)*.6+Q[i]*.4 for i in ix];Q=Y
    N=normal(P,T);dis=((Q-P)*N).sum(1);k=np.clip((S[:,di]-.2)/1.2,0,1);kay=N*(np.clip(dis,0,3)*k+.4*k)[:,None];P=P+kay;H={a:b+kay for a,b in H.items()}
    ad=list(H);P,T,E=sikla(P,T,[W,S]+[H[a]-P for a in ad]+[g['yuz']],ince,5);W,S=E[:2];H={a:P+e for a,e in zip(ad,E[2:])};yuz=E[-1]
    if anatomi and os.path.exists(KY+'anatomi.npz'):
        k=np.arange(len(KASLAR))!=di;S=S.copy();S[:,k]=harita(P,W)['S'][:,k]/20.
        # Blender'daki model (blender/karakter.blend): kas kabartısı ve yüz
        d=np.load(KY+'model.npz')['P']-P;P=P+d;H={a:b+d for a,b in H.items()}
    # çukurluk: kas aralarını koyultmak için, komşuluk ortalamasının içeride mi dışarıda mı kaldığı
    from scipy.sparse import coo_matrix
    a=np.concatenate([T[:,0],T[:,1],T[:,2]]);b=np.concatenate([T[:,1],T[:,2],T[:,0]]);M=coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),shape=(len(P),)*2).tocsr();M.data[:]=1;M=M.multiply(1/np.asarray(M.sum(1))).tocsr();N=normal(P,T);C=np.zeros(len(P));Q=P
    for i in range(1,29):
        Q=M@Q
        if i in(6,28):C-=((Q-P)*N).sum(1)*(1.7 if i==6 else .5)
    C=np.where(C<0,-.62*np.tanh(-C/.62),C)
    for _ in range(2):C=M@C*.5+C*.5
    # kas boyası: kol kasları gövdeye taşmaz, sınırlar yumuşar, küçük lekeler gider
    kol=W[:,[KI[a+q] for q in 'LR' for a in('ua1','ua2','fa1','fa2','el')]].sum(1)/W.sum(1);k=np.arange(len(KASLAR))!=di;S=S.copy()
    for a in('biceps','triceps','onkol','ustkol'):i=KASLAR.index(a);S[:,i]=np.minimum(S[:,i],(kol-.35)*14)
    Y=S[:,k]
    for _ in range(6):Y=(Y+M@Y)/2
    S[:,k]=Y
    S=np.concatenate([S,np.clip(C,-1,1)[:,None]*6],1)
    return dict(P=P,N=normal(P,T),T=T,yuz=yuz,W=W/W.sum(1,keepdims=True),S=S,H=H,J=J,EK=EK)
def donek(J):
    """kemiklerin döndüğü eklemler, dinlenmede (27,3). Hareket dosyasında kemiğin yeri bu noktayla yazılır: iki kare arası düz geçilirken eklemler birbirinden kopmaz"""
    bel=np.array([0,109.16,0]);D={'pel':np.array([0,89,0.]),'bel':bel,'gov':bel,'boy':J['boy'],'kaf':J['kaf']}
    for q in 'LR':
        for k,j in(('kla','sh'),('ua1','sh'),('ua2','sh'),('fa1','el'),('fa2','el'),('el','wr'),('th1','hi'),('th2','hi'),('sh','kn'),('ft','an'),('tp','tp')):D[k+q]=J[j+q]
    return np.array([D[k] for k in KEM],float)
if __name__=='__main__':
    m=pisir();print(len(m['P']),len(m['T']),{k:v.round(1).tolist() for k,v in m['J'].items()});w=np.sort(m['W'],1)[:,::-1];print('dördüncüden sonrası',w[:,4:].sum(1).max(),(w[:,4:].sum(1)>.05).sum())
