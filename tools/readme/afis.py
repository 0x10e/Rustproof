"""README'nin üstündeki canlandırmayı çizer: python tools/readme/afis.py   (Chrome gerekir) -> docs/afis-{acik,koyu}.webp"""
import base64,io,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');CH=os.environ.get('CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe');N=100;MS=63
def al(x):
    k,b,s=x
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r=subprocess.run([CH,'--headless=new','--use-angle=d3d11','--ignore-gpu-blocklist','--allow-file-access-from-files','--user-data-dir='+t,'--virtual-time-budget=60000','--dump-dom',f'file:///{YER}/afis.html?k={k}&b={b}&s={s}&n={N}'],capture_output=True,timeout=110)
    d=r.stdout.decode('utf8','replace').replace('\r','');m=re.search(r'TAMAM\n(.*)\nSON',d,re.S);assert m,d[:300]
    return k,b,[Image.open(io.BytesIO(base64.b64decode(l))).convert('RGBA') for l in m[1].split('\n')]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:R=sorted(ex.map(al,[(k,b,min(N,b+25)) for k in(0,1) for b in range(0,N,25)]),key=lambda r:r[:2])
    for k,ad in((0,'acik'),(1,'koyu')):
        F=[f for r in R if r[0]==k for f in r[2]];p=f'{YER}/../../docs/afis-{ad}.webp';F[0].save(p,save_all=True,append_images=F[1:],duration=MS,loop=0,quality=74,method=4,alpha_quality=80,minimize_size=False);print(ad,F[0].size,len(F),'kare',os.path.getsize(p)//1024,'KB')
