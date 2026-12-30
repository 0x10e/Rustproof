// isimler.txt ve yazilar.txt'i web eşleştiricisinde dener: node tools/program/dene.js
const fs=require('fs'),K0=__dirname+'/../../web/';global.window=global;for(const f of ['dil','library','programlar','kur'])eval(fs.readFileSync(K0+f+'.js','utf8'));
const K=window.KUR,L=window.LIBRARY;let n=0,kotu=0;
L.forEach((m,i)=>{for(const s of [m.a,m.e]){const r=K.match(s);if(r?.[0]!==i||r[1]!==1){kotu++;console.log('kendi adı:',s,'->',r&&L[r[0]].a,r?.[1])}}});
for(const [k,v] of Object.entries(window.PROGRAMLAR.es)){const r=K.match(k);if(L[r[0]].a!==v){kotu++;console.log('eş ad:',k,'=',v,'->',L[r[0]].a)}}
for(const l of fs.readFileSync(__dirname+'/isimler.txt','utf8').split(/\r?\n/)){if(!l||l[0]==='#')continue;const [s,v]=l.split(' = ');n++;const e=K.parse('Pazartesi\n'+s+' 3x10'),x=e.days[0]?.ex[0],not=x&&e.notes[x.id]===''?'-':x?.n;if(not!==v){kotu++;console.log(s,'=',v,'->',not)}}
for(const l of fs.readFileSync(__dirname+'/yazilar.txt','utf8').split(/\r?\n/)){if(!l||l[0]==='#')continue;const [q,v]=l.split(' => ');n++;const r=K.parse(q.replaceAll('\\n','\n')),g=(r.days.map(d=>(d.w??'-')+' '+d.name+': '+d.ex.map(e=>(r.notes[e.id]===''?'?':'')+`${e.n} ${e.s}x${e.r} ${e.kg}`).join(', ')).join(' / ')||'-')+(r.skipped.length?' # '+r.skipped.join('; '):'');if(g!==v){kotu++;console.log(q,'\n  beklenen',v,'\n  çıkan   ',g)}}
console.log(n,'ad,',kotu,'yanlış');process.exit(kotu?1:0);
