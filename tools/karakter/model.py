"""Karakter modelini Blender'da kurar ve uygulamaya aktarır.
python model.py kur     gövde + kas haritası -> blender/karakter.blend (baştan kurar, elle yapılan değişiklikleri siler)
python model.py aktar   blender/karakter.blend -> kaynak/model.npz (Blender'da düzenledikten sonra)
python model.py canlandir "Squat;Leg press" [çıktı.blend]   uygulamadaki hareketleri Blender'da oynatılacak hale getirir (varsayılan blender/hareketler.blend, depoya girmez)
Blender yeri BLENDER ortam değişkeninden, yoksa bilinen klasörden alınır."""
import os,sys,glob,subprocess,tempfile
import numpy as np
import govde as G
BL=os.environ.get('BLENDER') or (sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe')) or ['blender'])[-1];DOSYA=G.YOL+'/blender/karakter.blend'
def blender(betik,*a,dosya=None):
    r=subprocess.run([BL,'-b',*([dosya] if dosya else ['--factory-startup']),'--python-exit-code','1','--python',G.YOL+'/blender/'+betik,'--',*a],capture_output=True,text=True,encoding='utf8',errors='replace')
    if r.returncode:raise SystemExit(r.stdout[-3000:]+r.stderr[-3000:])
    print('\n'.join(l for l in r.stdout.splitlines() if l[:4] in('eye ','curl','MODE')))
def kur():
    m=G.pisir(False);J=m['J'];P=m['P'];A=G.harita(P,m['W'])
    import anatomi
    ust={'bel':'pel','gov':'bel','boy':'gov','kaf':'boy'};bas={'pel':[0,89,0],'bel':[0,100,0],'gov':[0,109.2,0],'boy':J['boy'],'kaf':J['kaf']};son={'pel':[0,100,0],'bel':[0,109.2,0],'gov':J['boy'],'boy':J['kaf'],'kaf':J['kaf']+np.array([0,13,0])};ek={}
    for q in 'LR':
        s=1 if q=='L' else -1;or_=lambda a,b:(J[a+q]+J[b+q])/2;Z={'kla':([2.2*s,137.6,0],J['sh'+q],'gov'),'ua1':(J['sh'+q],or_('sh','el'),'kla'+q),'ua2':(or_('sh','el'),J['el'+q],'ua1'+q),'fa1':(J['el'+q],or_('el','wr'),'ua2'+q),'fa2':(or_('el','wr'),J['wr'+q],'fa1'+q),'el':(J['wr'+q],J['ek'+q],'fa2'+q),'th1':(J['hi'+q],or_('hi','kn'),'pel'),'th2':(or_('hi','kn'),J['kn'+q],'th1'+q),'sh':(J['kn'+q],J['an'+q],'th2'+q),'ft':(J['an'+q],J['tp'+q],'sh'+q),'tp':(J['tp'+q],J['tp'+q]+J['fv'+q]*5,'ft'+q)}
        for k,(a,b,u) in Z.items():bas[k+q],son[k+q],ust[k+q]=a,b,u
        c=J['el'+q]-J['sh'+q];ek['elb'+q]=J['el'+q]-G.birim(J['wr'+q]-J['el'+q])*3.5;ek['kne'+q]=J['kn'+q]+[0,0,5.5];ek['knuckle'+q]=J['ek'+q]-J['en'+q]*1.2
    with tempfile.TemporaryDirectory() as t:
        np.savez(t+'/g.npz',P=P,T=m['T'],W=m['W'],U=A['U'],d=A['d'],yuz=m['yuz'],don=m['S'][:,G.KASLAR.index('don')],KEM=np.array(G.KEM),OBEK=np.array(list(anatomi.OBEK)),bas=np.array([bas[k] for k in G.KEM],float),son=np.array([son[k] for k in G.KEM],float),ust=np.array([ust.get(k,'') for k in G.KEM]),meme=np.array([10.6,123.2]),**ek);blender('kur.py',t+'/g.npz',DOSYA)
def aktar():blender('aktar.py',G.KY+'model.npz',dosya=DOSYA)
def canlandir(ad,cikti=G.YOL+'/blender/hareketler.blend'):blender('canlandir.py',os.path.abspath(G.YOL+'/../../app/src/main/assets'),ad,cikti,','.join(G.KEM),dosya=DOSYA)
if __name__=='__main__':
    if sys.argv[1]=='canlandir':canlandir(*sys.argv[2:])
    else:
        if sys.argv[1]=='kur':kur()
        aktar()
