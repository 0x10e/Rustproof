"""Çalışan kas hareketin kendi bakışından görünüyor mu: python tools/karakter/gorunur.py (önce build.py). Chrome gerekir.
Ana kasın görünen alanı (karenin binde kaçı) az olanları, daha iyi yönleriyle yazar. Çözüm veri.py içindeki BAKIS ve YONLER."""
import os,re,sys,json,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
CH=os.environ.get('CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe')
D=json.load(open(YER+'/../../app/src/main/assets/hareketler.json',encoding='utf8'));N=len(D)
def al(b):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:r=subprocess.run([CH,'--headless=new','--use-angle=d3d11','--ignore-gpu-blocklist','--allow-file-access-from-files','--user-data-dir='+t,'--virtual-time-budget=60000','--dump-dom',f'file:///{YER}/gorunur.html?b={b}&s={min(N,b+85)}'],capture_output=True,timeout=170)
    d=r.stdout.decode('utf8','replace').replace('\r','');m=re.search(r'TAMAM\n(.*)\nSON',d,re.S);assert m,d[-300:];return [list(map(float,l.split())) for l in m[1].split('\n')]
if __name__=='__main__':
    esik=float(sys.argv[1]) if len(sys.argv)>1 else 1.5   # görünen kırmızı, karenin binde kaçı
    with ThreadPoolExecutor(4) as ex:R=[[r[0],r[1],r[2]]+[v/172.8 for v in r[3:]] for q in ex.map(al,range(0,N,85)) for r in q]
    k=0
    for i,yon,egim,n,*v in sorted(R,key=lambda r:r[3]):
        if n<esik and n<.8*max(v):k+=1;print(f"{D[int(i)]['a']} | {D[int(i)].get('e','')} | {n:.1f} | yön {yon:.0f} eğim {egim:.0f} | en iyi",*[f'{j*30-180}:{x:.1f}' for j,x in sorted(enumerate(v),key=lambda t:-t[1])[:5]])
    print(N,'hareket,',k,'tanesinde ana kas zor görünüyor')
