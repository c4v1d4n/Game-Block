// Səsli müəllim üçün cümlə siyahısı: tətbiqin göstərdiyi mətnlərdən eyni açarla (vkey) yaradılır
const CO=require('./content.js'),fs=require('fs');
const q=fs.readFileSync('quest.js','utf8');
const BAGS=eval('('+q.match(/const BAGS=(\{[\s\S]*?\});/)[1]+')');
const plain=s=>String(s).replace(/\*\*(.+?)\*\*/g,'$1').replace(/<[^>]+>/g,'').replace(/&amp;/g,'&');
const norm=t=>t.replace(/\(\d+\/\d+\)/g,'').replace(/[\p{Extended_Pictographic}\u2600-\u27BF\uFE0F\u200D]/gu,'').replace(/\s+/g,' ').trim();
const vkey=t=>{let h=0x811c9dc5;for(const ch of norm(t)){h^=ch.codePointAt(0);h=Math.imul(h,0x01000193)>>>0}return'v'+h.toString(36)};
const out=new Map();const add=(t,tag)=>{const n=norm(plain(t));if(!n)return;const k=vkey(n);if(!out.has(k))out.set(k,{key:k,text:n,tag})};
const PN={K:'Şah',Q:'Vəzir',R:'Top',B:'Fil',N:'At',P:'Piyada'};
for(const s of CO)for(const m of s.mods)for(const l of m.ls)for(const st of (l.stages||[])){
 if(st.type==='scene')st.steps.forEach(x=>x.say&&add(x.say,x.mood==='happy'?'[excited]':'[warmly]'));
 if(st.type==='intro')add(st.say,'[warmly]');
 if(st.type==='tap'){add(st.q,'[playfully]');add(st.hint,'[gently]');add(st.ok,'[excited]')}
 if(st.type==='match'){add(st.q,'[playfully]');add('Əvvəl fiqura, sonra adına toxun.','[gently]');st.pairs.forEach(p=>add(`Bu — ${PN[p]}.`,'[cheerfully]'));add('Hamısını düzgün birləşdirdin! 🎉','[excited]')}
 if(st.type==='quiz'){add(st.q,'[curious]');if(st.why)add(st.why,'[cheerfully]');if(st.hint)add(st.hint,'[gently]')}}
BAGS.ok.forEach(t=>add(t,'[excited]'));BAGS.no.forEach(t=>add(t,'[gently]'));['Mükəmməl!','Çox yaxşı!','Bacardın!'].forEach(t=>add(t,'[excited]'));
const lines=[...out.values()];fs.writeFileSync(process.argv[2]||'voice_lines.json',JSON.stringify(lines,null,1));console.log(lines.length,'lines',lines.reduce((a,x)=>a+x.text.length,0),'chars');
