"""Blender içinde çalışır: karakteri kurar ve karakter.blend olarak kaydeder. model.py çağırır.
Nesneler: Govde (kas kabartısı işlenmiş beden), Sac (bukleler), Iskelet (27 kemik). Eksenler Blender'ınki: Z yukarı, -Y ön, metre."""
import bpy,sys,math
import numpy as np
a=sys.argv[sys.argv.index('--')+1:];g=np.load(a[0]);P=g['P'].astype(float);T=g['T'];W=g['W'];U=g['U']/20.;D=g['d']/40.;KEM=[str(k) for k in g['KEM']];OB={str(k):i for i,k in enumerate(g['OBEK'])};yuz=g['yuz'];don=g['don'];n=len(P)
rs=np.random.RandomState(7);K={k:i for i,k in enumerate(KEM)};kaf=W[:,K['kaf']]
def normal(P):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);o=np.zeros_like(P)
    for i in range(3):np.add.at(o,T[:,i],f)
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9)
E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);der=np.bincount(E.ravel(),minlength=n).astype(float)
def ort(v,k=1):
    """komşu ortalaması, k tur"""
    for _ in range(k):o=np.zeros_like(v,float);np.add.at(o,E[:,0],v[E[:,1]]);np.add.at(o,E[:,1],v[E[:,0]]);v=o/(der if v.ndim==1 else der[:,None])
    return v
yum=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];N=normal(P)
# ---------- kas kabartısı ----------
SISKIN=dict(ustgogus=.3,altgogus=.5,onomuz=.42,yanomuz=.5,arkaomuz=.42,trapezust=.3,trapezorta=.22,trapezalt=.3,kanat=.42,teres=.4,kurek=.35,biceps=.5,brakiyal=.25,tricuzun=.45,tricyan=.5,tricic=.2,brakiyorad=.34,onkoldis=.25,onkolarka=.22,ecu=.2,onkolon=.25,fcu=.22,duzkarin=.25,yankarin=.18,disli=.3,bel=.55,kalca=.3,ortakalca=.2,tfl=.25,sartoryus=.12,rektus=.42,vastusdis=.42,vastusic=.6,ice=.2,grasilis=.15,semi=.35,bfemoris=.4,gasic=.5,gasdis=.42,soleus=.2,kavalon=.25,kavaldis=.15,fibularis=.18,boyunyan=.35)
r=np.zeros(n);en=U.max(1);oz=U.argmax(1)
for k,h in SISKIN.items():
    u=U[:,OB[k]];ic=u>0;gen=np.percentile(u[ic],96) if ic.any() else 1;r+=np.where(ic,h*(1-np.exp(-np.maximum(u,0)/(max(gen,.6)*.42))),0)   # her kas kendi sınırından karnına doğru yükselir
r-=np.where(en>0,.15*np.exp(-(en/.42)**2),0)   # iki kas arasındaki oluk
d2=ort(D,2);r+=np.clip(ort(d2,40)-d2,-.35,.35)*.45   # taranmış kasın kendi yüzeyi
# düz karın: orta çizgi ve kiriş kesitleri
kr=np.clip(U[:,OB['duzkarin']]/1.2,0,1)*(z>0)
for yy in(100.6,106.6,112.2):r-=.24*kr*np.exp(-((y-yy-.10*(x-3.5))/.55)**2)
r-=.26*np.exp(-(x/.55)**2)*yum(y,90,94)*(1-yum(y,114,117))*(z>4)
r-=.22*np.exp(-(x/.6)**2)*yum(y,96,100)*(1-yum(y,134,138))*(z<0)*(kaf<.1)   # omurga oluğu
uc=np.clip(kaf+sum(W[:,K[k+q]] for q in 'LR' for k in('el','ft','tp')),0,1);kum=yum(don,-.2,.8)
bos=(en<=0);dolu=r.copy();agr=(~bos).astype(float)   # kas sınırları arasındaki küçük boşluklar çukur kalmasın
for _ in range(14):a_,b_=ort(dolu*agr),ort(agr);dolu=np.where(bos,a_/np.maximum(b_,1e-6),r);agr=np.where(bos,np.minimum(1,b_),1)
kem=np.exp(-np.maximum(-en,0)/1.3);r=np.where(bos,dolu*kem,r)
r=1.45*ort(r,2)*(1-yum(uc,.05,.5))*(1-.55*kum);P=P+N*r[:,None]
# ---------- yüz rengi ----------
R=np.zeros((n,4))   # hedef renk (sRGB) ve karışma oranı
def sur(m,c,o=1.):
    m=np.clip(m,0,1)*o;t=R[:,3];y_=m+t*(1-m);R[:,:3]=np.where(y_[:,None]>1e-6,(np.array(c)*m[:,None]+R[:,:3]*(t*(1-m))[:,None])/np.maximum(y_,1e-6)[:,None],R[:,:3]);R[:,3]=y_
goz=yuz[:,0]>.5;kirp=yuz[:,1]>.5;yk=(kaf>.8)&~goz&~kirp
KIZIL=(.78,.42,.36);SAC=np.array((.155,.105,.08))
gc=np.array([P[goz&(P[:,0]>0)].mean(0)[0],155.9,0]);print('eye centre',gc)
sur(np.exp(-(((x-4.6)/1.8)**2+((y-152.6)/1.6)**2))*(z>7)*yk,KIZIL,.22);sur(np.exp(-((x/1.3)**2+((y-152.6)/1.2)**2))*(z>11.5)*yk,KIZIL,.25);sur(yum(x,7.2,8.2)*yk,KIZIL,.25)   # yanak, burun ucu, kulak
sur(yum(kaf,.5,1)*(~goz)*yum(z+(150-y)*.35,6.4,8.4)*(1-yum(y,149.6,151.6)),(.38,.30,.27),.16)   # tıraşlı sakal gölgesi
for q in 'LR':
    for kem,ce,rr in(('el',g['knuckle'+q],2.6),):sur(np.exp(-(((P-ce)**2).sum(1))/rr**2),KIZIL,.22)
    for c,rr,o in((g['elb'+q],2.6,.25),(g['kne'+q],4.,.18)):sur(np.exp(-(((P-c)**2).sum(1))/rr**2),KIZIL,o)
sur(np.exp(-((((x-g['meme'][0])**2+(y-g['meme'][1])**2)/1.05**2)**3))*(z>3)*(kaf<.1),(.56,.31,.26),.75)
sur(yum(yuz[:,2],.12,.4)*yk,(.66,.36,.33),.62);sur(yum(yuz[:,3],.12,.4)*yk,(.72,.40,.36),.62)
def cizgi(PL,u,v):
    """noktanın değişken kalınlıkta kırık çizgiye göre içeride kalma oranı"""
    o=np.zeros(len(u))
    for (ax,ay,aw),(bx,by,bw) in zip(PL,PL[1:]):t=np.clip(((u-ax)*(bx-ax)+(v-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);o=np.maximum(o,yum(-np.hypot(u-ax-t*(bx-ax),v-ay-t*(by-ay))+(aw+t*(bw-aw)),-.12,.12))
    return o
KAS=cizgi([(1.15,157.35,.40),(2.6,157.8,.50),(4.2,157.95,.42),(5.6,157.1,.16)],x,y)*(z>5)*yk;sur(KAS,SAC*1.15,.92);P+=N*(KAS*.11)[:,None]
if goz.any():
    for s in(1,-1):
        m=goz&(P[:,0]*s>0);c=(P[m].min(0)+P[m].max(0))/2;v=P[m]-c;aci=np.degrees(np.arccos(np.clip(v[:,2]/np.linalg.norm(v,axis=1),-1,1)));i=np.where(m)[0];t=np.tile([.86,.835,.81],(len(i),1));iris=1-yum(aci,24,27);hal=yum(aci,18,24)*iris;t=t*(1-iris[:,None])+np.array([.27,.16,.09])*iris[:,None];t=t*(1-.55*hal[:,None]);bb=1-yum(aci,9.5,12);t=t*(1-bb[:,None])+.02*bb[:,None];t=np.where(((np.abs(v[:,1]/1.4-.30)<.10)&(np.abs(v[:,0]/1.4+.12)<.10)&(v[:,2]>0))[:,None],.95,t);R[i,:3]=t;R[i,3]=1
R[kirp]=[*(SAC*1.1),.8]
# ---------- saç: kenarları kısa, üstü kıvırcık ----------
c=np.array([0,157.,2.6]);fi=np.degrees(np.arctan2(x,z-c[2]));alt=np.interp(fi,[0,22,42,56,66,76,84,92,106,118,135,180],[162.3,162.2,161.6,160.2,157.4,154.2,154.4,158.3,158.2,154,151.4,150.2]);ust=np.interp(fi,[0,40,70,95,130,180],[162.2,161.6,160.9,160.4,159.6,158.8])
kulak=(x>7.35)&(z>-1.5)&(z<5)&(y<159);sac=yum(y-alt,-.15,.5)*yk*~kulak;tepe=yum(y-ust,-.9,.9)*sac
sur(sac*(.55+.45*yum(y-alt,.4,3.2)),SAC,.96);P+=N*(sac*.16+tepe*.75)[:,None]
Nk=normal(P);aday=np.where((y>ust-.35)&(sac>.7)&yk)[0]
kok=[];rs.shuffle(aday)
for i in aday:
    if all(np.linalg.norm(P[i]-P[j])>1.0 for j in kok):kok.append(i)
HP=[];HT=[];HR=[];nk=0;HAL=10;YAN=4
for i in kok:
    p,nn=P[i],Nk[i];f=np.degrees(np.arctan2(abs(p[0]),p[2]-c[2]));on=1-yum(f,25,80)
    ak=np.array([p[0]*.10,-.25,1.])*on+np.array([p[0]*.22,-.55,-.35])*(1-on)+rs.normal(0,.35,3);ak-=nn*(ak@nn);ak/=np.linalg.norm(ak)+1e-9;L=rs.uniform(2.6,3.6)*(1+.2*on);yon=rs.choice([-1,1]);faz=rs.uniform(0,6.28);tur=rs.uniform(.9,1.35);rad=rs.uniform(.42,.58);kal=rs.uniform(.46,.60);renk=SAC*rs.uniform(.8,1.35)
    t=np.linspace(0,1,HAL);yol=[p-nn*.45];
    for q in t[1:]:u=nn*(1-1.05*q)+ak*(.35+1.05*q)+np.array([0,-.35*q,0]);yol.append(yol[-1]+u/np.linalg.norm(u)*L/(HAL-1))
    yol=np.array(yol);tan=np.gradient(yol,axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True);e1=np.cross(tan,ak+nn*.3);e1/=np.linalg.norm(e1,axis=1,keepdims=True)+1e-9;e2=np.cross(tan,e1);an=faz+yon*t*tur*6.283;mer=yol+(e1*np.cos(an)[:,None]+e2*np.sin(an)[:,None])*(rad*yum(t,0,.3))[:,None]
    tn=np.gradient(mer,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True)+1e-9;b1=np.cross(tn,e2);b1/=np.linalg.norm(b1,axis=1,keepdims=True)+1e-9;b2=np.cross(tn,b1);kk=kal*(1-.55*t**3)
    for h in range(HAL):
        for s in range(YAN):w=s/YAN*6.283;HP.append(mer[h]+(b1[h]*math.cos(w)+b2[h]*math.sin(w))*kk[h]);HR.append([*(renk*(.55+.75*t[h])),1])
    for h in range(HAL-1):
        for s in range(YAN):q=nk+h*YAN+s;q2=nk+h*YAN+(s+1)%YAN;HT+=[[q,q2,q+YAN],[q2,q2+YAN,q+YAN]]
    o=nk+(HAL-1)*YAN;HT+=[[o,o+1,o+2],[o,o+2,o+3]];nk+=HAL*YAN
HP,HT,HR=np.array(HP),np.array(HT),np.array(HR);print('curls',len(kok),'hair points',len(HP),'total',n+len(HP))
# ---------- Blender sahnesi ----------
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';kol=bpy.data.collections.new('COL_Karakter');sc.collection.children.link(kol)
bl=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],1)/100
def malzeme(ad,kaba):
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=kaba;v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Renk';t.links.new(v.outputs['Color'],b.inputs['Base Color']);return m
def ag(ad,P,T,R,W,mal):
    me=bpy.data.meshes.new(ad);me.from_pydata(bl(P).tolist(),[],T.tolist());me.update();o=bpy.data.objects.new(ad,me);kol.objects.link(o);me.shade_smooth();me.materials.append(mal)
    b=me.color_attributes.new('Boya','FLOAT_COLOR','POINT');b.data.foreach_set('color',R.astype('f4').ravel())   # uygulamaya giden: hedef renk + oran
    ten=np.array([.60,.415,.31]);r=ten*(1-R[:,3:])+(R[:,:3]**2)*R[:,3:]
    if ad=='Govde':r=np.where(don[:,None]>0,.014,r)
    v=me.color_attributes.new('Renk','FLOAT_COLOR','POINT');v.data.foreach_set('color',np.c_[r,np.ones(len(r))].astype('f4').ravel())
    for k,b_ in enumerate(KEM):
        i=np.where(W[:,k]>.002)[0]
        if len(i):
            vg=o.vertex_groups.new(name=b_)
            for j in i.tolist():vg.add([j],float(W[j,k]),'REPLACE')
    return o
W=W.copy();np.put_along_axis(W,np.argsort(-W,1)[:,4:],0,1);W/=W.sum(1,keepdims=True)   # uygulama gibi en çok 4 kemik
HW=np.zeros((len(HP),len(KEM)));HW[:,K['kaf']]=1;go=ag('Govde',P,T,R,W,malzeme('Ten',.55));sa=ag('Sac',HP,HT,HR,HW,malzeme('Sac',.45))
ar=bpy.data.armatures.new('Iskelet');io=bpy.data.objects.new('Iskelet',ar);kol.objects.link(io);bpy.context.view_layer.objects.active=io;bpy.ops.object.mode_set(mode='EDIT');BAS,SON,UST=g['bas'],g['son'],[str(u) for u in g['ust']]
for i,k in enumerate(KEM):b=ar.edit_bones.new(k);b.head,b.tail=bl(BAS[i:i+1])[0],bl(SON[i:i+1])[0]
for i,k in enumerate(KEM):
    if UST[i]:ar.edit_bones[k].parent=ar.edit_bones[UST[i]]
bpy.ops.object.mode_set(mode='OBJECT')
for o in(go,sa):m=o.modifiers.new('Iskelet','ARMATURE');m.object=io;m.use_deform_preserve_volume=True;o.parent=io
# omuz çevresi uygulamadaki gibi: kol ağırlığı arttıkça düz karışıma geçer
g_,k_=(W[:,[K[k+q] if k!='gov' else K['gov'] for k in L_ for q in(('L','R') if k!='gov' else 'L')]].sum(1) for L_ in(('gov','kla'),('ua1','ua2')));t=np.clip(g_*k_/.14,0,1);om=.9*t*t*(3-2*t);vg=go.vertex_groups.new(name='omuz')
for j in np.where(om>.002)[0].tolist():vg.add([j],float(om[j]),'REPLACE')
m=go.modifiers.new('Omuz','ARMATURE');m.object=io;m.use_multi_modifier=True;m.vertex_group='omuz'
for sp in(sp for sc in bpy.data.screens for ar in sc.areas for sp in ar.spaces if sp.type=='FILE_BROWSER' and sp.params):sp.params.directory=b'x'*200;sp.params.directory=b'//'   # kişisel klasör yolu dosyada kalmasın: önce üstüne yazılır
bpy.ops.wm.save_as_mainfile(filepath=a[1],compress=True)
