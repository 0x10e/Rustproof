"""README'deki telefon ekranları: python tools/readme/ekran.py   (Node 22+ ve Chrome gerekir) -> docs/{antrenman,hareket,kutuphane}.webp
Görüntüler web sürümünden, örnek verilerle kaydedilir."""
import glob,os,subprocess,sys,tempfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__));W=440;ADIM=60
def yap(x):
    d,ad=x;f=sorted(glob.glob(f'{d}/{ad}/*.png'));t=[float(os.path.basename(p)[5:-4]) for p in f];H=None;K=[];sure=[];son=None;z=t[0]
    while z<t[-1]:   # eşit adımlarla örnekle, değişmeyen kareyi uzat
        p=f[max(i for i,q in enumerate(t) if q<=z+1e-6)]
        if p==son:sure[-1]+=ADIM
        else:
            i=Image.open(p).convert('RGB');H=H or round(i.height*W/i.width);i=i.resize((W,H),Image.LANCZOS);m=Image.new('L',(W*2,H*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,W*2-1,H*2-1),56,fill=255);i.putalpha(m.resize((W,H),Image.LANCZOS))
            ImageDraw.Draw(i).rounded_rectangle((0,0,W-1,H-1),28,outline=(128,128,128,150),width=2);K.append(i);sure.append(ADIM);son=p
        z+=ADIM/1000
    sure[-1]+=700;p=f'{YER}/../../docs/{ad}.webp';K[0].save(p,save_all=True,append_images=K[1:],duration=sure,loop=0,quality=70,method=4,alpha_quality=90);return f'{ad} {W}x{H} {len(K)} kare {sum(sure)/1000:.1f} sn {os.path.getsize(p)//1024} KB'
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node',YER+'/ekran.js',d],check=True)
        with ProcessPoolExecutor(3) as ex:print(*ex.map(yap,[(d,a) for a in('antrenman','hareket','kutuphane')]),sep='\n')
