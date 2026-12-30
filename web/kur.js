/* Program oluşturma mantığı: Builder.kt ve PlanText.kt ile aynı kurallar. Sayfaya dokunmaz. Günler burada 1 (pazartesi) - 7 (pazar). */
window.KUR=(()=>{
const D=window.PROGRAMLAR,LIB=window.LIBRARY,RENK={RED:'kirmizi',BLUE:'mavi',YELLOW:'sari',GREEN:'yesil',BLACK:'siyah'},RL=Object.values(RENK);
const KAS={gogus:'Göğüs',sirt:'Sırt',omuz:'Omuz',trapez:'Trapez',biceps:'Biceps',triceps:'Triceps',onkol:'Ön kol',karin:'Karın',bel:'Bel',kalca:'Kalça',onbacak:'Ön bacak',arkabacak:'Arka bacak',icbacak:'İç bacak',baldir:'Baldır',boyun:'Boyun',tum:'Tüm vücut',kardiyo:'Kardiyo',esneme:'Esneme'};
const LV=[tr('Yeni'),tr('Orta'),tr('İleri')],HEDEF={kas:tr('Kas'),guc:tr('Güç'),form:tr('Form')},YER={salon:tr('Salon'),dambil:tr('Dambıl'),vucut:tr('Aletsiz')};
const lc=s=>String(s).toLocaleLowerCase('tr'),low=s=>lc(s).replace(/[ıçğöşü]/g,c=>'icgosu'['ıçğöşü'.indexOf(c)]),fold=s=>low(s).trim();
const IDX=new Map(LIB.map((x,i)=>[lc(x.a).trim(),i])),at=n=>IDX.get(lc(n).trim())??-1,find=n=>LIB[at(n)];
const nid=()=>'e'+Math.random().toString(36).slice(2,9),nf=n=>Number(n).toLocaleString(INGILIZCE?'en-US':'tr-TR',{maximumFractionDigits:1}),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const bmi=(kg,cm)=>Math.round(kg/(cm/100)/(cm/100)*10)/10;

/* ---- program kurma ---- */
const split=id=>D.tur.find(t=>t.id===id),counts=s=>Object.keys(s.gun).map(Number).sort((a,b)=>a-b);
const spread=n=>[[1],[1,4],[1,3,5],[1,2,4,5],[1,2,3,5,6],[1,2,3,4,5,6]][n-1]||[1,2,3,4,5,6,7];
function inRow(d){let m=0;for(let s=1;s<8;s++){let i=0;while(i<7&&d.includes((s-1+i)%7+1))i++;m=Math.max(m,i)}return m}
function traits(cm,kg,p){const t=new Set();if(cm&&p.span){const k=p.span/cm;if(k>=1.04)t.add('uzunkol');if(k<=.97)t.add('kisakol')}if(cm&&p.leg){const k=p.leg/cm;if(k>=.48)t.add('uzunbacak');if(k<=.43)t.add('kisabacak')}if(cm&&kg&&bmi(kg,cm)>=30)t.add('agir');return t}
const fits=p=>D.tur.filter(t=>t.yer.includes(p.gear)&&(t.gun[p.days.length]||p.days.length===1&&t.id==='tum'));
/* yazıyla istenen tür, yer ve gün sayısı bir araya gelmiyorsa nedeni */
function refuse(id,p){const s=id&&split(id),yer={salon:tr('salonda'),dambil:tr('dambılla'),vucut:tr('aletsiz')}[p.gear];if(s&&!s.yer.includes(p.gear))return tr('{0} programı {1} olmuyor. Başka bir tür dene.',tr(s.ad),yer);
 const c=s?counts(s):[...new Set(D.tur.filter(t=>t.yer.includes(p.gear)).flatMap(counts))].sort((a,b)=>a-b),l=c.length>1?c.slice(0,-1).join(', ')+tr(' ya da ')+c.at(-1):c.join('');
 return c.includes(p.days.length)||p.days.length===1&&(!s||s.id==='tum')?null:tr('{0} haftada {1} gün olur. Gün sayısını değiştir.',s?tr('{0} programı',tr(s.ad)):(w=>w.charAt(0).toUpperCase()+w.slice(1))(tr('{0} program',yer)),l)}
/* Yaş, cinsiyet, süre ve ağrı: Builder.kt ile aynı kurallar */
const genc=p=>!!p.yas&&p.yas<18,yasli=p=>p.yas>=65,kacin=p=>new Set((p.agri||[]).flatMap(k=>D.kacin[k])),yuru=p=>p.sure===30?10:15;
const setSay=(rol,p,extra,days)=>!p.lv&&days>4?2:D.sema[p.goal][rol].set[p.lv]+(rol==='m'&&p.lv===1&&extra?1:0);
const dakika=(l,p)=>5+l.reduce((a,s)=>a+s*2.25+1,0)+(p.goal==='form'?yuru(p):0);
function oran(n,p){const o=D.kat[n]?.[p.lv];if(o===undefined)return null;const f=(p.cins!=='k'?1:['onbacak','arkabacak','kalca','baldir'].includes(find(n)?.k)?.8:.65)*(yasli(p)?.7:genc(p)?.8:p.yas>=50?.85:1);return n==='Destekli barfiks'||n==='Destekli dips'?Math.min(.8,o/f):o*f}
function recommend(p){const n=p.days.length,g=p.goal==='guc'&&p.gear==='salon'&&!p.agri?.length&&!genc(p)&&!yasli(p),id=n<=2?'tum':n===3?(inRow(p.days)>=3&&p.gear!=='vucut'?'icb':g?'guc':'tum'):n===4?(g?'guc':'ustalt'):n===5?'karma':'icb',f=fits(p);return f.some(t=>t.id===id)?id:f[0]?.id||'tum'}
function why(id,p,cm,kg){const o=[],n=p.days.length,t=traits(cm,kg,p),ad=q=>JSON.stringify(picks(id,p,q).map(x=>[...x[1]])),degisti=k=>t.has(k)&&ad(t)!==ad(new Set([...t].filter(q=>q!==k)));
 o.push(id===recommend(p)?{tum:tr('Haftada {0} günde her kası sık çalıştırmanın en iyi yolu tüm vücut.',n),ustalt:tr('4 günde her kas haftada iki kez çalışır, arada dinlenir.'),icb:n===3?tr('Günlerin art arda. Kaslar ayrıldığı için dinlenmeye zaman kalır.'):tr('6 günde her kas haftada iki kez çalışır.'),karma:tr('5 günde her kas haftada iki kez çalışır, tek bir güne yığılmaz.')}[id]||tr('Hedefin güç olduğu için squat, bench, deadlift ve press üzerine kurulu.'):tr(split(id).n));
 if(p.gear==='salon'){if(degisti('uzunbacak'))o.push(tr('Bacakların uzun: squat yerine gövden dik kalan hareketler öne alındı.'));if(t.has('kisabacak')&&!p.agri?.some(k=>k!=='omuz'))o.push(tr('Bacakların kısa: squat sana rahat gelir.'));if(id==='guc'&&t.has('uzunkol')&&!p.agri?.includes('bel'))o.push(tr('Kolların uzun: deadlift sana rahat gelir.'));else if(degisti('uzunkol'))o.push(tr('Kolların uzun: itişte dambıl öne alındı.'));if(degisti('kisakol'))o.push(tr('Kolların kısa: yerden deadlift yerine Romanian deadlift seçildi.'))}
 if(degisti('agir'))o.push(tr('Barfiks ve şınavın kolay halleri seçildi.'));
 const ag=p.agri||[],ps=q=>JSON.stringify(picks(id,q,t).map(x=>[...x[1]])),bs=q=>JSON.stringify(Object.values(build(id,q,cm,kg)).map(w=>w.ex.map(e=>[e.n,e.s])));
 for(const [k,y] of [['diz',tr('Dizin için dizi çok büken squat ve lunge gibi hareketler çıkarıldı.')],['bel',tr('Belin için beli yoran çekiş ve squatlar çıkarıldı.')],['omuz',tr('Omzun için baş üstü itişler ve omzu zorlayan hareketler çıkarıldı.')]])if(ag.includes(k)&&ps(p)!==ps({...p,agri:ag.filter(q=>q!==k)}))o.push(y);
 if(ag.length)o.push(tr('Hareket ağrı yaparsa bırak. Ağrın sürüyorsa doktora görün.'));
 if(genc(p))o.push(tr('18 yaşından küçüksün: ağırlıklar hafif tutuldu. En ağır tek tekrarı deneme, yanında bir antrenör ya da yetişkin olsun.'));else if(yasli(p))o.push(tr('65 yaş ve üstü için hafif başlangıç ve daha kolay hareketler seçildi. Başlamadan önce doktoruna danış.'));else if(p.yas>=50)o.push(tr('50 yaş ve üstü için ağırlıklar daha hafif başlar. Isınmaya 10 dakika ayır.'));
 if(p.cins==='k')o.push(tr('Başlangıç ağırlıkları kadınlara göre ayarlandı.'));
 if(p.sure&&bs(p)!==bs({...p,sure:0}))o.push(tr('Antrenmanlar yaklaşık {0} dakikaya sığsın diye kısaltıldı.',p.sure));
 if(!p.lv&&n>=5)o.push(tr('Yeni başlıyorsan 3 gün tüm vücut daha iyi toparlatır. Gün azaltmanı öneririm.'));
 if(cm&&kg&&!genc(p)){const b=bmi(kg,cm);if(b>=27&&!p.lv&&p.goal!=='form')o.push(tr('Vücut kitle indeksin {0}. Yağ yakmak istiyorsan hedefi Form yap.',nf(b)));if(b<18.5&&p.goal==='form')o.push(tr('Vücut kitle indeksin {0}. Hedefi Kas yapmak daha uygun.',nf(b)))}
 return o}
function options(slot,p,t){const l=olagan(slot,yasli(p)?{...p,lv:0}:p,t);if(!p.agri?.length)return l;const no=kacin(p);return[...l,...(D.yedek[slot]?.[p.gear]||[])].filter(n=>!no.has(n))}
function olagan(slot,p,t){for(const k of ['agir','uzunbacak','uzunkol','kisakol'])if(t.has(k)&&!(!p.lv&&slot==='kalca')){const l=D.beden[k]?.[p.gear]?.[slot];if(l)return l}const y=D.yuva[slot];return!p.lv&&y[p.gear+'_yeni']||y[p.gear]||[]}
function round(kg,q,k){const f=(a,m)=>Math.max(m,Math.floor(kg/a)*a);return q==='Dambıl'?kg<10?f(1,2):f(2,0):q==='Halter'||q==='Smith'?f(2.5,k==='biceps'?10:20):q==='EZ bar'?f(2.5,10):f(2.5,2.5)}
function exercise(n,rol,p,extra,days,kg,best){const c=D.sema[p.goal][rol],m=find(n),lv=p.lv,s=setSay(rol,p,extra,days),v=m?.q==='Vücut ağırlığı';
 const r=m?.u==='sn'?[20,30,45][lv]:v&&/barfiks/i.test(n)?[5,6,8][lv]:v?[8,12,15][lv]:genc(p)||yasli(p)?Math.max(8,c.tekrar):c.tekrar,o=oran(n,p);
 return{id:nid(),n,s,r,kg:o?round(best?.kg>0?(n==='Destekli barfiks'||n==='Destekli dips'?best.kg:Math.min(best.kg*(1+Math.min(best.r,12)/30)/(1+(r+2)/30),best.kg*1.1)):o*kg,m?.q,m?.k):0}}
/* güç programı: art arda iki güne bench ile deadlift düşer, squat tek kalan günde */
function sirala(id,d,plan){if(id!=='guc'||d.length!==3)return plan;const [sq,dl,be]=plan,a=[0,1,2].filter(i=>(d[(i+1)%3]-d[i]+7)%7===1);if(!a.length)return plan;const b=a.length===1?a[0]:a.find(i=>!a.includes((i+2)%3)),q=a.length===1?[be,dl,sq]:[sq,be,dl];return d.map((_,i)=>q[(i-b+3)%3])}
/* her günün hareketleri: ad -> rol. Şablonda sondaki ilk elenir, kalanlar büyükten küçüğe dizilir */
function picks(id,p,t){const s=split(id),days=[...p.days].sort((a,b)=>a-b),lv=p.lv,n=days.length,no=kacin(p);
 return sirala(id,days,s.gun[n]||s.gun[counts(s)[0]].slice(0,n)).map(d=>{const used=new Map();for(const y of d.y){const x=y.split(':');if(used.size===6+lv-(!lv&&n>4?1:0))break;const l=x[3]&&!no.has(x[3])?[x[3]]:options(x[0],p,t),a=+x[1],m=l.map((_,j)=>l[(a+j)%l.length]).find(q=>!used.has(q));if(m)used.set(m,x[2])}
  while(p.sure&&used.size>3&&dakika([...used.values()].map(r=>setSay(r,p,id==='guc'||n<=D.ek,n)),p)>p.sure)used.delete([...used.keys()].at(-1));
  return[d,new Map([...used].sort((a,b)=>'msi'.indexOf(a[1])-'msi'.indexOf(b[1])))]})}
function build(id,p,cm,kg,best={}){const days=[...p.days].sort((a,b)=>a-b),no=kacin(p),o={},base=Math.min(kg??60,cm?25*cm/100*cm/100:85);
 picks(id,p,traits(cm,kg,p)).forEach(([d,used],i)=>{const al=new Set(used.keys()),ex=[...used].map(([n,rol])=>{const az=!(best[n]?.kg>0)&&D.kat[n]&&oran(n,p)*base<16,ad=az&&D.hafif[n]?.find(q=>!al.has(q)&&!no.has(q))||n;al.add(ad);return exercise(ad,rol,p,id==='guc'||days.length<=D.ek,days.length,base,best[ad])});
  while(p.sure&&dakika(ex.map(e=>e.s),p)>p.sure){const m=Math.max(...ex.map(e=>e.s));if(m<=2)break;ex.findLast(e=>e.s===m).s--}
  const ad=d.y.some(s=>no.has(s.split(':')[3]))&&gunAdi(ex)||d.ad;
  if(p.goal==='form')ex.push({id:nid(),n:p.gear==='salon'?'Tempolu yürüyüş':'Açık hava yürüyüşü',s:1,r:yuru(p),kg:0});o[days[i]]={name:ad,color:RENK[d.renk],ex}});return o}
const draft=(id,p,cm,kg,best,extra=[])=>{const k=id||recommend(p);return{title:tr(split(k).ad),why:[...extra,...why(k,p,cm,kg)],prog:build(k,p,cm,kg,best),split:k,notes:{}}};
const BUYUK=['gogus','sirt','omuz','onbacak','arkabacak','kalca','biceps','triceps','karin','baldir'];
function weekly(ps){const n={};for(const e of ps.flatMap(x=>x.ex)){const m=find(e.n);if(m){n[m.k]=(n[m.k]||0)+e.s;for(const y of m.y)n[y]=(n[y]||0)+e.s/2}}return Object.keys(n).length?BUYUK.map(k=>[tr(KAS[k]),n[k]||0]):[]}
function starter(name,best){const m=find(name),u=m?.u,kg=m?.k==='kardiyo'?0:!m?20:{Halter:20,Makine:20,Smith:20,'Dambıl':10,Plaka:10,Kablo:15,'EZ bar':15,Kettlebell:12,'Sağlık topu':6}[m.q]??0;return{id:nid(),n:m?.a||name.slice(0,40),s:u==='dk'?1:m?.k==='esneme'?2:3,r:best?.r||(u==='sn'?30:u==='dk'?15:10),kg:best?best.kg:kg}}

/* ---- yazılmış programı okuma ---- */
const WEEK=[['pazartesi|pzt|pts|monday|mon',1],['sali|tuesday|tue',2],['carsamba|wednesday|wed',3],['persembe|thursday|thu',4],['cumartesi|cmt|cts|saturday|sat',6],['cuma|friday|fri',5],['pazar|sunday|sun',7],['sal|cars?|pers?|cum|paz',0]].map(([p,d])=>[`(?:${p})(?![a-z0-9])(?:\\s+gunu\\b)?`,d]),SHORT={sal:2,car:3,cars:3,per:4,pers:4,cum:5,paz:7};
const COUNT=/^(?:(\d{1,2})\s*[.)]?\s*(?:gun|day|antrenman)(?![a-z])|(?:gun|day|antrenman|workout)\s*(?:\d{1,2}|[a-f])(?![a-z0-9]))/;
const GROUPS=new Set('gogus sirt bacak omuz kol ust alt vucut itis cekis push pull leg legs upper lower full body tum chest back shoulder shoulders arm arms biceps bicep triceps tricep karin abs core glutes quads hamstrings calves kalca kanat trapez on baldir ve and gun gunu day antrenmani antrenman workout a b c d guc hipertrofi hacim'.split(' '));
const REST=/^(?:dinlen\w*|off|rest|tatil|bos|mola)(?![a-z])/,words=s=>fold(s).split(/[^a-z0-9']+/).filter(Boolean),harf=s=>(s.match(/\p{L}/gu)||[]).length,buyut=s=>s.charAt(0).toLocaleUpperCase('tr')+s.slice(1);
const son=s=>s.replace(/[:* ]+$/,'');
function headOf(line){const t=line.trim().replace(/^[*#\-•·>[ ]+/,''),f=fold(t),rest=n=>son(t.slice(n).trim().replace(/^[:\-–—.)=/*\] ]+/,''));
 for(const [r,d] of WEEK){const m=f.match(new RegExp('^'+r));if(!m)continue;if(d)return{w:d,rest:rest(m[0].length),strong:true};const a=f.slice(m[0].length).trimStart();if(!a||':-–.'.includes(a[0]))return{w:SHORT[m[0].trim()],rest:rest(m[0].length),strong:true}}
 const c=f.match(COUNT);if(c)return{w:null,rest:rest(c[0].length),strong:true};
 const w=words(t);return w.length&&w.length<=7&&w.every(q=>GROUPS.has(q))&&w.some(q=>q.length>2&&q!=='gun')?{w:null,rest:son(t),strong:false}:null}
/* PlanText.kt ile aynı desenler: U süre birimi, KGU ağırlık birimi, END sayının bitip ardından kilo gelmediği yer */
const U='sn|saniye|sec(?:onds?)?|dk|dakika|min(?:utes?)?',KGU='kg|kilo|lbs?(?![a-z])|pounds?',NUM='\\d{1,3}(?:[.,]\\d{1,2})?',END=`(?!\\d|[.,]\\d+\\s*(?:${KGU})|\\s*(?:${KGU}))`,N=`(\\d{1,3})${END}(?:\\s*(?:[-–/]\\s*\\d{1,3}|,\\s*[1-3]?\\d)${END}(?!\\s*(?:x|set|seri)))*`,SET='(?:set|seri)[a-z]*\\s*(?:x|\\*|,|of|-|:)?';
const re=(p,f='')=>new RegExp(p,f),TIMED=re(`(?<![\\d.,])(\\d{1,2})\\s*(?:${SET}|x|\\*)\\s*(\\d{1,3}(?:[.,]\\d)?)(?:\\s*[-–/]\\s*\\d{1,3})?\\s*(${U})(?![a-z])`),NAMED=re(`(?<!\\d)(\\d{1,2})\\s*${SET}\\s*${N}(?:\\s*(?:tekrar|reps?)[a-z]*)?`),CROSS=re(`(?<![\\d.,])(\\d{1,2})\\s*[x*]\\s*${N}(\\s*(?:tekrar|reps?)(?![a-z]))?(?:\\s*[x@]\\s*(${NUM})(?!\\d|\\s*%)\\s*(${KGU})?)?`),SETS=[TIMED,NAMED,CROSS];
const BACK=/(?<!\d)(\d{1,3})(?:\s*[-–]\s*\d{1,3})?\s*(?:tekrar|reps?)[a-z]*\s*(?:x|\*|,|-)?\s*(\d{1,2})\s*(?:set|seri)[a-z]*/,ONLYSET=/(?<!\d)(\d{1,2})\s*(?:(?:set|seri)[a-z]*|x(?=\s|$))/,ONLYREP=/(?<!\d)(\d{1,3})(?:\s*[-–]\s*\d{1,3})?\s*(?:tekrar|reps?)(?![a-z])/,TABLE=re(`(?<=[a-z)])\\s+(\\d{1,2})\\s+(\\d{1,3})(?:\\s*[-–/]\\s*\\d{1,3})?(?:\\s+(${NUM}))?\\s*$`),LAST=re(`^[\\s,-]*(${NUM})\\s*$`),KG=re(`(?:(?<!\\d)2\\s*x\\s*)?(?<![\\d.,])(${NUM})\\s*(${KGU})[a-z]*`),AT=re(`@\\s*(${NUM})(?!\\d)()`),TIME=re(`(?<!\\d)(\\d{1,3}(?:[.,]\\d)?)\\s*(${U})(?![a-z])`);
const RESTW=`(?:${NUM}\\s*(?:${U}|s)\\.?\\s*)?(?<![a-z])(?:dinlen[a-z]*|rest|ara|mola)(?![a-z])`,PAUSE=re(`${RESTW}(?:(?!\\d{1,3}(?:[.,]\\d+)?\\s*(?:${KGU}|tekrar|rep))[^)])*`),NOISE=re(`(?:@\\s*)?%\\s*\\d{1,3}|(?:@\\s*)?\\d{1,3}\\s*%(?!\\s*\\d)|(?:@\\s*)?(?:rpe|rir)\\s*@?\\s*\\d{1,2}(?:[.,]5)?(?:\\s*-\\s*\\d{1,2})?|@\\s*(?:10|\\d)(?:[.,]5)?(?!\\d|[.,]\\d|\\s*(?:${KGU}))|(?:son\\s+set[a-z]*\\s+)?drop\\s?sets?(?![a-z])`),MARK=/^\s*(?:\d{1,2}\s*[.):]\s*(?=\D)|[a-g]\d{1,2}\s*[.):-]?\s+(?=[a-z])|[-•*·>–—✓☐□]+\s*|(?:super|giant|bi)[ -]?set\s*(?:\d{1,2}\s*)?(?:[:.-]+\s*|(?=\s|$)))+/,TAIL=re(`^(?:[\\sx@,-]*${NUM}\\s*(?:${KGU})[a-z]*|\\s*(?:tekrar|reps?|${U})(?![a-z])|[\\s,-]*${RESTW})+`);
const dbl=s=>parseFloat(s.replace(',','.')),kilos=(n,u)=>/^(?:lb|po)/.test(u||'')?Math.floor(dbl(n)*.4536*2+.5)/2:dbl(n);
function lineOf(raw){let t=raw.replace(/[×✕]/g,'x').replace(/\t/g,' '),s=null,r=null,kg=null,time=null,min=false,yer=-1,swap=false,m;
 const cut=x=>{const l=low(t);if(l.length!==t.length)return null;const m=l.match(x);if(m)t=t.slice(0,m.index)+' '+t.slice(m.index+m[0].length);return m};
 cut(MARK);cut(PAUSE);while(cut(NOISE));
 const set=()=>{let m;if(m=cut(TIMED)){if(s===null){time=dbl(m[2]);min='dm'.includes(m[3][0])}}else if(m=cut(NAMED)){if(s===null)r=+m[2]}else if(m=cut(CROSS)){if(s===null){r=+m[2];swap=!m[3];yer=m.index;if(m[4])kg=kilos(m[4],m[5])}}return m?+m[1]:null};
 for(let n;(n=set())!==null;)s=(s??0)+n;
 if(s===null&&(m=cut(BACK))){r=+m[1];s=+m[2]}
 while(m=cut(KG)||(kg===null?cut(AT):null))if(kg===null)kg=kilos(m[1],m[2]);
 if(s===null&&(m=cut(ONLYSET)))s=+m[1];if(r===null&&time===null&&(m=cut(ONLYREP)))r=+m[1];
 if(s===null&&r===null&&(m=cut(TABLE))){s=+m[1];r=+m[2];if(m[3])kg=dbl(m[3])}
 if((m=cut(TIME))&&r===null&&time===null){time=dbl(m[1]);min='dm'.includes(m[2][0])}
 if(yer>=0&&kg===null&&(m=t.slice(yer).match(LAST))){kg=dbl(m[1]);t=t.slice(0,yer)}
 if(swap&&s!==null&&r!==null&&s>=8&&r<=5)[s,r]=[r,s];
 if(time!==null)r=Math.floor(time+.5);
 const name=t.replace(/\(([^)]*)\)/g,(_,q)=>{const k=tokens(q);return k.length&&k.every(w=>D.sinif[w])?' '+q+' ':' '}).replace(/\b(?:tekrar|reps?|sn|sets?|kg)\b/gi,' ').replace(/[\s:|=_~–—]+/g,' ').replace(/(?:\s[-x,.+*/])+(?=\s|$)/g,' ').replace(/^[ \-,.*/+;@()]+|[ \-,.*/+;@()]+$/g,'');
 return{name,s:s===null?null:clamp(s,1,12),r:r===null?null:clamp(r,1,600),kg,sec:time!==null&&!min,min:time!==null&&min,time:time===null?0:Math.floor(time*(min?60:1)+.5),counted:s!==null||r!==null}}

/* İsim eşleştirme: iki dildeki yazılışlar D.soz ile ortak sözcüklere iner, sıra önemsizdir. D.sinif ayırt edici sözcüklerdir (alet, açı, duruş, tutuş). */
const kok=w=>{if(Object.hasOwn(D.yazim,w))return D.yazim[w];const k=w.length>3&&w.endsWith('s')&&!/(?:ss|us|is)$/.test(w)?w.slice(0,-1):w;return Object.hasOwn(D.yazim,k)?D.yazim[k]:k},parcala=s=>fold(s).replace(/['’`]/g,'').split(/[^a-z0-9]+/).filter(Boolean).map(kok);
const ALET={Halter:'halter','Dambıl':'dambil',Kablo:'kablo',Makine:'makine',Smith:'smith',Kettlebell:'kettlebell','EZ bar':'ez','Direnç lastiği':'lastik',Plaka:'plaka','Vücut ağırlığı':'vucut','Sağlık topu':'saglik'};
let names,exact,SOZ,BIL;
function tokens(s){if(!SOZ){SOZ=new Map();for(const [k,v] of Object.entries(D.soz)){const q=parcala(k).join(' ');if(!SOZ.has(q))SOZ.set(q,v?v.split(' '):[])}BIL=new Set([...SOZ.values()].flat())}
 /* önce alet ve taraf sözcükleri çıkar, kalanlar öbek öbek çevrilir: "front cable raise" = "cable front raise" */
 const o=[],koy=t=>{if(!o.includes(t))o.push(t)},tara=(w,ilk)=>{const k=[];for(let i=0;i<w.length;){let n=Math.min(5,w.length-i),v;for(;n;n--){v=SOZ.get(w.slice(i,i+n).join(' '));if(v&&(!ilk||(v.length||w[i]!=='on')&&v.every(t=>'ekip taraf'.includes(D.sinif[t]))))break}if(n)v.forEach(koy);else if(ilk)k.push(w[i]);else koy(w[i]);i+=n||1}return k};
 tara(tara(parcala(s),true),false);return o}
function hazirla(){const n=(i,s)=>{const tok=tokens(s);return{at:i,tok,key:[...tok].sort().join(' '),ham:parcala(s).join('')}};names=LIB.flatMap((m,i)=>[n(i,m.a),n(i,m.e)]);for(const [k,v] of Object.entries(D.es))if(at(v)>=0)names.push(n(at(v),k));
 exact=new Map();for(const k of ['ham','key'])for(const q of names)if(q[k]&&!exact.has(k+q[k]))exact.set(k+q[k],q.at)}
/* harf farkı; yan yana iki harfin yer değiştirmesi tek fark sayılır */
function gap(a,b){if(Math.abs(a.length-b.length)>2)return 9;let p=[...Array(b.length+1).keys()],o=p;for(let i=1;i<=a.length;i++){const c=[i];for(let j=1;j<=b.length;j++){c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])c[j]=Math.min(c[j],o[j-2]+1)}o=p;p=c}return p[b.length]}
function near(a,b){if(a===b)return 1;const x=Math.max(a.length,b.length);if(Math.min(a.length,b.length)>=4&&(a.startsWith(b)||b.startsWith(a))&&Math.abs(a.length-b.length)<=2)return .95;if(x>=5&&gap(a,b)<=1)return .85;if(x>=8&&gap(a,b)<=2)return .8;return 0}
/* bilinmeyen sözcük, tek bir en yakını varsa ona düzeltilir: pusdown = pushdown */
let KEL;const duz=new Map();
function yazimDuzelt(w){if(w.length<4||/\d/.test(w))return w;if(!KEL){tokens('');KEL=new Set([...[...SOZ.keys()].flatMap(k=>k.split(' ')),...BIL,...LIB.flatMap(m=>[...parcala(m.a),...parcala(m.e)]),...Object.keys(D.es).flatMap(parcala)].filter(Boolean))}
 if(KEL.has(w))return w;if(duz.has(w))return duz.get(w);let d=3,b=w,n=0;for(const v of KEL){const x=Math.max(v.length,w.length);if(x<5||v.length<4)continue;const g=gap(w,v);if(g>(x>=8?2:1))continue;if(g<d){d=g;b=v;n=1}else if(g===d)n++}
 const o=n===1?b:w;duz.set(w,o);return o}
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
function siraliAdlar(name){if(!names)hazirla();const cig=parcala(name),dogru=cig.map(yazimDuzelt),q=tokens(dogru.join(' ')),oynak=dogru.some((w,i)=>w!==cig[i]);if(!q.length||q.length>10)return[];const ham=parcala(name).join(''),e=exact.get('ham'+ham)??exact.get('key'+[...q].sort().join(' ')),yabanci=q.some(t=>!BIL.has(t)),ez=at(EZ[anahtar(name)]||''),best=new Map();
 for(const n of names){if(!n.tok.length)continue;let v=puan(q,n);if(v<.9&&yabanci&&ham.length>=7&&Math.abs(ham.length-n.ham.length)<=1&&gap(ham,n.ham)<=1)v=.9;if(v>(best.get(n.at)??.2))best.set(n.at,Math.min(v,.99))}
 if(ez>=0){for(const [k,v] of best)if(v===1)best.set(k,.99);best.set(ez,1)}else if(e!==undefined){if(oynak){for(const [k,v] of best)best.set(k,Math.min(v,.98));best.set(e,.99)}else best.set(e,1)}return[...best].sort((a,b)=>b[1]-a[1]||a[0]-b[0])}
const match=name=>siraliAdlar(name)[0]||null;
/* bulunamayan ada en yakın hareketler */
const yakin=(name,n=6)=>siraliAdlar(name).slice(0,n).map(q=>LIB[q[0]].a);
function hits(f){const o=[];for(const h of SETS.flatMap(r=>[...f.matchAll(new RegExp(r,'g'))]).map(m=>[m.index,m.index+m[0].length]).sort((a,b)=>a[0]-b[0]||b[1]-a[1]))if(!o.length||h[0]>=o.at(-1)[1])o.push(h);return o}
function pieces(l){const f=low(l);if(f.length!==l.length)return[l];const h=hits(f);if(h.length<2)return[l];
 const o=[];let from=0;for(let i=0;i<h.length-1;i++){let c=h[i][1];const m=f.slice(c).match(TAIL);if(m)c+=m[0].length;if(c<=h[i+1][0]&&/\p{L}/u.test(f.slice(c,h[i+1][0]))&&c>from){o.push(l.slice(from,c));from=c}}
 o.push(l.slice(from));return o.map(s=>s.replace(/^[ ,;+|]+|[ ,;+|]+$/g,'')).filter(Boolean)}
const emin=n=>match(n)?.[1]||0;
/* "A + B 3x12" ya da "A, B, C": her parça tek başına bir hareketse ayrılır, set yazısı sondaysa hepsine geçer */
function birlikte(p){for(const r of [/\s\+\s*(?=\p{L})/u,/,(?=\s*\p{L})/u]){const c=p.split(r);if(c.length<2||!c.every(q=>emin(lineOf(q).name)>=.86)||emin(lineOf(p).name)===1)continue;
  const z=c.at(-1),f=low(z),h=f.length===z.length?hits(f)[0]:null;return h?c.map(q=>lineOf(q).counted?q:q+' '+z.slice(h[0])):c}return[p]}
const SURE=.8;
function gunAdi(ex){const c=new Map();for(const e of ex){const m=find(e.n);if(m)c.set(KAS[m.k],(c.get(KAS[m.k])||0)+e.s)}const t=[...c].sort((a,b)=>b[1]-a[1]).slice(0,2);return!t.length?null:c.size>=5?'Tüm vücut':t.map(q=>q[0]).join(' + ')}
function parse(text){const days=[],notes={},skipped=[],lines=text.split(/[\n;\r]/).map(l=>l.replaceAll('|',' ').trim()).filter(l=>/\p{L}/u.test(low(l).replace(MARK,''))),strong=lines.some(l=>headOf(l)?.strong);let cur=null,off=false;
 const ekle=p=>{const x=lineOf(p),m=match(x.name);if(harf(x.name)<3&&!(m&&m[1]===1))return false;const sure=!!m&&m[1]>=(x.counted?SURE:.86);if(!sure&&!x.counted)return false;
  const lib=sure?LIB[m[0]]:null,e=starter(lib?lib.a:buyut(x.name.slice(0,40))),u=lib?.u||'tekrar';
  const r=x.r===null?e.r:x.time&&u==='sn'?x.time:x.time&&u==='dk'?Math.max(1,Math.floor((x.time+30)/60)):x.r;
  e.s=x.s??(x.min?1:e.s);e.r=clamp(r,1,600);e.kg=x.kg??(lib?e.kg:0);if(!sure)notes[e.id]='';else if(m[1]<1)notes[e.id]=x.name;
  if(!cur){cur={name:'',w:null,ex:[]};days.push(cur)}cur.ex.push(e);return true};
 const boluk=l=>pieces(l).flatMap(birlikte);
 for(const l of lines){const h=headOf(l);
  if(h&&!(!h.strong&&lineOf(l).counted)){
   if(REST.test(fold(h.rest))){off=true;cur=null;continue}
   if(!h.strong&&strong&&!off){if(cur&&!cur.ex.length&&!cur.name)cur.name=h.rest.slice(0,24);continue}
   off=false;const ic=h.strong&&h.rest&&!words(h.rest).every(q=>GROUPS.has(q))&&(lineOf(h.rest).counted||(match(h.rest)?.[1]||0)>=.95);
   cur={name:ic?'':buyut(h.rest).slice(0,24),w:h.w,ex:[]};days.push(cur);if(ic)for(const q of boluk(h.rest))if(!ekle(q))skipped.push(q);continue}
  if(off){const x=lineOf(l);if(x.counted&&emin(x.name)>=SURE)skipped.push(l);continue}if(REST.test(fold(l)))continue;for(const q of boluk(l))if(!ekle(q))skipped.push(q)}
 const some=days.filter(d=>d.ex.length),full=some.slice(0,7);if(some.length>7)skipped.push(tr('{0} gün (haftada en çok 7)',some.length-7));full.forEach((d,i)=>{d.name||=gunAdi(d.ex)||'Antrenman '+'ABCDEFG'[i]});return{days:full,notes,skipped}}
const GUNLER=['Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi','Pazar'];
/* kütüphanede bulunamayan hareketlerin notu, hepsi bulunduysa boş */
const yokNotu=notes=>{const n=Object.values(notes).filter(q=>!q).length;return n?tr('{0} hareket kütüphanede yok, yazdığın adla eklendi.',n):''};
function yazidan(text){const r=parse(text);if(!r.days.length)return null;const free=[...new Set([...spread(r.days.length),1,2,3,4,5,6,7])].filter(w=>!r.days.some(d=>d.w===w)),alinan=new Set(),prog={},kayan=[];
 r.days.forEach((d,i)=>{let w=d.w&&!alinan.has(d.w)?d.w:free.find(q=>!alinan.has(q));if(!w)return;alinan.add(w);if(d.w&&d.w!==w)kayan.push(tr('{0} iki kez yazılmış, ikincisi {1} gününe kondu.',tr(GUNLER[d.w-1]),tr(GUNLER[w-1])));prog[w]={name:d.name,color:RL[i%5],ex:d.ex}});
 const why=[tr('{0} gün, {1} hareket okundu.',Object.keys(prog).length,r.days.reduce((a,d)=>a+d.ex.length,0))],odd=yokNotu(r.notes);
 if(odd)why.push(odd);why.push(...kayan);if(r.skipped.length)why.push(tr('Okunamayan: ')+r.skipped.slice(0,4).map(q=>q.slice(0,30)).join(', ')+(r.skipped.length>4?tr(' ve {0} satır daha.',r.skipped.length-4):'.'));
 return{title:tr('Senin programın'),why,prog,notes:r.notes,written:true}}
function wish(text,base){const f=fold(text).replace(/\n/g,' '),has=r=>r.test(f),p={...base};let hit=false,sp=null;const set=(k,v)=>{p[k]=v;hit=true};
 for(const [r,id] of [[/arnold/,'arnold'],[/\bust\b.{0,20}\balt\b|upper.{0,12}lower/,'ustalt'],[/itis|cekis|\bppl\b|push.{0,8}pull/,'icb'],[/tum vucut|full[ -]?body|butun vucut/,'tum'],[/bolgesel|bro ?split|body ?part|her gun (?:bir|tek|ayri) kas/,'bolge']])if(has(r)){sp=id;hit=true;break}
 const adli=[...new Set(WEEK.filter(q=>q[1]).filter(([r])=>new RegExp('(?<![a-z])'+r).test(f)).map(q=>q[1]))],YZ=['bir','iki','uc','dort','bes','alti','one','two','three','four','five','six'],c=f.match(/([1-7]|bir|iki|uc|dort|bes|alti|one|two|three|four|five|six)[\s-]*(?:gun|day)/)?.[1],n=c&&(+c||YZ.indexOf(c)%6+1);
 if(adli.length)set('days',adli.slice(0,6));else if(n)set('days',spread(Math.min(n,6)));else if(sp){const k=counts(split(sp));if(!k.includes(p.days.length))p.days=spread(k.filter(q=>q<=5).at(-1))}
 if(has(/yag yak|zayifla|kilo ver|\bform|definasyon|yag oran|fat loss|(?:lose|burn).{0,8}(?:fat|weight)|\blean|cutting/))set('goal','form');else if(has(/\bguc|kuvvet|strength|powerlift/))set('goal','guc');else if(has(/\bkas\b|\bkasl|hacim|buyu|kilo al|hipertrofi|muscle|hypertrophy|bulk/))set('goal','kas');
 if(has(/aletsiz|ekipmansiz|vucut agirligi|alet yok|kalistenik|calisthenics|body ?weight|no equipment|without equipment|no gym/))set('gear','vucut');else if(has(/dambil|dumbbell|dumbell/))set('gear','dambil');else if(has(/salon|gym/))set('gear','salon');else if(has(/\bevde\b|at home/))set('gear','vucut');
 if(has(/yeni basl|baslangic|ilk kez|hic yapmad|beginner|acemi|new to|just start/))set('lv',0);else if(has(/ileri seviye|ileri duzey|advanced|yillardir/))set('lv',2);else if(has(/orta seviye|orta duzey|intermediate|1 yil|bir yil/))set('lv',1);
 let cm=null,m=f.match(/(?<!\d)(1[4-9]\d|2[01]\d)\s*(?:cm|boy|santim)/);if(m)cm=+m[1];else if(m=f.match(/(?<!\d)([12])[.,](\d\d)(?!\d)/))cm=m[1]*100+ +m[2];
 let k=f.match(/(?<![\d.,x])(?<!x )(\d{2,3})\s*(?:kg|kilo(?!metre))([a-z']*)(?!\s*(?:dambil|dumb|plaka|halter|bar|kettle))/),kg=null;if(cm)hit=true;
 if(k&&(k[2].includes('y')||cm!==null||has(/kilom |agirligim|\bboy|i weigh|my weight/)||hit&&!has(/press|bench|squat|deadlift|curl|\brow\b|\bset|tekrar|kaldir|\d\s*x\s*\d/))&&+k[1]>=35&&+k[1]<=250){kg=+k[1];hit=true}
 return hit?{split:sp,p,cm,kg}:null}
return{D,LV,HEDEF,YER,split,counts,refuse,why,spread,fits,recommend,traits,build,draft,weekly,starter,parse,yazidan,wish,gunAdi,yokNotu,at,match,yakin,anahtar,ezber}})();
