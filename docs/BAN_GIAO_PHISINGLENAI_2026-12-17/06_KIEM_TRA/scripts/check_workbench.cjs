// Offline regression of actual Workbench functions. No browser/user data/network.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(process.argv[2] ? path.resolve(process.argv[2]) : path.join(__dirname, '../../01_PROTOTYPE/ENG02_Workbench_v4.1.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements = new Map();
const get = id => {
  if (!elements.has(id)) elements.set(id, {
    innerHTML: '', value: '', open: false, scrollTop: 0,
    showModal() { if (this.open) throw Error('dialog already open'); this.open = true; },
    close() { this.open = false; }, focus() {},
  });
  return elements.get(id);
};
const context = vm.createContext({
  console, assert, Blob, URL, structuredClone, setInterval, clearInterval,
  DOMParser: class { parseFromString() { return { querySelectorAll() { return []; }, createTreeWalker() { return { nextNode() { return null; } }; } }; } },
  location: { hash: '' }, window: { scrollTo() {} },
  document: { getElementById: get, querySelector() { return null; } },
});
vm.runInContext(script, context);
vm.runInContext(`
(async()=>{
function fixture(id='TEST-1') {return {
 id, sample:4, p:41, a:[[3,1],[2,0],[5,0]], q:[3,2,5], stage:5,
 reason:'Đã hoàn tất câu hỏi', kb:12, types:[], ev:[['Hostname','s.example']],
 labels:[], mode:'B1', coverage:'Chỉ có URL', calls:[], done:true
}}
// Dialog handoff and every generated inline handler must compile.
settingsDialog(); hax(); settingsDialog();
for(const match of $('pop').innerHTML.matchAll(/onchange="([^"]+)"/g)) new Function(match[1]);
assert.ok($('pop').innerHTML.includes("userSettings['verify']"));
assert.ok(userView().includes('Tùy chọn'));
assert.equal(route({p:85}), 'EXPLAIN_ONLY');
assert.equal(route({p:null}), 'CONTEXT_ONLY');
assert.equal(route({p:34}), 'SKIP');
assert.equal(route({p:35}), 'VERIFY');
userSettings.contribute=true;userSettings.remember=true;let f=fixture(); sync(f); assert.equal(f.calls.length,1); sync(f); assert.equal(f.calls.length,1);
assert.equal(f.p,41); assert.equal(f.lookup,'MISS');
let noExplain=fixture('OFF'); userSettings.explain=false; sync(noExplain); assert.equal(noExplain.calls.length,0);
userSettings.explain=true;
let beforeCards=cards.length;userSettings.contribute=false;userSettings.remember=false;let noLearn=fixture('NO-LEARN');
noLearn.a=[[1,1],[2,0],[5,0]];sync(noLearn);assert.equal(cards.length,beforeCards);userSettings.contribute=true;userSettings.remember=true;
// Publishing is usable only for new pinned sessions; revocation also blocks old output.
let card=cards[0];knowledgeActor='EDITOR';moderate('approve',card[0],'Đã đối chiếu','PENDING');assert.equal(card[4],'PENDING');knowledgeActor='REVIEWER';moderate('approve',card[0],'Đã đối chiếu','PENDING');assert.equal(card[4],'APPROVED');knowledgeActor='RELEASER';moderate('publish',card[0],'Đủ nguồn minh họa','APPROVED');assert.equal(card[4],'PUBLISHED');
let match=fixture('MATCH');sync(match);assert.equal(match.lookup,'MATCH');assert.equal(match.calls.length,0);
assert.ok(outcome(match).includes(card[3]));
moderate('revoke',card[0],'Cần rà soát lại','PUBLISHED');assert.equal(card[4],'REVOKED');assert.ok(outcome(match).includes('đã bị thu hồi'));
let revoked=fixture('REVOKED');sync(revoked);assert.notEqual(revoked.lookup,'MATCH');
// Feedback stays granular, with opt-in concise preference for later cases.
current=fixture('FB');current.sample=3;current.p=12;current.template='';
$('fb').value='Lý do khó hiểu';$('fbTarget').value='E01';sendFeedback();
assert.equal(feedback[0].target,'E01');assert.equal(userSettings.simple,true);assert.equal(current.p,12);let feedbackCount=feedback.length;sendFeedback();assert.equal(feedback.length,feedbackCount);
userSettings.contribute=false;userSettings.remember=false;userSettings.simple=false;current=fixture('FB-OFF');sendFeedback();assert.equal(userSettings.simple,false);
let evidenceHtml=reasons(fixture());assert.ok(evidenceHtml.includes('E01 · Tên miền'));
// Skip and EXPLAIN_ONLY never consume a new reservation.
let skip=fixture('SKIP');skip.reason='Đã bỏ qua';sync(skip);assert.equal(skip.calls.length,0);
let high=fixture('HIGH');high.p=94;sync(high);assert.equal(high.calls.length,0);
userSettings.verify=false;inputURL='https://fresh.example';inputHTML='';demoPick=false;start();assert.equal(current.limit,0);assert.equal(current.p,null);assert.equal(current.simple,false);
// Exercise every sample dialogue, including review/edit of the last answer.
userSettings.verify=true;userSettings.explain=true;userSettings.contribute=false;
for(let index=0;index<samples.length;index++){
 loadSample(index);await Promise.resolve();let c=current,p=c.p;
 assert.equal(c.stage,2);assert.equal(c.q.length,Math.min(c.limit,samples[index][7].length));
 if(c.limit){await move(3);await move(4);let count=c.q.length;
  for(let i=0;i<count;i++)await commit(1);
  assert.equal(c.done,false);assert.ok(promptBox(c).includes('Xác nhận và xem lời khuyên'));
  revise(count-1);await commit(0);assert.equal(c.a[count-1][1],0);
  finish('Đã hoàn tất câu hỏi');await Promise.resolve();assert.equal(c.done,true);
  let saved=JSON.stringify(c.a);await commit(1);revise(0);assert.equal(JSON.stringify(c.a),saved);
 }else{finish('Dừng sớm');await Promise.resolve();assert.equal(c.calls.length,0)}
 assert.equal(c.p,p);assert.equal(c.stage,5);assert.ok(!review().includes('undefined'));
}
// Explain simulation mode is pinned at assessment creation, not changed by admin later.
mode5=1;loadSample(4);await Promise.resolve();let pinned=current;mode5=2;
await move(4);await commit(1);await commit(0);await commit(0);finish('Đã hoàn tất câu hỏi');await Promise.resolve();
assert.equal(pinned.status5,'Quá thời gian · dùng mẫu');assert.equal(pinned.calls.length,1);
mode5=0;
// Separate remembering presentation from contributing aggregated cards.
userSettings.remember=true;userSettings.contribute=false;userSettings.simple=false;
current=fixture('REMEMBER-ONLY');$('fb').value='Lý do khó hiểu';$('fbTarget').value='RESULT';sendFeedback();assert.equal(userSettings.simple,true);
// Free text never writes an unconfirmed fact, including secrets and ambiguity.
loadSample(4);await Promise.resolve();await move(4);let before=current.a.length;
confirmText('mã OTP 123456');assert.equal(pending,'secret');assert.equal(current.a.length,before);
confirmText('tôi chưa chắc');assert.equal(pending,2);assert.equal(current.a.length,before);
await commit(2);assert.equal(current.a[0][1],2);
// Knowledge transitions must respect both role and state.
state='Nháp';knowledgeActor='EDITOR';$('proposal').value='Đối chiếu đơn qua ứng dụng bạn đã dùng.';updateKB(1);assert.equal(state,'Chờ duyệt');
updateKB(2);assert.equal(state,'Chờ duyệt');knowledgeActor='REVIEWER';updateKB(2);assert.equal(state,'Đã duyệt');
updateKB(3);assert.equal(release,12);knowledgeActor='RELEASER';updateKB(3);assert.equal(release,13);assert.equal(notifyKB,true);
updateKB(4);assert.equal(release,12);assert.equal(state,'Nháp');
// Every admin screen/subscreen should render using the same runtime as users.
for(let i=0;i<adminNames.length;i++){adminGo(i);assert.ok($('root').innerHTML.includes(adminNames[i]));}
for(let s=0;s<3;s++)mon(s);for(let v=0;v<4;v++)mon(2,v);
adminGo(4);for(let t=0;t<3;t++){tab5=t;render();assert.ok($('root').innerHTML.length>100)}
// Delete only in the isolated in-memory test; keep the consumed explain budget.
records=[f,fixture('DELETE-2')];current=f;let savedBudget=ledger5.get(f.id);
confirmDeletion(0);await deleteRecords(0);assert.equal(records.length,1);assert.equal(current,null);assert.equal(ledger5.get(f.id),savedBudget);
confirmDeletion(-1);await deleteRecords(-1);assert.equal(records.length,0);assert.ok(historyPage().includes('Chưa có lượt kiểm tra nào'));
console.log('Workbench regression passed: settings, dialog, routes, budget, opt-out, MATCH/revoke, feedback, evidence, skip.');
})()
`, context).catch(error => { console.error(error); process.exitCode = 1; });
