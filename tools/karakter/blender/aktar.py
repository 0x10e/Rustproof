"""Blender içinde çalışır: karakter.blend'deki Govde ve Sac nesnelerini uygulamanın okuduğu model.npz'ye yazar. Blender'da elle yapılan düzeltmeler de böyle taşınır."""
import bpy,sys
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]
def al(o):
    m=bpy.data.objects[o].data;n=len(m.vertices);p=np.empty(n*3,'f4');m.vertices.foreach_get('co',p);p=p.reshape(-1,3)*100;r=np.empty(n*4,'f4');m.color_attributes['Boya'].data.foreach_get('color',r);m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,'i4');m.loop_triangles.foreach_get('vertices',t);return np.stack([p[:,0],p[:,2],-p[:,1]],1),t.reshape(-1,3),np.round(np.clip(r.reshape(-1,4),0,1)*255).astype('u1')
P,_,R=al('Govde');HP,HT,HR=al('Sac');np.savez_compressed(a[0],P=P,R=R,HP=HP,HT=HT,HR=HR);print('MODEL',len(P),len(HP))
