"""Blender içinde çalışır: karakter.blend'deki Govde nesnesini uygulamanın okuduğu model.npz'ye yazar. Blender'da elle yapılan düzeltmeler de böyle taşınır."""
import bpy,sys
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]
m=bpy.data.objects['Govde'].data;n=len(m.vertices);p=np.empty(n*3,'f4');m.vertices.foreach_get('co',p);p=p.reshape(-1,3)*100
np.savez_compressed(a[0],P=np.stack([p[:,0],p[:,2],-p[:,1]],1));print('MODEL',n)
