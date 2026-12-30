"""Gövdeyi, ekipman şekillerini ve bütün hareketleri ikili dosyalara yazar: python yaz.py [ad;ad ...]
Çıktı: web/uc-veri.js ve app/src/main/assets/{govde,sekil,hareket}.bin. Biçim web/uc.js başında anlatılır."""
import os,sys,json,zlib,base64
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import govde as G,poz
sys.path.insert(0,G.YOL+'/../library')
import veri
KOK=os.path.abspath(G.YOL+'/../..');WEB=KOK+'/web';AS=KOK+'/app/src/main/assets'
i16=lambda a:np.clip(np.round(np.asarray(a,float)),-32768,32767).astype('<i2')
def onbellek():
    import pickle,hashlib
    h=hashlib.md5(open(G.__file__,'rb').read()+b''.join(open(G.KY+f,'rb').read() for f in('anatomi.npz','model.npz'))+repr((G.B.UA,G.B.FA,G.B.TH,G.B.SH,G.B.HD)).encode()).hexdigest()[:12];p=G.YOL+'/kaynak/.govde-'+h+'.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))
    m=G.pisir()
    for f in os.listdir(G.YOL+'/kaynak'):
        if f[:7]=='.govde-':os.remove(G.YOL+'/kaynak/'+f)
    pickle.dump(m,open(p,'wb'));return m
def govde_yaz(m):
    P=m['H']['kavra'];T=m['T'];W=m['W'];n=len(P);N=G.normal(P,T);ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True);w8=np.floor(w*255).astype(int);w8[:,0]+=255-w8.sum(1)
    el=np.where(np.maximum(np.abs(m['H']['gevsek']-P).max(1),np.abs(m['H']['duz']-P).max(1))>.004)[0]
    # normali değişen komşular da ele dahil
    y=np.zeros(n,bool);y[el]=1;t=y[T].any(1);y[T[t].ravel()]=1;el=np.where(y)[0]
    n8=lambda a:np.round(a*127).astype('i1').tobytes();b=np.array([n,len(T),len(G.KASLAR)+1,len(el),len(G.KEM)],'<i4').tobytes()+i16(G.donek(m['J'])*100).tobytes()
    b+=i16(P*100).tobytes()
    for a in('gevsek','duz'):b+=i16(m['H'][a][el]*100).tobytes()
    b+=el.astype('<u2').tobytes()+T.astype('<u2').tobytes()+ix.astype('u1').tobytes()+w8.astype('u1').tobytes()+np.clip(np.round(m['S']*20),-127,127).astype('i1').tobytes()+n8(N)
    for a in('gevsek','duz'):b+=n8(G.normal(m['H'][a],T)[el])
    return b
def sekil_yaz(S):
    b=np.array([len(S)],'<i4').tobytes()
    for P,r in S:
        p,n,t=poz.kabuk(P,r);b+=np.array([len(p),len(t)],'<i4').tobytes()+i16(p*50).tobytes()+t.astype('<u2').tobytes()+np.round(n*127).astype('i1').tobytes();b+=b'\0'*(-len(b)%4)
    return b
def fark(a):
    """kanal başına ilk değer + farklar"""
    a=i16(a).astype(int);return np.concatenate([a[:,:1],np.diff(a,axis=1)],1).astype('<i2').ravel()
def ayni(Q):
    for i in range(1,len(Q)):
        if Q[i]@Q[i-1]<0:Q[i]=-Q[i]
    return Q
ISK=None
def bir(x):
    global ISK
    if ISK is None:ISK=poz.Iskelet(onbellek())
    import onb
    a,(Q,el,JJ,PP,ku),_k=onb.cozum(ISK,x);sk={};E=poz.ekipman(PP,sk)+ku;n=len(Q);tek=len(a.keys)==1 and not a.bag
    if tek:n=1
    tip=2 if tek else 1 if a.dongu else 3 if x['kas']=='esneme' and x['birim']=='sn' else 0
    bit=lambda l:sum(1<<G.KASLAR.index(k) for k in l if k in G.KASLAR)
    boya=[bit(l) for l in G.yanlar(*G.boya(x),veri.TARAF.get(x['en'],''))]
    alt=lambda b:(b&65535)-(65536 if b&32768 else 0);zem=any(f==5 for pc in PP[0] for f,_ in pc);pts=[]
    for J in JJ:
        for k,r in(('he2',11),('nos',4),('elL',5),('elR',5),('haL',7),('haR',7),('knL',6),('knR',6),('toL',4),('toR',4),('hlL',4),('hlR',4),('pel',11),('shL',7),('shR',7)):
            p=poz.V(J[k]);pts+=[p+r*np.array(d) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
    ic=np.array(pts);alt_,ust_=ic.min(0)-[14,30,14],ic.max(0)+[14,34,14]   # makine iskeleti kareyi en çok bu kadar büyütür
    for t in sorted(E,key=lambda t:t[1] in(5,6)):
        if t[1] in(3,4):continue
        yb=len(pts)
        if t[0]==0:
            for a_,b_,r0,r1 in t[2]:pts+=[a_,b_] if max(abs(a_[1]),abs(b_[1]))<175 or True else []
        else:
            A=[v for v in sk.values() if v[0]==t[2]][0][1] if t[0]==1 else poz.koseler(*t[2])
            for R,o in t[3]:pts+=list(A@R.T+o)
        if t[1] in(5,6):pts[yb:]=[np.clip(p,alt_,ust_) for p in pts[yb:]]
        else:g=np.array(pts[yb:]);alt_,ust_=np.minimum(alt_,g.min(0)-8),np.maximum(ust_,g.max(0)+8)
    pts=np.array(pts);d=poz.YON;uc=pts[np.unique([np.argmax(pts@v) for v in d])]
    H=[n,tip,a.sure or 0,el['L'],el['R'],a.yaw*10,a.pitch*10,alt(boya[0]),alt(boya[2]),int(zem),len(uc),len(E),boya[0]>>16,boya[2]>>16,alt(boya[1]),alt(boya[3]),boya[1]>>16,boya[3]>>16]
    o=[i16(H),i16(uc*50).ravel()]
    DN=G.donek(ISK.J)
    for k in range(len(G.KEM)):
        q=ayni(np.array([poz.quat(Q[i][k][0]) for i in range(n)]));t=np.array([Q[i][k][0]@DN[k]+Q[i][k][1] for i in range(n)]);o.append(fark(np.concatenate([q*32767,t*50],1).T))
    pr=[]
    for t in E:
        if t[0]==0:
            c=np.array([np.concatenate([a_,b_]) for a_,b_,_,_ in t[2]])[:n]*50;c=c[:1] if np.ptp(c,axis=0).max()<4 else c;pr.append([0,t[1],len(c),t[2][0][2]*50,t[2][0][3]*50,fark(c.T)])
        else:
            q=ayni(np.array([poz.quat(R) for R,_ in t[3]]))[:n];c=np.concatenate([q*32767,np.array([v for _,v in t[3]])[:n]*50],1);c=c[:1] if np.ptp(c[:,:4],axis=0).max()<60 and np.ptp(c[:,4:],axis=0).max()<4 else c
            if t[0]==1:pr.append([1,t[1],len(c),('s',t[2]),0,fark(c.T)])
            else:h,y=t[2];pr.append([2,t[1],len(c),y*50,0,fark(np.concatenate([c,np.tile((h+y)*50,(len(c),1))],1).T)])
    ters={v[0]:k for k,v in sk.items()};return o,pr,{i:(ters[i],[v for v in sk.values() if v[0]==i][0][1:]) for i in ters},bool(el)
def main(secili=None):
    D=veri.oku()
    if secili:D=[x for x in D if x['ad'] in secili]
    m=onbellek();g=govde_yaz(m)
    with ProcessPoolExecutor(8) as ex:R=list(ex.map(bir,D,chunksize=6))
    S=[];no={};bl=[]
    for o,pr,sk,_ in R:
        p=[np.concatenate(o)]
        for t in pr:
            if isinstance(t[3],tuple):
                k,v=sk[t[3][1]]
                if k not in no:no[k]=len(S);S.append(v)
                t[3]=no[k]
            p+=[i16(t[:5]),t[5]]
        bl.append(np.concatenate(p).astype('<i2').tobytes())
    of=np.cumsum([0]+[len(b)//2 for b in bl]);h=np.array([len(bl),*of],'<i4').tobytes()+b''.join(bl);s=sekil_yaz(S)
    return D,dict(govde=g,sekil=s,hareket=h)
def z(b):c=zlib.compressobj(9,zlib.DEFLATED,-15);return base64.b64encode(c.compress(b)+c.flush()).decode()
def js(d):return 'window.UCV='+json.dumps({k:z(v) for k,v in d.items()})+';\n'
def kaydet(d):
    open(WEB+'/uc-veri.js','w',newline='\n').write(js(d))
    for k,v in d.items():open(AS+f'/{k}.bin','wb').write(v)
if __name__=='__main__':
    D,d=main(set(sys.argv[1].split(';')) if len(sys.argv)>1 else None);print(len(D),{k:len(v)//1024 for k,v in d.items()},'KB ham;',{k:len(z(v))//1024 for k,v in d.items()},'KB web')
    t=os.environ['TEMP'].replace('\\','/')+'/uc' if len(sys.argv)>1 else None
    if t:os.makedirs(t,exist_ok=True);open(t+'/uc-veri.js','w').write(js(d)+'window.ADLAR='+json.dumps([x['ad'] for x in D])+';')
    else:
        kaydet(d)
