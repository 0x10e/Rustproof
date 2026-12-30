"""Blender içinde çalışır: uygulamanın oynattığı hareketleri karakter.blend'e canlandırma olarak yazar, her hareket ayrı sahne. model.py canlandir çağırır.
Kemik anahtarları, eller, çalışan kas ve ekipman doğrudan uygulamanın govde/sekil/hareket.bin dosyalarından gelir; burada görülen, telefonda görülenle aynıdır."""
import bpy,sys,json
import numpy as np
from mathutils import Matrix,Quaternion,Vector
a=sys.argv[sys.argv.index('--')+1:];AS,ADLAR,CIK=a[0],a[1].split(';'),a[2]
FPS=30;C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))   # uygulamanın eksenleri (Y yukarı) -> Blender (Z yukarı)
oku=lambda f:open(f'{AS}/{f}.bin','rb').read()
AD=[x['a'] for x in json.load(open(AS+'/hareketler.json',encoding='utf8'))]
# ---------- deri ----------
g=oku('govde');n,nt,nk,ne,nb=np.frombuffer(g,'<i4',5);p=20
def al(t,k):
    global p
    v=np.frombuffer(g,t,k,p);p+=v.nbytes;return v
DON=al('<i2',nb*3).reshape(-1,3)/100.;KON=[al('<i2',n*3).reshape(-1,3)/100.];ek=[al('<i2',ne*3).reshape(-1,3)/100. for _ in range(2)];el=al('<u2',ne);al('<u2',nt*3);KB=al('u1',n*4).reshape(-1,4);KW=al('u1',n*4).reshape(-1,4)/255.;KU=al('i1',n*nk).reshape(-1,nk)/20.
for e in ek:q=KON[0].copy();q[el]=e;KON.append(q)
# ---------- hareketler ----------
h=oku('hareket');sayi=np.frombuffer(h,'<i4',1)[0];BAS=np.frombuffer(h,'<i4',sayi+1,4);H=np.frombuffer(h,'<i2',-1,4+(sayi+1)*4)
def kanal(p,k,n):return np.cumsum(H[p:p+k*n].reshape(k,n).astype(int),1).T.astype(float),p+k*n
def hareket(i):
    p=BAS[i];b=H[p:p+18].astype(int);p+=18+3*b[10];K=[];P=[]
    for _ in range(nb):c,p=kanal(p,7,b[0]);K.append(c)
    for _ in range(b[11]):t,m,k,x,y=H[p:p+5].astype(int);c,p=kanal(p+5,(6,7,10)[t],k);P.append((t,m,x/50.,y/50.,x,c))
    assert p==BAS[i+1];return b,K,P
s=oku('sekil');SEK=[];p=4
for _ in range(np.frombuffer(s,'<i4',1)[0]):
    v,t=np.frombuffer(s,'<i4',2,p);p+=8;x=np.frombuffer(s,'<i2',v*3,p).reshape(-1,3)/50.;p+=v*6;f=np.frombuffer(s,'<u2',t*3,p).reshape(-1,3);p+=t*6+v*3;p+=-p%4;SEK.append((x,f))
yum=lambda t:2*t*t if t<.5 else 1-2*(1-t)**2
def evre(tur,sure,ms):
    """uygulamadaki phase(): kaldır, tut, daha yavaş dön, bekle"""
    if tur==2:return 0.
    if tur==1:return ms%sure/sure
    git,tut,don,bek=(1600,2600,1300,600) if tur==3 else (1150,250,1350,400);t=ms%(git+tut+don+bek)
    return yum(t/git) if t<git else 1. if t<git+tut else 1-yum((t-git-tut)/don) if t<git+tut+don else 0.
def ornek(c,t):
    if len(c)<2:return c[0]
    f=min(t*(len(c)-1),len(c)-1.0001);i=int(f);return c[i]*(1-f+i)+c[i+1]*(f-i)
def donus(v):
    q=Quaternion(v[:4]).normalized().to_matrix();return (C@q@C.transposed()).to_4x4()
def matris(v):m=donus(v);m.translation=C@Vector(v[4:7]/5000.);return m
def kemik(k,t,K):m=matris(ornek(K[k],t));m.translation-=m.to_3x3()@(C@Vector(DON[k]/100.));return m
RENK=[(.16,.165,.175),(.028,.029,.032),(.075,.077,.083),(.05,.05,.055),(.55,.55,.55),(.42,.43,.45),(.055,.057,.063)]   # uygulamanın açık teması
def malzeme(m):
    ad=f'Ekipman {m}'
    if ad in bpy.data.materials:return bpy.data.materials[ad]
    o=bpy.data.materials.new(ad);o.use_nodes=True;b=o.node_tree.nodes['Principled BSDF'];r=(*RENK[min(m,6)],1);b.inputs['Base Color'].default_value=r;o.diffuse_color=r;b.inputs['Roughness'].default_value=.5;b.inputs['Metallic'].default_value=float(m==0);return o
def ag(ad,P,F,mal):
    me=bpy.data.meshes.new(ad);me.from_pydata([C@Vector(v)/100 for v in P],[],[list(map(int,f)) for f in F]);me.shade_smooth();me.materials.append(mal);return me
def cubuk(r0,r1):
    A=[(np.cos(w),np.sin(w)) for w in np.linspace(0,2*np.pi,20,endpoint=False)];P=[(x*r,y,z*r) for y,r in((0,r0),(1,r1)) for x,z in A];return P,[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)]+[tuple(range(19,-1,-1)),tuple(range(20,40))]
def kutu(b):x,y,z=b;return [(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def anahtarla(o,ad,yol,kare,D):
    """bütün kareler bir kerede: o'nun yol kanallarına D[kare, bileşen]"""
    kan=o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot,ensure=True)
    for j in range(D.shape[1]):
        f=kan.fcurves.new(yol,index=j,group_name=ad);f.keyframe_points.add(len(kare));f.keyframe_points.foreach_set('co',np.stack([kare,D[:,j]],1).ravel());f.keyframe_points.foreach_set('interpolation',[1]*len(kare));f.update()
def eylem(o,ad):
    e=bpy.data.actions.new(ad);e.use_fake_user=True;e.layers.new('Katman').strips.new(type='KEYFRAME');yv=e.slots.new('OBJECT',o.name);d=o.animation_data_create();d.action=e;d.action_slot=yv;return e
G0,I0=(bpy.data.objects[k] for k in('Govde','Iskelet'));KEM=[b.name for b in I0.data.bones];SIRA=[k.strip() for k in a[3].split(',')];AGLAR={};L={b.name:b.matrix_local.copy() for b in I0.data.bones};UST={b.name:b.parent.name if b.parent else None for b in I0.data.bones}
def deri(sol,sag,ad,bit):
    """ellerin biçimine göre gövde ağı ve çalışan kas malzemesi"""
    if (sol,sag) not in AGLAR:
        me=G0.data.copy();me.name=f'Govde {sol}{sag}';m=len(me.vertices);P=KON[sol][:m].copy();R=KON[sag][:m];s_=P[:,0]<0;P[s_]=R[s_];me.vertices.foreach_set('co',(np.stack([P[:,0],-P[:,2],P[:,1]],1)/100).astype('f4').ravel());me.update();AGLAR[sol,sag]=me
    me=AGLAR[sol,sag];m=len(me.vertices);v=me.attributes.new('kas '+ad,'FLOAT','POINT');v.data.foreach_set('value',np.clip(np.max([np.minimum(KU[:m,k],99 if bit[0]==bit[1] else y*KON[0][:m,0]) for q,y in((0,1),(1,-1)) for k in range(nk-1) if bit[q]>>k&1]or[np.full(m,-9.)],0)*4+.5,0,1).astype('f4'))
    t=bpy.data.materials['Ten'].copy();t.name='Ten '+ad;d=t.node_tree;b=d.nodes['Principled BSDF'];y=b.inputs['Base Color'].links[0].from_socket;k=d.nodes.new('ShaderNodeAttribute');k.attribute_name='kas '+ad;x=d.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[7].default_value=(.62,.02,.018,1);d.links.new(k.outputs['Fac'],x.inputs[0]);d.links.new(y,x.inputs[6]);d.links.new(x.outputs[2],b.inputs['Base Color']);return me,t
def kur(ad):
    i=AD.index(ad);b,K,P=hareket(i);tur,sure=b[1],b[2];sc=bpy.data.scenes.new(ad);sc.render.fps=FPS;dev=sure if tur==1 else 6100 if tur==3 else 3150;son=1 if tur==2 else round(dev*FPS/1000);sc.frame_start,sc.frame_end=1,max(son,1)
    kare=np.arange(1,son+2 if son>1 else 2,dtype=float);T=[evre(tur,sure,min((f-1)/son,1)*dev-(1e-6 if tur==1 and f>son else 0)) for f in kare]
    isk=I0.copy();isk.name='Iskelet '+ad;isk.animation_data_clear();sc.collection.objects.link(isk);me,ten=deri(b[3],b[4],ad,(b[7]&65535|b[12]<<16,b[14]&65535|b[16]<<16))
    y=G0.copy();y.data=me;y.name=G0.name+' '+ad;y.parent=isk;sc.collection.objects.link(y)
    for q in y.modifiers:q.object=isk
    y.material_slots[0].link='OBJECT';y.material_slots[0].material=ten
    eylem(isk,ad);M=[{k:kemik(SIRA.index(k),t,K) for k in KEM} for t in T]
    for k in KEM:
        pb=isk.pose.bones[k];pb.rotation_mode='QUATERNION';D=[];on=None
        for m in M:
            y=L[k].inverted()@(m[UST[k]].inverted() if UST[k] else Matrix())@m[k]@L[k];q=y.to_quaternion()
            if on is not None and q.dot(on)<0:q.negate()
            on=q;D.append([*y.translation,*q])
        D=np.array(D);yol=f'pose.bones["{k}"].';anahtarla(isk,k,yol+'location',kare,D[:,:3]);anahtarla(isk,k,yol+'rotation_quaternion',kare,D[:,3:])
    for j,(t,m,x,y,no,c) in enumerate(P):
        mal=malzeme(m);ek=f'{ad} {j}'
        if t==0:me=ag(ek,*cubuk(x,y),mal)
        elif t==1:me=ag(ek,*SEK[no],mal)
        else:me=ag(ek,*kutu(c[0][7:10]/50),mal)
        o=bpy.data.objects.new(ek,me);sc.collection.objects.link(o);o.rotation_mode='QUATERNION';D=[];on=None
        if t==2:q=o.modifiers.new('Kenar','BEVEL');q.width=max(x,.05)/100;q.segments=3
        for e in (T if len(c)>1 else T[:1]):
            v=ornek(c,e)
            if t==0:u=C@Vector(v[:3]/5000);w=C@Vector(v[3:6]/5000);y_=w-u;q=Vector((0,0,1)).rotation_difference(y_);D.append([*u,*q,1,1,y_.length*100])
            else:z=matris(v);q=z.to_quaternion();D.append([*z.translation,*q,1,1,1])
            if on is not None and Quaternion(D[-1][3:7]).dot(on)<0:D[-1][3:7]=[-r for r in D[-1][3:7]]
            on=Quaternion(D[-1][3:7])
        D=np.array(D);o.location,o.rotation_quaternion,o.scale=D[0,:3],D[0,3:7],D[0,7:]
        if len(D)>1:
            eylem(o,ek)
            for yol,s_ in(('location',D[:,:3]),('rotation_quaternion',D[:,3:7]),('scale',D[:,7:])):anahtarla(o,ad,yol,kare,s_)
    if b[9]:o=bpy.data.objects.new('Yer '+ad,ag('Yer '+ad,[(-150,0,-150),(-150,0,150),(150,0,150),(150,0,-150)],[(0,1,2,3)],malzeme(4)));sc.collection.objects.link(o)
    w=np.radians(b[5]/10.);yon=Vector((np.cos(w),np.sin(w),0));kam=bpy.data.objects.new('Kamera '+ad,bpy.data.cameras.new('Kamera '+ad));hd=Vector((0,0,.85));kam.location=hd+Vector((yon.x,yon.y,.25))*4.6;kam.rotation_mode='QUATERNION';kam.rotation_quaternion=(hd-kam.location).to_track_quat('-Z','Y');kam.data.lens=50;sc.collection.objects.link(kam);sc.camera=kam
    for yer,gu in(((2,-2.5,3.5),260),((-2.5,-1,2.5),120),((0,3,3),160)):I=bpy.data.objects.new('Isik',bpy.data.lights.new('Isik','AREA'));I.data.energy=gu;I.data.size=2;I.location=yer;I.rotation_mode='QUATERNION';I.rotation_quaternion=(hd-I.location).to_track_quat('-Z','Y');sc.collection.objects.link(I)
    print('MODEL',ad,len(kare),'kare',len(P),'parça')
for ad in ADLAR:kur(ad)
bpy.context.window.scene=bpy.data.scenes[ADLAR[0]] if bpy.context.window else None
bpy.ops.wm.save_as_mainfile(filepath=CIK,compress=True)
