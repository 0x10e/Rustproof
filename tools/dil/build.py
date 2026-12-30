"""Arayüzün İngilizcesini üretir: python tools/dil/build.py
en.txt -> app/src/main/assets/en.json (Lang.kt okur) ve web/dil.js. Kaynak dil Türkçedir: kodda tx("…"), web'de tr('…') yazan her metnin en.txt'te karşılığı olmalı."""
import json,os,re,sys
sys.stdout.reconfigure(encoding='utf8')
YER=os.path.dirname(os.path.abspath(__file__));KOK=os.path.abspath(YER+'/../..')
def oku():
    D={}
    for i,l in enumerate(open(YER+'/en.txt',encoding='utf8').read().split('\n'),1):
        if not l.strip() or l[0]=='#':continue
        a,b=l.split(' = ',1);a=a.replace('\\n','\n').strip();b=b.replace('\\n','\n').strip()
        assert a not in D,f'{i}: iki kez: {a}'
        yer=lambda s:set(re.findall(r'\{(\d)',s))
        assert yer(b)<=yer(a) and a and b,f'{i}: {l}'
        D[a]=b
    return D
def duz(s):return s.replace('\\n','\n').replace('\\"','"').replace("\\'","'").replace('\\$','$').strip()
def kullanilan():
    """Kodda çevrilen metinler: (dosya, metin)"""
    out=[];ana=KOK+'/app/src/main/java/com/rustproof/app/'
    for f in sorted(os.listdir(ana)):
        out+=[(f,duz(m)) for m in re.findall(r'\btx\("((?:[^"\\]|\\.)*)"',open(ana+f,encoding='utf8').read())]
    for f in('index.html','kur.js'):
        s=open(KOK+'/web/'+f,encoding='utf8').read()
        out+=[(f,duz(a or b)) for a,b in re.findall(r"""\btr\((?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""",s)]
    return out
JS=r"""/* tools/dil/build.py yazar. Kaynak dil Türkçe; tr() İngilizce seçiliyse karşılığını verir. */
window.EN=%s;
window.INGILIZCE=false;
window.tr=(s,...a)=>{
  if(typeof s!=='string')return s;
  const k=s.trim();if(INGILIZCE&&Object.hasOwn(EN,k))s=s.replace(k,()=>EN[k]);
  return a.length?s.replace(/\{(\d)(?:\|([^|}]*)\|([^}]*))?\}/g,(m,i,t,c)=>t==null?a[i]:String(a[i])==='1'?t:c):s;
};
/* Ekrana basılmış Türkçe metni çevirir: olduğu gibi, sonra {0} kalıplarıyla, sonra virgülle ya da artıyla ayrılmış parçalarıyla aranır. Bulunmayan (kullanıcının yazdığı) metin olduğu gibi kalır. */
window.ingilizce=(()=>{
  const B=new Map(),C=new Set();let K;
  const tek=k=>{if(Object.hasOwn(EN,k))return EN[k];const u=k.charAt(0).toLocaleUpperCase('tr')+k.slice(1);if(u!==k&&Object.hasOwn(EN,u))return EN[u].charAt(0).toLowerCase()+EN[u].slice(1);if(k.endsWith('.')){const h=tek(k.slice(0,-1));if(h!==undefined)return h+'.'}};
  const cev=(k,z)=>{
    if(!/\p{L}/u.test(k))return k;const h=tek(k);if(h!==undefined)return h;
    for(const q of K){const m=q.r.exec(k);if(m){const a=[];q.i.forEach((n,i)=>a[n]=z<3?cev(m[i+1],z+1):m[i+1]);return tr(q.k,...a)}}
    for(const y of[' ',', ',' + ',' ve ']){const p=k.split(y===' '?/(?<=\.) /:y);if(p.length>1){const c=p.map(x=>z<3?cev(x,z+1):x);if(c.some((x,i)=>x!==p[i]))return c.join(y===' ve '?' and ':y)}}
    return k};
  return s=>{
    if(!INGILIZCE)return s;const k=String(s).trim();if(!k||C.has(k)&&!Object.hasOwn(EN,k))return s;
    K||=Object.keys(EN).filter(k=>/\{\d\}/.test(k)&&k.replace(/\{\d\}/g,'').replace(/[^\p{L}]/gu,'').length>1).map(k=>({k,n:k.replace(/\{\d\}/g,'').length,i:[...k.matchAll(/\{(\d)\}/g)].map(m=>+m[1]),r:new RegExp('^'+k.replace(/[.*+?^$()|[\]\\]/g,'\\$&').replace(/\{\d\}/g,'((?:(?!\\. ).)+?)')+'$','su')})).sort((a,b)=>b.n-a.n);
    let h=B.get(k);if(h===undefined){h=cev(k,0);if(B.size>5000)B.clear();B.set(k,h);C.add(h)}return h===k?s:String(s).replace(k,()=>h)};
})();
/* Sayfadaki her yeni yazıyı çizilmeden önce çevirir */
window.cevirici=kok=>{
  const N=['aria-label','placeholder','alt','title'];
  const oz=e=>{for(const n of N){const v=e.getAttribute(n);if(v){const y=ingilizce(v);if(y!==v)e.setAttribute(n,y)}}};
  const yaz=t=>{const y=ingilizce(t.nodeValue);if(y!==t.nodeValue)t.nodeValue=y};
  const gez=n=>{if(n.nodeType===3)return yaz(n);if(n.nodeType!==1)return;oz(n);const w=document.createTreeWalker(n,5);while(w.nextNode())w.currentNode.nodeType===3?yaz(w.currentNode):oz(w.currentNode)};
  new MutationObserver(l=>{for(const m of l)m.type==='attributes'?oz(m.target):m.addedNodes.forEach(gez)}).observe(kok,{childList:true,subtree:true,attributes:true,attributeFilter:N});gez(kok)};
"""
if __name__=='__main__':
    D=oku();yok=[x for x in kullanilan() if x[1] not in D]
    for f,s in yok:print('ÇEVİRİSİ YOK',f,repr(s))
    w=lambda p,s:open(KOK+p,'w',encoding='utf8',newline='\n').write(s)
    j=json.dumps(D,ensure_ascii=False,separators=(',',':'));w('/app/src/main/assets/en.json',j)
    w('/web/dil.js',JS%json.dumps(D,ensure_ascii=False,indent=0));print(len(D),'metin')
    sys.exit(bool(yok))
