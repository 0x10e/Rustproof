/* Program oluşturma mantığı: Builder.kt ve PlanText.kt ile aynı kurallar. Sayfaya dokunmaz. Günler burada 1 (pazartesi) - 7 (pazar). */
window.KUR=(()=>{
const D=window.PROGRAMLAR,LIB=window.LIBRARY,RENK={RED:'kirmizi',BLUE:'mavi',YELLOW:'sari',GREEN:'yesil',BLACK:'siyah'},RL=Object.values(RENK);
const KAS={gogus:'Göğüs',sirt:'Sırt',omuz:'Omuz',trapez:'Trapez',biceps:'Biceps',triceps:'Triceps',onkol:'Ön kol',karin:'Karın',bel:'Bel',kalca:'Kalça',onbacak:'Ön bacak',arkabacak:'Arka bacak',icbacak:'İç bacak',baldir:'Baldır',boyun:'Boyun',tum:'Tüm vücut',kardiyo:'Kardiyo',esneme:'Esneme'};
const LV=['Yeni','Orta','İleri'],HEDEF={kas:'Kas',guc:'Güç',form:'Form'},YER={salon:'Salon',dambil:'Dambıl',vucut:'Aletsiz'};
const lc=s=>String(s).toLocaleLowerCase('tr'),low=s=>lc(s).replace(/[ıçğöşü]/g,c=>'icgosu'['ıçğöşü'.indexOf(c)]),fold=s=>low(s).trim();
const IDX=new Map(LIB.map((x,i)=>[lc(x.a).trim(),i])),at=n=>IDX.get(lc(n).trim())??-1,find=n=>LIB[at(n)];
const nid=()=>'e'+Math.random().toString(36).slice(2,9),nf=n=>Number(n).toLocaleString('tr-TR',{maximumFractionDigits:1}),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const bmi=(kg,cm)=>Math.round(kg/(cm/100)/(cm/100)*10)/10;

/* ---- program kurma ---- */
const split=id=>D.tur.find(t=>t.id===id),counts=s=>Object.keys(s.gun).map(Number).sort((a,b)=>a-b);
const spread=n=>[[1],[1,4],[1,3,5],[1,2,4,5],[1,2,3,5,6],[1,2,3,4,5,6]][n-1]||[1,2,3,4,5,6,7];
function inRow(d){let m=0;for(let s=1;s<8;s++){let i=0;while(i<7&&d.includes((s-1+i)%7+1))i++;m=Math.max(m,i)}return m}
function traits(cm,kg,p){const t=new Set();if(cm&&p.span){const k=p.span/cm;if(k>=1.04)t.add('uzunkol');if(k<=.97)t.add('kisakol')}if(cm&&p.leg){const k=p.leg/cm;if(k>=.48)t.add('uzunbacak');if(k<=.43)t.add('kisabacak')}if(cm&&kg&&bmi(kg,cm)>=30)t.add('agir');return t}
const fits=p=>D.tur.filter(t=>t.yer.includes(p.gear)&&(t.gun[p.days.length]||p.days.length===1&&t.id==='tum'));
function recommend(p){const n=p.days.length,g=p.goal==='guc'&&p.gear==='salon',id=n<=2?'tum':n===3?(inRow(p.days)>=3&&p.gear!=='vucut'?'icb':g?'guc':'tum'):n===4?(g?'guc':'ustalt'):n===5?'karma':'icb',f=fits(p);return f.some(t=>t.id===id)?id:f[0]?.id||'tum'}
function why(id,p,cm,kg){const o=[],n=p.days.length,t=traits(cm,kg,p);
 o.push(id===recommend(p)?{tum:`Haftada ${n} günde her kası sık çalıştırmanın en iyi yolu tüm vücut.`,ustalt:'4 günde her kas haftada iki kez çalışır, arada dinlenir.',icb:n===3?'Günlerin art arda. Kaslar ayrıldığı için dinlenmeye zaman kalır.':'6 günde her kas haftada iki kez çalışır.',karma:'5 günde her kas haftada iki kez çalışır, tek bir güne yığılmaz.'}[id]||'Hedefin güç olduğu için squat, bench, deadlift ve press üzerine kurulu.':split(id).n);
 if(p.gear==='salon'){if(t.has('uzunbacak')&&id!=='guc')o.push('Bacakların uzun: squat yerine gövden dik kalan hareketler öne alındı.');if(t.has('kisabacak'))o.push('Bacakların kısa: squat sana rahat gelir.');if(t.has('uzunkol'))o.push(id==='guc'?'Kolların uzun: deadlift sana rahat gelir.':'Kolların uzun: itişte dambıl öne alındı.');if(t.has('kisakol')&&id!=='guc'&&p.lv)o.push('Kolların kısa: yerden deadlift yerine Romanian deadlift seçildi.')}
 if(t.has('agir'))o.push('Barfiks ve şınavın kolay halleri seçildi.');
 if(!p.lv&&n>=5)o.push('Yeni başlıyorsan 3 gün tüm vücut daha iyi toparlatır. Gün azaltmanı öneririm.');
 if(cm&&kg){const b=bmi(kg,cm);if(b>=27&&!p.lv&&p.goal!=='form')o.push(`Vücut kitle indeksin ${nf(b)}. Yağ yakmak istiyorsan hedefi Form yap.`);if(b<18.5&&p.goal==='form')o.push(`Vücut kitle indeksin ${nf(b)}. Hedefi Kas yapmak daha uygun.`)}
 return o}
function options(slot,p,t){for(const k of ['agir','uzunbacak','uzunkol','kisakol'])if(t.has(k)&&!(!p.lv&&slot==='kalca')){const l=D.beden[k]?.[p.gear]?.[slot];if(l)return l}const y=D.yuva[slot];return!p.lv&&y[p.gear+'_yeni']||y[p.gear]||[]}
function round(kg,q,k){const f=(a,m)=>Math.max(m,Math.floor(kg/a)*a);return q==='Dambıl'?kg<10?f(1,2):f(2,0):q==='Halter'||q==='Smith'?f(2.5,k==='biceps'||k==='triceps'?10:20):q==='EZ bar'?f(2.5,10):f(2.5,2.5)}
function exercise(n,rol,p,extra,days,kg,best){const c=D.sema[p.goal][rol],m=find(n),lv=p.lv,s=!lv&&days>4?2:c.set[lv]+(rol==='m'&&lv===1&&extra?1:0),v=m?.q==='Vücut ağırlığı';
 const r=m?.u==='sn'?[20,30,45][lv]:v&&m.k==='sirt'&&n!=='Ters row'?[5,6,8][lv]:v?[8,12,15][lv]:c.tekrar,o=D.kat[n];
 return{id:nid(),n,s,r,kg:o?round(best?.kg>0?best.kg*(1+best.r/30)/(1+(r+2)/30):o[lv]*kg,m?.q,m?.k):0}}
function build(id,p,cm,kg,best={}){const s=split(id),days=[...p.days].sort((a,b)=>a-b),lv=p.lv,t=traits(cm,kg,p),plan=s.gun[days.length]||s.gun[counts(s)[0]].slice(0,days.length),o={};
 plan.forEach((d,i)=>{const used=new Map();for(const y of d.y){const x=y.split(':');if(used.size===6+lv-(!lv&&days.length>4?1:0))break;const l=x[3]?[x[3]]:options(x[0],p,t),a=+x[1],n=l.map((_,j)=>l[(a+j)%l.length]).find(q=>!used.has(q));if(n)used.set(n,x[2])}
  const base=Math.min(kg??60,cm?25*cm/100*cm/100:85),ex=[...used].map(([n,rol])=>exercise(n,rol,p,id==='guc'||days.length<=D.ek,days.length,base,best[n]));
  if(p.goal==='form')ex.push({id:nid(),n:'Tempolu yürüyüş',s:1,r:15,kg:0});o[days[i]]={name:d.ad,color:RENK[d.renk],ex}});return o}
const draft=(id,p,cm,kg,best,extra=[])=>{const k=id||recommend(p);return{title:split(k).ad,why:[...extra,...why(k,p,cm,kg)],prog:build(k,p,cm,kg,best),split:k,notes:{}}};
const BUYUK=['gogus','sirt','omuz','onbacak','arkabacak','kalca','biceps','triceps','karin','baldir'];
function weekly(ps){const n={};for(const e of ps.flatMap(x=>x.ex)){const m=find(e.n);if(m){n[m.k]=(n[m.k]||0)+e.s;for(const y of m.y)n[y]=(n[y]||0)+e.s/2}}return Object.keys(n).length?BUYUK.map(k=>[KAS[k],n[k]||0]):[]}
function starter(name,best){const m=find(name),u=m?.u,kg=m?.k==='kardiyo'?0:!m?20:{Halter:20,Makine:20,Smith:20,'Dambıl':10,Plaka:10,Kablo:15,'EZ bar':15,Kettlebell:12,'Sağlık topu':6}[m.q]??0;return{id:nid(),n:m?.a||name.slice(0,40),s:u==='dk'?1:m?.k==='esneme'?2:3,r:best?.r||(u==='sn'?30:u==='dk'?15:10),kg:best?best.kg:kg}}

/* ---- yazılmış programı okuma ---- */
const WEEK=[['pazartesi|pzt|pts|monday|mon',1],['sali|tuesday|tue',2],['carsamba|wednesday|wed',3],['persembe|thursday|thu',4],['cumartesi|cmt|cts|saturday|sat',6],['cuma|friday|fri',5],['pazar|sunday|sun',7],['sal|cars?|pers?|cum|paz',0]].map(([p,d])=>[`(?:${p})(?![a-z0-9])(?:\\s+gunu\\b)?`,d]),SHORT={sal:2,car:3,cars:3,per:4,pers:4,cum:5,paz:7};
const COUNT=/^(?:(\d{1,2})\s*[.)]?\s*(?:gun|day|antrenman)(?![a-z])|(?:gun|day|antrenman|workout)\s*(?:\d{1,2}|[a-f])(?![a-z0-9]))/;
const GROUPS=new Set('gogus sirt bacak omuz kol ust alt vucut itis cekis push pull leg legs upper lower full body tum chest back shoulder shoulders arm arms biceps bicep triceps tricep karin abs core kalca kanat trapez on baldir ve and gun gunu day antrenmani antrenman workout a b c d guc hipertrofi hacim'.split(' '));
const REST=/^(?:dinlen\w*|off|rest|tatil|bos|mola)(?![a-z])/,words=s=>fold(s).split(/[^a-z0-9']+/).filter(Boolean),harf=s=>(s.match(/\p{L}/gu)||[]).length,buyut=s=>s.charAt(0).toLocaleUpperCase('tr')+s.slice(1);
const son=s=>s.replace(/[:* ]+$/,'');
function headOf(line){const t=line.trim().replace(/^[*#\-•·>[ ]+/,''),f=fold(t),rest=n=>son(t.slice(n).trim().replace(/^[:\-–—.)=/*\] ]+/,''));
 for(const [r,d] of WEEK){const m=f.match(new RegExp('^'+r));if(!m)continue;if(d)return{w:d,rest:rest(m[0].length),strong:true};const a=f.slice(m[0].length).trimStart();if(!a||':-–.'.includes(a[0]))return{w:SHORT[m[0].trim()],rest:rest(m[0].length),strong:true}}
 const c=f.match(COUNT);if(c)return{w:null,rest:rest(c[0].length),strong:true};
 const w=words(t);return w.length&&w.length<=7&&w.every(q=>GROUPS.has(q))&&w.some(q=>q.length>2&&q!=='gun')?{w:null,rest:son(t),strong:false}:null}
const N='(\\d{1,3})(?:\\s*[-–/,]\\s*\\d{1,3}(?!\\s*(?:x|set|kg)))*',SETS=[`(?<![\\d.,])(\\d{1,2})\\s*[x*]\\s*${N}(?:\\s*x\\s*(\\d{1,3}(?:[.,]\\d{1,2})?))?`,`(?<!\\d)(\\d{1,2})\\s*(?:set|seri)[a-z]*\\s*(?:x|\\*|,|of|-|:)?\\s*${N}(?!\\s*kg)`].map(r=>new RegExp(r));
const BACK=/(?<!\d)(\d{1,3})(?:\s*[-–]\s*\d{1,3})?\s*(?:tekrar|reps?)[a-z]*\s*(?:x|\*|,|-)?\s*(\d{1,2})\s*(?:set|seri)[a-z]*/,ONLY=/(?<!\d)(\d{1,2})\s*(?:set|seri)[a-z]*/,TABLE=/(?<=[a-z)])\s+(\d{1,2})\s+(\d{1,3})(?:\s*[-–/]\s*\d{1,3})?(?:\s+(\d{1,3}(?:[.,]\d{1,2})?))?\s*$/,LAST=/(?<=[a-z ]) (\d{1,3}(?:[.,]\d{1,2})?)\s*$/,KG=/(?<![\d.,])(\d{1,3}(?:[.,]\d{1,2})?)\s*(?:kg|kilo)[a-z]*/,TIME=/(?<!\d)(\d{1,3})\s*(sn|saniye|sec|seconds?|dk|dakika|min|minutes?)(?![a-z])/,PAUSE=/(?:\d{1,3}\s*(?:sn|dk|saniye|dakika|sec|min)\.?\s*)?(?:dinlen[a-z]*|rest|ara)(?![a-z]).*$/,NOISE=/(?:@|rpe|rir)\s*\d{1,2}(?:[.,]5)?(?:\s*-\s*\d{1,2})?/;
const dbl=s=>parseFloat(s.replace(',','.'));
function lineOf(raw){let t=raw.replace(/[×✕]/g,'x').replace(/\t/g,' ').replace(/^\s*(?:\d{1,2}\s*[.):]\s*(?=\D)|[-•*·>–—✓☐□]+\s*)+/,''),s=null,r=null,kg=null,sec=false,min=false;
 const cut=x=>{const l=low(t);if(l.length!==t.length)return null;const m=l.match(x);if(m)t=t.slice(0,m.index)+' '+t.slice(m.index+m[0].length);return m};
 cut(PAUSE);cut(NOISE);let a=cut(SETS[0])||cut(SETS[1]),m;const ilk=!!a;
 if(a){s=+a[1];r=+a[2];if(a[3])kg=dbl(a[3])}else if(m=cut(BACK)){r=+m[1];s=+m[2]}
 if(m=cut(KG))kg=dbl(m[1]);if(s===null&&(m=cut(ONLY)))s=+m[1];
 if(s===null&&(m=cut(TABLE))){s=+m[1];r=+m[2];if(m[3])kg=dbl(m[3])}
 if(m=cut(TIME)){r=+m[1];if('dm'.includes(m[2][0]))min=true;else sec=true}
 if(r!==null&&/^\s*(?:sn|saniye|sec)(?![a-z])/.test(low(t)))sec=true;
 if(ilk&&kg===null&&!sec&&!min&&(m=cut(LAST)))kg=dbl(m[1]);
 if(s!==null&&r!==null&&s>=8&&r<=5&&!sec&&!min)[s,r]=[r,s];
 const name=t.replace(/\(([^)]*)\)/g,(_,q)=>{const k=tokens(q);return k.length&&k.every(w=>D.sinif[w])?' '+q+' ':' '}).replace(/\b(?:tekrar|reps?|sn|sets?|kg)\b/gi,' ').replace(/[\s:|=_~–—]+/g,' ').replace(/(?:\s[-x,.+*/])+(?=\s|$)/g,' ').replace(/^[ \-,.*/+;]+|[ \-,.*/+;]+$/g,'');
 return{name,s:s===null?null:clamp(s,1,12),r:r===null?null:clamp(r,1,600),kg,sec,min,counted:s!==null||r!==null}}

/* İsim eşleştirme: iki dildeki yazılışlar D.soz ile ortak sözcüklere iner, sıra önemsizdir. D.sinif ayırt edici sözcüklerdir (alet, açı, duruş, tutuş). */
const kok=w=>{const k=w.length>3&&w.endsWith('s')&&!/(?:ss|us|is)$/.test(w)?w.slice(0,-1):w;return Object.hasOwn(D.yazim,k)?D.yazim[k]:k},parcala=s=>fold(s).replace(/['’`]/g,'').split(/[^a-z0-9]+/).filter(Boolean).map(kok);
const ALET={Halter:'halter','Dambıl':'dambil',Kablo:'kablo',Makine:'makine',Smith:'smith',Kettlebell:'kettlebell','EZ bar':'ez','Direnç lastiği':'lastik',Plaka:'plaka','Vücut ağırlığı':'vucut','Sağlık topu':'saglik'};
let names,exact,SOZ,BIL;
function tokens(s){if(!SOZ){SOZ=new Map();for(const [k,v] of Object.entries(D.soz)){const q=parcala(k).join(' ');if(!SOZ.has(q))SOZ.set(q,v?v.split(' '):[])}BIL=new Set([...SOZ.values()].flat())}
 /* önce alet ve taraf sözcükleri çıkar, kalanlar öbek öbek çevrilir: "front cable raise" = "cable front raise" */
 const o=[],koy=t=>{if(!o.includes(t))o.push(t)},tara=(w,ilk)=>{const k=[];for(let i=0;i<w.length;){let n=Math.min(5,w.length-i),v;for(;n;n--){v=SOZ.get(w.slice(i,i+n).join(' '));if(v&&(!ilk||v.every(t=>'ekip taraf'.includes(D.sinif[t]))))break}if(n)v.forEach(koy);else if(ilk)k.push(w[i]);else koy(w[i]);i+=n||1}return k};
 tara(tara(parcala(s),true),false);return o}
function hazirla(){const n=(i,s)=>{const tok=tokens(s);return{at:i,tok,key:[...tok].sort().join(' '),ham:parcala(s).join('')}};names=LIB.flatMap((m,i)=>[n(i,m.a),n(i,m.e)]);for(const [k,v] of Object.entries(D.es))if(at(v)>=0)names.push(n(at(v),k));
 exact=new Map();for(const k of ['ham','key'])for(const q of names)if(q[k]&&!exact.has(k+q[k]))exact.set(k+q[k],q.at)}
function gap(a,b){if(Math.abs(a.length-b.length)>2)return 9;let p=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){const c=[i];for(let j=1;j<=b.length;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c}return p[b.length]}
function near(a,b){if(a===b)return 1;const x=Math.max(a.length,b.length);if(Math.min(a.length,b.length)>=4&&(a.startsWith(b)||b.startsWith(a))&&Math.abs(a.length-b.length)<=2)return .95;if(x>=8&&gap(a,b)<=2)return .8;if(x>=5&&gap(a,b)<=1)return .85;return 0}
const sinif=t=>D.sinif[t],bos=(n,k)=>!n.tok.some(t=>sinif(t)===k);
/* yazılan ayırt edici sözcük adda geçmiyor ama zaten öyle mi: aleti aynı, ayakta, düz sehpa, iki kol */
const zaten=(t,n)=>t===ALET[LIB[n.at].q]||t==='ayakta'&&bos(n,'poz')||t==='duzsehpa'&&bos(n,'aci')||t==='cift'&&bos(n,'taraf')||t==='donusumlu'||t===LIB[n.at].k||t==='bentover'&&n.tok.includes('row')||t==='halat'&&LIB[n.at].q==='Kablo'||t==='oturarak'&&LIB[n.at].q==='Makine'&&bos(n,'poz');
function puan(q,n){let top=0,eksik=0,ceza=0,esas=0;const kul=new Set();
 for(const t of q){let e=0,j=-1;n.tok.forEach((w,i)=>{if(!!sinif(t)!==!!sinif(w)&&t!==w)return;const v=BIL.has(t)&&BIL.has(w)?+(t===w):near(t,w);if(v>e){e=v;j=i}});
  if(e){top+=e;kul.add(j);if(!sinif(t))esas++}else if(zaten(t,n)){top++;ceza+=.02}else eksik++}
 let fazla=0;n.tok.forEach((w,i)=>{if(kul.has(i))return;if(w===ALET[LIB[n.at].q]||w==='ayakta'||w==='duzsehpa'||w==='cift'||w==='bentover'||w===LIB[n.at].k)ceza+=.03;else{fazla++;ceza+=sinif(w)==='aci'?.2:sinif(w)?.12:.1}});
 if(!esas&&!(q.length===1&&n.tok.length===1))eksik++;if(fazla&&q.length===1)ceza+=.11;
 return top/q.length*(eksik?.75*(1-eksik/(q.length+1)):1)-(eksik?ceza/2:ceza)}
/* kullanıcının bir kez eşlediği adlar: anahtar -> hareket adı */
let EZ={};const anahtar=s=>parcala(s).join(' '),ezber=m=>{EZ=m||{}};
function siraliAdlar(name){if(!names)hazirla();const q=tokens(name);if(!q.length||q.length>10)return[];const ham=parcala(name).join(''),e=exact.get('ham'+ham)??exact.get('key'+[...q].sort().join(' ')),yabanci=q.some(t=>!BIL.has(t)),ez=at(EZ[anahtar(name)]||''),best=new Map();
 for(const n of names){if(!n.tok.length)continue;let v=puan(q,n);if(v<.9&&yabanci&&ham.length>=7&&Math.abs(ham.length-n.ham.length)<=1&&gap(ham,n.ham)<=1)v=.9;if(v>(best.get(n.at)??.2))best.set(n.at,Math.min(v,.99))}
 if(ez>=0){for(const [k,v] of best)if(v===1)best.set(k,.99);best.set(ez,1)}else if(e!==undefined)best.set(e,1);return[...best].sort((a,b)=>b[1]-a[1]||a[0]-b[0])}
const match=name=>siraliAdlar(name)[0]||null;
/* bulunamayan ada en yakın hareketler */
const yakin=(name,n=6)=>siraliAdlar(name).slice(0,n).map(q=>LIB[q[0]].a);
function pieces(l){const f=low(l);if(f.length!==l.length)return[l];const h=SETS.flatMap(r=>[...f.matchAll(new RegExp(r,'g'))]).map(m=>[m.index,m.index+m[0].length]).sort((a,b)=>a[0]-b[0]);if(h.length<2)return[l];
 const o=[];let from=0;for(let i=0;i<h.length-1;i++){let c=h[i][1];const m=f.slice(c).match(/^\s*(?:\d{1,3}(?:[.,]\d+)?\s*)?(?:kg|kilo|tekrar|reps?|sn|saniye)[a-z]*/);if(m)c+=m[0].length;if(c<=h[i+1][0]&&/\p{L}/u.test(f.slice(c,h[i+1][0]))&&c>from){o.push(l.slice(from,c));from=c}}
 o.push(l.slice(from));return o.map(s=>s.replace(/^[ ,;+|]+|[ ,;+|]+$/g,'')).filter(Boolean)}
const SURE=.8;
function gunAdi(ex){const c=new Map();for(const e of ex){const m=find(e.n);if(m)c.set(KAS[m.k],(c.get(KAS[m.k])||0)+e.s)}const t=[...c].sort((a,b)=>b[1]-a[1]).slice(0,2);return!t.length?null:c.size>=5?'Tüm vücut':t.map(q=>q[0]).join(' + ')}
function parse(text){const days=[],notes={},skipped=[],lines=text.split(/[\n;\r]/).map(l=>l.replaceAll('|',' ').trim()).filter(harf),strong=lines.some(l=>headOf(l)?.strong);let cur=null,off=false;
 const ekle=p=>{const x=lineOf(p);if(harf(x.name)<3)return false;const m=match(x.name),sure=!!m&&m[1]>=(x.counted?SURE:.86);if(!sure&&!x.counted)return false;
  const lib=sure?LIB[m[0]]:null,e=starter(lib?lib.a:buyut(x.name.slice(0,40))),u=lib?.u||'tekrar';
  const r=x.r===null?e.r:x.min&&u==='sn'?x.r*60:x.sec&&u==='dk'?Math.max(1,Math.floor(x.r/60)):x.r;
  e.s=x.s??(x.min?1:e.s);e.r=clamp(r,1,600);e.kg=x.kg??(lib?e.kg:0);if(!sure)notes[e.id]='';else if(m[1]<1)notes[e.id]=x.name;
  if(!cur){cur={name:'',w:null,ex:[]};days.push(cur)}cur.ex.push(e);return true};
 const boluk=l=>pieces(l).flatMap(p=>{const c=p.split(/,(?=\s*\p{L})/u);return c.length>1&&c.every(q=>(match(lineOf(q).name)?.[1]||0)>=.86)?c:[p]});
 for(const l of lines){const h=headOf(l);
  if(h&&!(!h.strong&&lineOf(l).counted)){
   if(REST.test(fold(h.rest))){off=true;cur=null;continue}
   if(!h.strong&&strong){if(cur&&!cur.ex.length&&!cur.name)cur.name=h.rest.slice(0,24);continue}
   off=false;const ic=h.strong&&h.rest&&!words(h.rest).every(q=>GROUPS.has(q))&&(lineOf(h.rest).counted||(match(h.rest)?.[1]||0)>=.95);
   cur={name:ic?'':buyut(h.rest).slice(0,24),w:h.w,ex:[]};days.push(cur);if(ic)for(const q of boluk(h.rest))if(!ekle(q))skipped.push(q);continue}
  if(off||REST.test(fold(l)))continue;for(const q of boluk(l))if(!ekle(q))skipped.push(q)}
 const full=days.filter(d=>d.ex.length).slice(0,7);full.forEach((d,i)=>{d.name||=gunAdi(d.ex)||'Antrenman '+'ABCDEFG'[i]});return{days:full,notes,skipped}}
function yazidan(text){const r=parse(text);if(!r.days.length)return null;const free=[...new Set([...spread(r.days.length),1,2,3,4,5,6,7])].filter(w=>!r.days.some(d=>d.w===w)),alinan=new Set(),prog={};
 r.days.forEach((d,i)=>{let w=d.w&&!alinan.has(d.w)?d.w:free.find(q=>!alinan.has(q));if(!w)return;alinan.add(w);prog[w]={name:d.name,color:RL[i%5],ex:d.ex}});
 const why=[`${Object.keys(prog).length} gün, ${r.days.reduce((a,d)=>a+d.ex.length,0)} hareket okundu.`],odd=Object.values(r.notes).filter(q=>!q).length;
 if(odd)why.push(`${odd} hareket kütüphanede yok, yazdığın adla eklendi.`);if(r.skipped.length)why.push('Okunamayan: '+r.skipped.slice(0,4).map(q=>q.slice(0,30)).join(', ')+(r.skipped.length>4?` ve ${r.skipped.length-4} satır daha.`:'.'));
 return{title:'Senin programın',why,prog,notes:r.notes,written:true}}
function wish(text,base){const f=fold(text).replace(/\n/g,' '),has=r=>r.test(f),p={...base};let hit=false,sp=null;const set=(k,v)=>{p[k]=v;hit=true};
 for(const [r,id] of [[/arnold/,'arnold'],[/\bust\b.{0,20}\balt\b|upper.{0,12}lower/,'ustalt'],[/itis|cekis|\bppl\b|push.{0,8}pull/,'icb'],[/tum vucut|full ?body|butun vucut/,'tum'],[/bolgesel|bro ?split|her gun (?:bir|tek|ayri) kas/,'bolge']])if(has(r)){sp=id;hit=true;break}
 const adli=[...new Set(WEEK.filter(q=>q[1]).filter(([r])=>new RegExp('(?<![a-z])'+r).test(f)).map(q=>q[1]))],YZ=['bir','iki','uc','dort','bes','alti'],c=f.match(/([1-7]|bir|iki|uc|dort|bes|alti)\s*(?:gun|day)/)?.[1],n=c&&(+c||YZ.indexOf(c)+1);
 if(adli.length)set('days',adli.slice(0,6));else if(n)set('days',spread(Math.min(n,6)));else if(sp){const k=counts(split(sp));if(!k.includes(p.days.length))p.days=spread(k.filter(q=>q<=5).at(-1))}
 if(has(/yag yak|zayifla|kilo ver|form|definasyon|yag oran/))set('goal','form');else if(has(/\bguc|kuvvet|strength|powerlift/))set('goal','guc');else if(has(/\bkas\b|\bkasl|hacim|buyu|kilo al|hipertrofi/))set('goal','kas');
 if(has(/aletsiz|ekipmansiz|vucut agirligi|alet yok|kalistenik|calisthenics/))set('gear','vucut');else if(has(/dambil|dumbbell|dumbell/))set('gear','dambil');else if(has(/salon|gym/))set('gear','salon');else if(has(/\bevde\b/))set('gear','vucut');
 if(has(/yeni basl|baslangic|ilk kez|hic yapmad|beginner|acemi/))set('lv',0);else if(has(/ileri seviye|ileri duzey|advanced|yillardir/))set('lv',2);else if(has(/orta seviye|orta duzey|intermediate|1 yil|bir yil/))set('lv',1);
 let cm=null,m=f.match(/(?<!\d)(1[4-9]\d|2[01]\d)\s*(?:cm|boy|santim)/);if(m)cm=+m[1];else if(m=f.match(/(?<!\d)([12])[.,](\d\d)(?!\d)/))cm=m[1]*100+ +m[2];
 let kg=+(f.match(/(?<![\d.,])(\d{2,3})\s*(?:kg|kilo(?!metre))/)?.[1]||0);kg=kg>=35&&kg<=250?kg:null;if(cm||kg)hit=true;
 return hit?{split:sp,p,cm,kg}:null}
return{D,LV,HEDEF,YER,split,counts,spread,fits,recommend,traits,build,draft,weekly,starter,parse,yazidan,wish,gunAdi,at,match,yakin,anahtar,ezber}})();
