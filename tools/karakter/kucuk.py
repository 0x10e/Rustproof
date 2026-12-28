"""Liste için küçük resimler: python tools/karakter/kucuk.py (önce build.py). Chrome gerekir.
Çıktı: web/kucuk/<tür><yaprak>.webp (8x8 yaprak) ve app/src/main/assets/kucuk/<tür><hareket>.webp. Tür: a açık, k koyu tema; ca, ck aynıları 2B çizim."""
import os,re,io,sys,json,base64,subprocess,tempfile,shutil
sys.stdout.reconfigure(encoding="utf8")
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
YER=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');KOK=os.path.abspath(YER+'/../..').replace('\\','/')
CH=os.environ.get('CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe');H=168
N=len(json.load(open(KOK+'/app/src/main/assets/hareketler.json',encoding='utf8')));Y=-(-N//64)
def al(x):
    k,b,s=x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r=subprocess.run([CH,'--headless=new','--use-angle=d3d11','--ignore-gpu-blocklist','--allow-file-access-from-files','--user-data-dir='+t,'--virtual-time-budget=60000','--dump-dom',f'file:///{YER}/kucuk.html?b={b}&s={s}&k={k}'],capture_output=True,timeout=110)
    d=r.stdout.decode('utf8','replace').replace('\r','');m=re.search(r'TAMAM\n(.*)\nSON',d,re.S);assert m,d[:300]
    return [(k,int(l.split(' ')[0]),Image.open(io.BytesIO(base64.b64decode(l.split(' ')[1]))).convert('RGBA')) for l in m[1].split('\n')]
if __name__=='__main__':
    W,A=KOK+'/web/kucuk',KOK+'/app/src/main/assets/kucuk'
    for p in(W,A):shutil.rmtree(p,ignore_errors=True);os.makedirs(p)
    with ThreadPoolExecutor(5) as ex:R=[y for r in ex.map(al,[(k,b,min(Y,b+2)) for k in range(4) for b in range(0,Y,2)]) for y in r]
    def yaz(r):
        k,y,im=r;ad=('a','k','ca','ck')[k];im.save(f'{W}/{ad}{y}.webp',quality=82,method=4)
        for j in range(64):
            i=y*64+j
            if i<N:
                c=im.crop((j%8*H,j//8*H,j%8*H+H,j//8*H+H));assert c.getbbox(),(ad,i,'boş');c.save(f'{A}/{ad}{i}.webp',quality=80,method=4)
    with ThreadPoolExecutor(6) as ex:list(ex.map(yaz,R))
    b=lambda p:sum(os.path.getsize(p+'/'+f) for f in os.listdir(p))//1024;print(N,'küçük resim, web',b(W),'KB, uygulama',b(A),'KB')
