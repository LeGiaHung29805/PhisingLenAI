// Exercise both entry points in separate page runtimes, with browser-like
// session storage and asynchronous same-origin channel delivery.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '../../01_PROTOTYPE');
const userFile = 'ENG02_Workbench_Demo_2026-12-17.html';
const adminFile = 'ENG02_Admin_Dashboard_2026-12-17.html';
const channels = new Set();
let messages = [];
class Channel {
  constructor(name) { this.name = name; channels.add(this); }
  postMessage(data) {
    for (const peer of channels) {
      if (peer !== this && peer.name === this.name) messages.push(() => {
        if (channels.has(peer)) peer.onmessage?.({ data: structuredClone(data) });
      });
    }
  }
  close() { channels.delete(this); }
}
const flush = () => {
  while (messages.length) {
    const pending = messages;
    messages = [];
    pending.forEach(deliver => deliver());
  }
};
function page(file, storage = new Map(), channel = true) {
  const elements = new Map();
  const get = id => {
    if (!elements.has(id)) elements.set(id, { innerHTML: '', value: '', open: false,
      showModal() { this.open = true; }, close() { this.open = false; }, focus() {} });
    return elements.get(id);
  };
  const context = vm.createContext({ console, assert, Blob, URL, structuredClone,
    setInterval, clearInterval, location: { hash: '', href: file },
    window: { scrollTo() {}, sessionStorage: { getItem: key => storage.get(key),
      setItem: (key, value) => storage.set(key, value) }, BroadcastChannel: channel ? Channel : undefined },
    DOMParser: class { parseFromString() { return { querySelectorAll() { return []; },
      createTreeWalker() { return { nextNode() { return null; } }; } }; } },
    document: { body: { dataset: file === adminFile ? { view: 'admin' } : {} },
      querySelector() { return null; }, getElementById: get },
  });
  const html = fs.readFileSync(path.join(root, file), 'utf8');
  vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
  return { storage, run: code => vm.runInContext(code, context),
    close: () => vm.runInContext('persistShared();sharedChannel?.close()', context) };
}

(async () => {
  let user = page(userFile, new Map(), false);
  await user.run(`(async()=>{
    userSettings.contribute=true;userSettings.remember=true;persistShared();
    loadSample(4);await Promise.resolve();await move(4);
    await commit(1);await commit(0);await commit(0);
    finish('Đã hoàn tất câu hỏi');await Promise.resolve();
    $('fb').value='Lý do khó hiểu';$('fbTarget').value='E01';sendFeedback();
    inputHTML='RAW_HTML_NEVER_SAVE';pending='secret';persistShared();
    assert.equal(records.length,1);assert.equal(cards.length,1);
    openAdminPage();assert.equal(location.href,ADMIN_PAGE);
  })()`);
  const saved = [...user.storage.values()].join('');
  assert.ok(!saved.includes('RAW_HTML_NEVER_SAVE'));
  user.close();
  let admin = page(adminFile, user.storage, false);
  admin.run(`assert.equal(tab,3);assert.equal(records.length,1);
    assert.equal(feedback[0].target,'E01');assert.equal(cards[0][4],'PENDING');
    assert.equal(userSettings.simple,true);receive(0);
    knowledgeActor='REVIEWER';moderate('approve',cards[0][0],'Đã đối chiếu','PENDING');
    knowledgeActor='RELEASER';moderate('publish',cards[0][0],'Đủ căn cứ','APPROVED');
    assert.equal(version5,1);assert.equal(notifyKB,true);openWorkbenchPage()`);
  admin.close();
  user = page(userFile, admin.storage);
  user.run(`assert.equal(tab,0);assert.equal(records.length,1);assert.ok(current.done);
    assert.equal(feedback[0].done,true);assert.equal(cards[0][4],'PUBLISHED');
    assert.equal(userSettings.contribute,true);assert.equal(userSettings.simple,true);
    assert.ok(userView().includes('Hướng dẫn vừa được cập nhật'));
    assert.notEqual(current.lookup,'MATCH');`);
  // New tab starts with no session storage; its handshake receives shared data.
  admin = page(adminFile);
  flush();
  admin.run(`assert.equal(records.length,1);assert.equal(cards[0][4],'PUBLISHED');
    assert.equal(feedback[0].done,true)`);
  await user.run(`(async()=>{
    loadSample(4);await Promise.resolve();await move(4);
    await commit(1);await commit(0);await commit(0);
    finish('Đã hoàn tất câu hỏi');await Promise.resolve();
    assert.equal(current.lookup,'MATCH');assert.equal(current.p,41);
    assert.equal(current.calls.length,0);assert.ok(outcome(current).includes(cards[0][3]));
  })()`);
  flush();
  admin.run(`assert.equal(records.length,2);knowledgeActor='RELEASER';
    moderate('revoke',cards[0][0],'Cần rà soát','PUBLISHED')`);
  flush();
  user.run(`assert.equal(cards[0][4],'REVOKED');assert.equal(current.p,41);
    assert.equal(current.lookup,'REVOKED');assert.ok(outcome(current).includes('đã bị thu hồi'));
    assert.equal(notifyKB,true);notifyKB=false;render();`);
  flush();
  admin.run('assert.equal(notifyKB,false)');
  // Independent simultaneous changes to settings and knowledge are preserved.
  user.run('userSettings.verify=false;persistShared()');
  admin.run(`knowledgeActor='EDITOR';$('proposal').value='Đối chiếu qua kênh chính thức.';updateKB(1)`);
  flush();
  user.run(`assert.equal(state,'Chờ duyệt');assert.equal(userSettings.verify,false)`);
  admin.run(`assert.equal(state,'Chờ duyệt');assert.equal(userSettings.verify,false)`);
  await user.run('deleteRecords(-1)');
  flush();
  admin.run(`assert.equal(records.length,0);assert.equal(feedback.length,1);assert.equal(cards.length,1)`);
  user.close();admin.close();
  console.log('PASS shared session, reload/navigation, live tabs, moderation, feedback, opt-in, notices, deletion.');
})().catch(error => { console.error(error); process.exitCode = 1; });
