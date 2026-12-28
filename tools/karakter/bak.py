"""Hareketlere göz atmak için kontrol yaprağı: python tools/karakter/bak.py cikti.jpg "ad;ad" [kareler] [sütun] [koyu]
kareler: zaman[:açı farkı[:eğim[:2]]] virgülle; sondaki 2 çizimi 2B yapar. Örnek: "0,.5,1,1:90,1::60,.5:::2". Boş ad listesi veriyi baştan üretmeden bütün hareketleri gösterir."""
import os,sys,json,re,base64,subprocess,tempfile,shutil,urllib.parse
sys.stdout.reconfigure(encoding='utf8');YER=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');sys.path.insert(0,YER);KOK=os.path.abspath(YER+'/../..')
CH=os.environ.get('CHROME','C:/Program Files/Google/Chrome/Application/chrome.exe')
def ciz(cikti,adlar,kare='0,.5,1,1:90',cols=8,koyu=False,w=190,h=190,js=None):
    import yaz;K=[]
    for f in kare.split(','):p=(f.split(':')+['']*3)[:4];K.append([float(p[0]),float(p[1]) if p[1] else None,float(p[2]) if p[2] else None,p[3]=='2'])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        if js is None:D,d=yaz.main(adlar);js=yaz.js(d)+'window.ADLAR='+json.dumps([x['ad'] for x in D])+';'
        open(t+'/uc-veri.js','w',encoding='utf8').write(js);shutil.copy(KOK+'/web/uc.js',t);shutil.copy(YER+'/bak.html',t)
        q=urllib.parse.urlencode(dict(k=json.dumps(K),w=w,h=h,c=cols,koyu=int(koyu)))
        r=subprocess.run([CH,'--headless=new','--use-angle=d3d11','--ignore-gpu-blocklist','--allow-file-access-from-files','--user-data-dir='+t+'/p','--virtual-time-budget=60000','--dump-dom','file:///'+t.replace('\\','/')+'/bak.html?'+q],capture_output=True,timeout=170)
    d=r.stdout.decode('utf8','replace').replace('\r','');m=re.search(r'TAMAM\n(.*)\nSON',d,re.S);assert m,d[:900];open(cikti,'wb').write(base64.b64decode(m[1]))
if __name__=='__main__':
    a=sys.argv+['']*4;ciz(a[1],set(a[2].split(';')),a[3] or '0,.5,1,1:90',int(a[4] or 8),a[5]=='koyu')
