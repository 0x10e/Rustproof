"""Gerçek kas sınırlarını ve kabartısını gövdeye pişirir: python anatomi.py BodyParts3D_3.0_obj_99.zip parts_list.txt [blender yolu]
Kaynak: BodyParts3D 3.0, (c) The Database Center for Life Science, CC BY 4.0 (dbarchive.biosciencedbc.jp/en/bodyparts3d).
Mankenin derisi önce o modelin derisine oturtulur, sonra her noktadan içeri ışın gönderilip altındaki ilk kas bulunur.
Çıktı kaynak/anatomi.npz: ince bölgelere işaretli uzaklık ve kas kabartısı. Yalnızca gövde ölçüsü değişince yeniden gerekir; paket depoda durmaz."""
import sys,os
if 'bpy' in sys.modules:   # Blender içinde: ışın atma
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    a=sys.argv[sys.argv.index('--')+1:];d=np.load(a[0]);L=d['L'];K=14;t=BVHTree.FromPolygons(d['V'].tolist(),d['F'].tolist(),all_triangles=True);O,N=d['O'],d['N'];lb=-np.ones((len(O),K),np.int16);ds=np.full((len(O),K),99.,np.float32)
    for i,(o,n) in enumerate(zip(O.tolist(),N.tolist())):
        o=Vector(o);n=Vector(n);s=0.
        for k in range(K):
            h=t.ray_cast(o+n*s,n,7.-s)
            if h[0] is None:break
            s+=h[3];lb[i,k]=L[h[2]];ds[i,k]=s;s+=.004
    np.savez(a[1],lb=lb,ds=ds);sys.exit()
import re,zipfile,subprocess,tempfile
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
import govde as G
b_=G.birim
def paket(zp,liste):
    """sağ yarının parçaları -> {FMA no: (ad, nokta, üçgen)}; eksenler X dışa (sağ kol artı), Y yukarı, Z öne, cm"""
    ad=dict(l.rstrip('\n').split('\t')[:2] for l in open(liste,encoding='utf8') if '\t' in l);z=zipfile.ZipFile(zp);D={}
    for i in z.namelist():
        k=i.split('/')[-1][:-4];a=ad.get(k,'')
        if i[-4:]!='.obj' or not re.search(r'\bright\b|sacrum|sternum|manubrium|xiphoid|vertebra|coccyx|cartilage|^skin$|hyoid|mandible',a) or re.search(r'brain|eye|platysma|retinaculum|iliotibial|calcaneal tendon|larynx|vein|artery|lung|bronch|nerve|gland|ureter|kidney|\bduct\b|orbic|gyrus|testis|epididymis|nasal|transversus abd|internal oblique|pyramidalis|serratus posterior',a):continue
        V=[];F=[]
        for l in z.read(i).decode('latin1').splitlines():
            if l[:2]=='v ':V.append(l.split()[1:4])
            elif l[:2]=='f ':F.append([int(q.split('/')[0])-1 for q in l.split()[1:4]])
        if F:V=np.array(V,float)/10;D[k]=(a,np.stack([-V[:,0],V[:,2],-V[:,1]],1),np.array(F))
    return D
def kure(p):s=np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p**2).sum(1),rcond=None)[0];return s[:3]
def eklem(D):
    """kemiklerden eklem yerleri"""
    g=lambda k:D['FMA%d'%k][1];alt=lambda v,h:v[v[:,1]<v[:,1].min()+h].mean(0);J={};h=g(23130);J['sh']=kure(h[(h[:,1]>h[:,1].max()-4.2)&(h[:,0]<h[:,0].min()+3.6)]);J['el']=alt(h,2.2);J['wr']=alt(g(23464),1.6)*.6+alt(g(23467),1.4)*.4
    f=g(24474);J['hi']=kure(f[(f[:,1]>f[:,1].max()-5.5)&(f[:,0]<f[:,0].min()+3.8)]);J['kn']=alt(f,3.2);t=g(24482);J['an']=t[t[:,1]>t[:,1].max()-1.6].mean(0);return J
def komsu(T,n):
    a=np.concatenate([T[:,0],T[:,1],T[:,2]]);b=np.concatenate([T[:,1],T[:,2],T[:,0]]);M=coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr();M.data[:]=1;return M.multiply(1/np.asarray(M.sum(1))).tocsr()
def cerceve(y,z):y=b_(y);z=b_(z-y*(z@y));return np.stack([np.cross(y,z),y,z],1)
def ilk(P,W,J0,J):
    """dinlenme duruşumuz -> onların duruşu: gövde yükseklik işaretleriyle, uzuvlar kemik eksenleriyle. İki yan da sağa düşer."""
    x=np.abs(P[:,0]);p=np.stack([x,P[:,1],P[:,2]],1);sol=P[:,0]>=0;w=lambda *k:sum(np.where(sol,W[:,G.KI[a+'L']],W[:,G.KI[a+'R']]) for a in k)
    y=p[:,1];Y=np.interp(y,[-20,66,78.6,89,99.5,104,119,126,135,138,144.5,166.2],[-27,59,71.5,82,95.5,101,117,123,132.6,135.5,142.5,164.2])   # kalça kıvrımı, kalça eklemi, leğen, bel çukuru, göğüs altı, meme, omuz, köprücük, çene, tepe
    f1=np.interp(y,[66,82,90,98,106,114,122,130,134,138,142,146,150,158,166],[7,8.7,12.2,12.6,11.4,11.4,11.9,11.6,9.8,6.2,6.3,11.9,12.8,12.2,8]);b1=np.interp(y,[66,78,82,86,90,94,98,102,106,110,114,118,122,130,134,138,142,146,150,154,158,166],[-1,-1.2,-4.8,-7,-8,-7.4,-6.2,-4.8,-5.2,-6.3,-7.4,-8,-8.6,-8.8,-8.3,-7.1,-5.1,-4.5,-4.5,-6.1,-6.9,-5])
    f2=np.interp(Y,[60,70,78,82,90,98,106,110,118,122,126,130,134,138,142,146,150,158,164],[16,17.5,18.7,17.9,21.1,21.4,22.2,22.6,21.7,22.1,21.2,19.3,16.5,14.3,17.6,19.2,21.1,18.6,14]);b2=np.interp(Y,[60,70,74,78,82,86,90,94,98,102,106,110,114,118,122,126,130,134,138,142,146,150,154,158,164],[1.5,1.4,-1.8,-3.4,-4.1,-3.7,-1.2,.1,.6,.8,.5,-.7,-1.7,-2.4,-2.9,-2.7,-2.1,-1.7,-.1,2.6,3.5,1.7,-.5,-.4,3])
    gv=np.stack([x*np.interp(y,[80,90,100,110,122,140],[.93,.96,1.02,1.08,.93,.95]),Y,b2+(p[:,2]-b1)/(f1-b1)*(f2-b2)],1)
    def uz(a,b,za,zb,s,bur=(0.,0.)):
        A=J0[a+'L'];d=J0[b+'L']-A;L=np.linalg.norm(d);l=(p-A)@cerceve(d,za);g=bur[0]+(bur[1]-bur[0])*np.clip(l[:,1]/L,0,1);c,q=np.cos(g),np.sin(g);l=np.stack([l[:,0]*c-l[:,2]*q,l[:,1],l[:,0]*q+l[:,2]*c],1);return J[a]+(l*[s,np.linalg.norm(J[b]-J[a])/L,s])@cerceve(J[b]-J[a],zb).T
    Z=np.array([0,0,1.]);fo=J0['wrL']-J0['elL'];h=np.cross(b_(J0['elL']-J0['shL']),b_(fo));h=-h if h[0]<0 else h;on=np.cross(h,b_(fo));e=J0['erL']@cerceve(fo,on);DZ,BI=np.radians([23,14])
    # ön kol: bizde avuç içe, onlarda öne bakar; burulma dirsekten bileğe yayılır
    o=((gv,None),(uz('sh','el',fo,Z,.92),('ua1','ua2')),(uz('el','wr',on,np.cross([1.,0,0],J['wr']-J['el']),.95,(0,-np.arctan2(e[2],e[0]))),('fa1','fa2','el')),(uz('hi','kn',Z,Z,.9,(0,DZ)),('th1','th2')),(uz('kn','an',Z,Z,.95,(DZ,BI)),('sh','ft','tp')))   # diz kapağı bizde 10 derece içe, onlarda 13 derece dışa bakar; ayakta fark 14
    q=np.zeros_like(P);t=np.zeros(len(P))
    for d,k in o:c=w(*k) if k else 1-w('ua1','ua2','fa1','fa2','el','th1','th2','sh','ft','tp');q+=c[:,None]*d;t+=c
    return q/t[:,None]
def hizala(P,T,W,q,deri):
    """noktaları komşuluğu bozmadan derinin üstüne kaydırır"""
    s,F=deri;ns=G.normal(s,F);tr=cKDTree(s);M=komsu(T,len(q));guv=np.clip(1-1.5*(sum(W[:,G.KI[a+b]] for a in('el','ft','tp') for b in 'LR')+W[:,G.KI['kaf']]),0,1);r=np.arange(len(q));sag=P[:,:1]<0
    for tur in(96,96,80,64,64,48,48,32,32,24,19,16,13,10):
        N=G.normal(q,T);N=np.where(sag,-N,N);d,j=tr.query(q,k=12);c=d+np.where((ns[j]*N[:,None]).sum(2)<.35,30,0);j=j[r,c.argmin(1)];iyi=c.min(1)<6;v=((s[j]-q)*ns[j]).sum(1)[:,None]*ns[j];g=(guv*iyi)[:,None];a,b=v*g,g+1e-3
        for _ in range(tur):a=M@a;b=M@b
        q=q+a/b*guv[:,None]
    e=np.abs(v[(guv>.9)&iyi]).max(1);print('deriye uzaklık: ortalama %.2f cm, %%95 %.2f cm'%(e.mean(),np.percentile(e,95)));return q
# kabartı için kas öbekleri: ad -> FMA numaraları
OBEK=dict(ustgogus=[34690],altgogus=[79979,45874],onomuz=[34680],yanomuz=[34682],arkaomuz=[34684],trapezust=[33586],trapezorta=[33584],trapezalt=[33581],romboid=[13381,13383],kanat=[13358],teres=[32551],kurek=[32547,32553,32544],
 biceps=[37684,37686],brakiyal=[37668,37665],tricuzun=[37699],tricyan=[37697],tricic=[37695,37705],brakiyorad=[38486],onkoldis=[38495,38498],onkolarka=[38501,38504],ecu=['BP45','BP47'],onkolon=[38460,38463,38560,38562],fcu=[38617,38619],onkolderin=[38638,38640,38479,38482,38516,38519,38522,38525,38513,38454],
 duzkarin=[13377],yankarin=[13336],disli=[13398],bel=[22740,22742,22751,22779,22878,22872,22348],kalca=[22328],ortakalca=[22330,22332],tfl=[22425],sartoryus=[22354],rektus=[38928],vastusdis=[38930],vastusic=[38932,38934],ice=[22452,22456,22459,43886,22450],grasilis=[43883],
 semi=[22358,22448],bfemoris=[45888,45891],gasic=[45957],gasdis=[45960],soleus=[22558,22560],kavalon=[22544,22546],kavaldis=[22548,22550],fibularis=[22552,22554],bacakderin=[65016,65014,65018,22591],boyunyan=[13408],boyunarka=[22728,22726,32540,22876,22754,13390,13388,13392],kaslararasi=[13375,13412])
IX={k:i for i,k in enumerate(OBEK)}
BOLGE=dict(gogus='ustgogus altgogus',sirt='kanat teres trapezorta trapezalt romboid kurek',omuz='onomuz yanomuz arkaomuz',trapez='trapezust trapezorta',biceps='biceps',triceps='tricuzun tricyan tricic',onkol='brakiyorad onkoldis onkolarka ecu onkolon fcu onkolderin',karin='duzkarin yankarin',bel='bel',kalca='kalca',onbacak='rektus vastusdis vastusic',
 arkabacak='semi bfemoris',icbacak='ice grasilis',baldir='gasic gasdis soleus',boyun='boyunyan boyunarka',ustgogus='ustgogus',altgogus='altgogus',onomuz='onomuz',yanomuz='yanomuz',arkaomuz='arkaomuz',kanat='kanat teres',ortasirt='trapezorta trapezalt romboid',yankarin='yankarin',duzkarin='duzkarin',kaval='kavalon kavaldis',ortakalca='ortakalca tfl',ustkol='brakiyal',kurek='kurek',disli='disli',rektus='rektus')
def esle(D,q,N,P,blender):
    """her nokta için altındaki kas öbeği (yoksa -1) ve derinliği"""
    V=[];F=[];L=[];no=[];n=0
    for k,(a,v,f) in D.items():
        if a=='skin' or v[:,1].min()>150:continue
        V.append(v);F.append(f+n);L.append(np.full(len(f),len(no)));no.append(k.replace('FMA',''));n+=len(v)
    y=tempfile.mkdtemp();np.savez(y+'/g.npz',V=np.concatenate(V),F=np.concatenate(F),L=np.concatenate(L),O=q+N,N=-N);subprocess.run([blender,'-b','--factory-startup','--python',os.path.abspath(__file__),'--',y+'/g.npz',y+'/c.npz'],stdout=subprocess.DEVNULL);z=np.load(y+'/c.npz');lb,ds=z['lb'],z['ds']-1
    kas=np.full(len(no)+1,-1);[kas.__setitem__(no.index(str(i)),IX[a]) for a,l in OBEK.items() for i in l if str(i) in no];g=np.where(lb>=0,kas[lb],-1);var=lb>=0
    def ara(*k):
        """verilen öbeklerin ilk derinliği"""
        return np.where(np.isin(g,[IX[a] for a in k])&var,ds,99.).min(1)
    son=np.where(var[:,0],g[:,0],-1);d=np.where(var[:,0],ds[:,0],3.)
    def ata(m,k,dd):son[m]=IX[k];d[m]=dd[m]
    x,h=np.abs(P[:,0]),P[:,1]
    # zar olan yerler: yan karnın düz karın önündeki kılıfı, kanat kasının bel zarı
    r=ara('duzkarin');ata((son==IX['yankarin'])&(r-d<1.6),'duzkarin',r)
    r=ara('bel');ata(np.isin(son,[IX['kanat'],IX['trapezalt']])&(r-d<2)&(h<115)&(x<np.interp(h,[97,100,106,113,115],[8.5,7.6,5.8,2.6,1.2])),'bel',r)
    son[(son!=IX['duzkarin'])&(x>.3)&(x<1.7)&(h>90)&(h<116)&(P[:,2]>4)]=IX['duzkarin'];son[(x<.3)&(son==IX['duzkarin'])]=-1
    # kasıkta sınır düz iner: önde orta üçgen boş, altı iç bacak
    on=(P[:,2]>-2)&(h>70)&(h<92);uc=x<.6+(h-80)*.95;son[on&uc&np.isin(son,[IX[k] for k in('ice','grasilis','sartoryus')])]=-1;son[on&~uc&(x<4.5)&(h<82)&(son==-1)]=IX['ice']
    son[(son==IX['grasilis'])&(h<56)]=-1   # iç dizdeki kirişler
    son[np.isin(son,[IX[k] for k in('rektus','vastusic','vastusdis')])&(h<50)&(h>40)]=-1   # diz kapağı kirişi kas değil
    return son,np.clip(d,-.5,3)
def ada(m,T,en=60):
    """küçük kopuk parçaları at, küçük delikleri doldur"""
    from scipy.sparse.csgraph import connected_components
    m=m.copy()
    for v in(True,False):
        k=np.where(m==v)[0];y=np.full(len(m),-1);y[k]=range(len(k));E=np.concatenate([T[:,[0,1]],T[:,[1,2]]]);E=y[E];E=E[(E>=0).all(1)];_,c=connected_components(coo_matrix((np.ones(len(E)),E.T),shape=(len(k),)*2),False);b=np.bincount(c);m[k[b[c]<en]]=not v
    return m
def uzaklik(P,T,m,M,Pi,tur=3):
    """m: sık ağda 0/1 -> asıl noktalarda (P) yumuşatılmış sınıra işaretli uzaklık"""
    m=ada(m,T).astype(float)
    for _ in range(tur):m=.5*m+.5*(M@m)
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);a,b=m[E[:,0]]-.5,m[E[:,1]]-.5;k=a*b<0
    if not k.any():return np.full(len(P),-6.)
    u=(a[k]/(a[k]-b[k]))[:,None];S=Pi[E[k,0]]*(1-u)+Pi[E[k,1]]*u;d,_=cKDTree(S).query(P,distance_upper_bound=9);return np.clip(np.where(m[:len(P)]>.5,d,-d),-6,6)
def pisir(zp,liste,blender):
    D=paket(zp,liste);m=G.pisir(False);P,T,W=m['P'],m['T'],m['W'];n=len(P);q=hizala(P,T,W,ilk(P,W,m['J'],eklem(D)),next(v[1:] for v in D.values() if v[0]=='skin'))
    N=G.normal(q,T);N=np.where(P[:,:1]<0,-N,N);M=komsu(T,n)
    for _ in range(6):N=M@N
    # her kenarın ortasına da nokta: sınırlar daha düzgün çıkar
    E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);E,ters=np.unique(E,axis=0,return_inverse=True);k=n+ters.reshape(3,-1).T;or_=lambda a:np.concatenate([a,(a[E[:,0]]+a[E[:,1]])/2]);T2=np.concatenate([np.c_[T[:,0],k[:,0],k[:,2]],np.c_[k[:,0],T[:,1],k[:,1]],np.c_[k[:,2],k[:,1],T[:,2]],k]);Pi=or_(P);Ni=b_(or_(N))
    g,d=esle(D,or_(q),Ni,Pi,blender);M2=komsu(T2,len(Pi));uc=or_((sum(W[:,G.KI[a+b]] for a in('el','ft','tp') for b in 'LR')+W[:,G.KI['kaf']])[:,None])[:,0];g[uc>.6]=-1
    U={a:uzaklik(P,T2,g==i,M2,Pi) for a,i in IX.items()}
    S=np.full((n,len(G.KASLAR)),-6.)
    for i,k in enumerate(G.KASLAR):
        if k in BOLGE:S[:,i]=uzaklik(P,T2,np.isin(g,[IX[a] for a in BOLGE[k].split()]),M2,Pi,12 if k in('kalca','ortakalca','onbacak','arkabacak','icbacak') else 3)   # kalçada parmak parmak ayrılan sınırlar yuvarlanır
    return dict(P=P,S=S,U=np.stack([U[a] for a in OBEK],1),d=d[:n],g=g[:n],M=M,W=W)
if __name__=='__main__':
    o=pisir(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'blender');M=o.pop('M');np.savez_compressed(os.environ.get('ANATOMI') or G.KY+'anatomi.npz',P=o['P'].astype('f4'),S=np.round(o['S']*20).astype('i1'),U=np.round(o['U']*20).astype('i1'),d=np.round(o['d']*40).astype('i1'),g=o['g'].astype('i1'))
