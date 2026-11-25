const words = Array.isArray(window.VOCABULARY) ? window.VOCABULARY : [];
const storageKey = 'cet6-nine-issues-progress-v1';
const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
const state = { issue:'all', mode:'learn', index:0, flipped:false, reviewOnly:false, known:new Set(saved.known||[]), review:new Set(saved.review||[]), seen:new Set(saved.seen||[]) };
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const keyOf = w => `${w.issue}:${w.word}`;
const save = () => localStorage.setItem(storageKey, JSON.stringify({known:[...state.known],review:[...state.review],seen:[...state.seen]}));
const clean = s => (s || '').replace(/\s+/g,' ').trim();
function structureDetail(raw){
  let text=clean(raw)
    .replace(/([。！？；])(?=[A-Za-z])/g,'$1 ')
    .replace(/([a-z.!?])(?=[\u4e00-\u9fff])/g,'$1 ')
    .replace(/([\u4e00-\u9fff])(?=[A-Z][a-z])/g,'$1 ')
    .replace(/\s+([,.!?;:])/g,'$1')
    .replace(/\b([A-Z])\.([A-Z])\./g,'$1·$2·');
  const sourceMatches=[...text.matchAll(/[（(]([^()（）]*(?:20\d{2}|四级|六级|阅读|听力|写作)[^()（）]*)[）)]/g)];
  const source=sourceMatches.length?sourceMatches.map(m=>m[1].trim()).join('；'):'';
  text=text.replace(/[（(]([^()（）]*(?:20\d{2}|四级|六级|阅读|听力|写作)[^()（）]*)[）)]/g,' ');
  const matches=[...text.matchAll(/[A-Z][A-Za-z0-9%,'’·\-]*(?:\s+[A-Za-z0-9%,'’·\-]+){4,}[.!?]/g)];
  if(!matches.length)return{notes:clean(text),example:'',translation:'',source};
  const chosen=matches.find(m=>/\b(is|are|was|were|has|have|had|will|would|can|could|may|might|do|does|did|to|of|in|on|for|with)\b/i.test(m[0]))||matches[0];
  const start=chosen.index,end=start+chosen[0].length;
  const example=clean(chosen[0]);
  const after=text.slice(end);
  const chinese=(after.match(/^[\s:：,，-]*([\u4e00-\u9fff][\u4e00-\u9fff\s，。！？；：、0-9%]*[。！？]?)/)||[])[1]||'';
  const notes=clean((text.slice(0,start)+' '+after.replace(chinese,'')).replace(/\s+/g,' '));
  const restore=s=>clean(s).replace(/·/g,'.');
  return{notes:restore(notes),example:restore(example),translation:restore(chinese),source:restore(source)};
}
function filtered(){ let list=state.issue==='all'?words:words.filter(w=>String(w.issue)===state.issue); if(state.reviewOnly) list=list.filter(w=>state.review.has(keyOf(w))); return list; }
function current(){const list=filtered(); if(!list.length)return null; state.index=(state.index+list.length)%list.length; return list[state.index];}
function toast(msg){const el=$('#toast');el.textContent=msg;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),1400)}
function initIssues(){const counts={};words.forEach(w=>counts[w.issue]=(counts[w.issue]||0)+1);$('#allCount').textContent=words.length;$('#issueButtons').innerHTML=Array.from({length:9},(_,i)=>i+1).map(i=>`<button class="issue" data-issue="${i}"><span>第 ${i} 期</span><b>${counts[i]||0}</b></button>`).join('');$$('.issue').forEach(b=>b.onclick=()=>{state.issue=b.dataset.issue;state.index=0;state.reviewOnly=false;$$('.issue').forEach(x=>x.classList.toggle('active',x===b));render()})}
function setField(selector,value,emptyText='原资料未提供'){const el=$(selector);el.textContent=value||emptyText;el.classList.toggle('empty',!value)}
function render(){const list=filtered(),w=current();$('#rangeCount').textContent=`${list.length} 词`;$('#sessionTitle').textContent=state.reviewOnly?'待复习词':state.issue==='all'?'从一个词开始':`第 ${state.issue} 期`;$('#progressText').textContent=list.length?`${state.index+1} / ${list.length}`:'0 / 0';$('#progressBar').style.width=list.length?`${(state.index+1)/list.length*100}%`:'0';if(!w){$('#cardWord').textContent='暂无词汇';$('#cardMeaning').textContent='换一个学习范围试试';renderStats();return}state.flipped=false;$('#wordCard').classList.remove('flipped');$('#cardIssue').textContent=`第 ${w.issue} 期`;$('#cardFrequency').textContent=w.frequency?`考频 ${w.frequency}`:'';$('#cardWord').textContent=w.word;$('#cardMeaning').textContent=w.meaning||'释义待补充';const structured=w.notes!==undefined?w:structureDetail(w.detail||'');setField('#cardNotes',structured.notes);setField('#cardExample',structured.example,'原资料未提供英文例句');setField('#cardTranslation',structured.translation,'原资料未提供例句翻译');$('#cardSource').textContent=structured.source?`来源：${structured.source}`:'';renderStats();if(state.mode==='quiz')renderQuiz();if(state.mode==='list')renderList()}
function renderStats(){const scope=state.issue==='all'?words:words.filter(w=>String(w.issue)===state.issue);const known=scope.filter(w=>state.known.has(keyOf(w))).length,seen=scope.filter(w=>state.seen.has(keyOf(w))).length,review=scope.filter(w=>state.review.has(keyOf(w))).length,p=scope.length?Math.round(known/scope.length*100):0;$('#seenStat').textContent=seen;$('#knownStat').textContent=known;$('#reviewStat').textContent=review;$('#masteryPercent').textContent=p+'%';$('#masteryRing').style.background=`conic-gradient(var(--green) ${p*3.6}deg,#d5dfeb 0)`}
function move(grade){const w=current();if(!w)return;const k=keyOf(w);state.seen.add(k);if(grade==='known'){state.known.add(k);state.review.delete(k);toast('已计入掌握')}else{state.review.add(k);state.known.delete(k);toast('已加入待复习')}save();state.index++;render()}
function speak(){const w=current();if(!w||!('speechSynthesis'in window))return;const u=new SpeechSynthesisUtterance(w.word);u.lang='en-US';u.rate=.86;speechSynthesis.cancel();speechSynthesis.speak(u)}
function shuffle(a){return [...a].sort(()=>Math.random()-.5)}
function renderQuiz(){const list=filtered(),w=current();if(!w)return;$('#quizIssue').textContent=`第 ${w.issue} 期`;$('#quizWord').textContent=w.word;$('#quizFeedback').textContent='';let pool=shuffle(words.filter(x=>x.meaning&&keyOf(x)!==keyOf(w))).slice(0,3);let options=shuffle([w,...pool]);$('#quizOptions').innerHTML=options.map((x,i)=>`<button data-key="${keyOf(x)}">${clean(x.meaning)||'释义待补充'}</button>`).join('');$$('#quizOptions button').forEach(b=>b.onclick=()=>{const ok=b.dataset.key===keyOf(w);$$('#quizOptions button').forEach(x=>{x.disabled=true;if(x.dataset.key===keyOf(w))x.classList.add('correct')});if(!ok){b.classList.add('wrong');state.review.add(keyOf(w));$('#quizFeedback').textContent='已加入待复习词'}else{state.known.add(keyOf(w));state.review.delete(keyOf(w));$('#quizFeedback').textContent='回答正确'}state.seen.add(keyOf(w));save();renderStats();setTimeout(()=>{state.index++;render()},1000)})}
function renderList(){const q=$('#searchInput').value.trim().toLowerCase();const list=filtered().filter(w=>!q||w.word.includes(q)||(w.meaning||'').toLowerCase().includes(q));$('#wordTable').innerHTML=list.slice(0,400).map(w=>`<div class="word-row"><strong>${w.word}</strong><span>${clean(w.meaning)||'释义待补充'}</span><em>第 ${w.issue} 期</em></div>`).join('')||'<div class="word-row"><span>没有匹配词汇</span></div>'}
$$('.tab').forEach(t=>t.onclick=()=>{state.mode=t.dataset.mode;$$('.tab').forEach(x=>x.classList.toggle('active',x===t));$$('.view').forEach(v=>v.classList.remove('active'));$(`#${state.mode}View`).classList.add('active');render()});$('#wordCard').onclick=()=>{$('#wordCard').classList.toggle('flipped');state.flipped=!state.flipped};$('#speakBtn').onclick=speak;$('#knownBtn').onclick=()=>move('known');$('#againBtn').onclick=()=>move('again');$('#reviewBtn').onclick=()=>{state.reviewOnly=true;state.index=0;render();toast('正在练待复习词')};$('#searchInput').oninput=renderList;$('#resetBtn').onclick=()=>{if(confirm('确定清空当前浏览器里的学习进度吗？')){localStorage.removeItem(storageKey);state.known.clear();state.review.clear();state.seen.clear();render()}};document.addEventListener('keydown',e=>{if(e.target.matches('input'))return;if(e.code==='Space'){e.preventDefault();$('#wordCard').click()}if(e.key==='ArrowRight'){state.index++;render()}if(e.key==='ArrowLeft'){state.index--;render()}});$('#todayDate').textContent=new Intl.DateTimeFormat('zh-CN',{month:'short',day:'numeric'}).format(new Date());initIssues();render();
