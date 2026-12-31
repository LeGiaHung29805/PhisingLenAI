// Checks for presentation-only behavior that cannot be covered by the bare DOM stub.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = path.resolve(__dirname, '../../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html');
const html = fs.readFileSync(file, 'utf8');
const items = new Map();
const context = vm.createContext({
  location: { hash: '' },
  document: { getElementById(id) { if (!items.has(id)) items.set(id, { innerHTML: '' }); return items.get(id); } },
});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
const attributes = {};
const option = { tagName: 'OPTION', value: 'Hạ cấp', closest() { return false; },
  hasAttribute(name) { return Object.hasOwn(attributes, name); }, setAttribute(name, value) { attributes[name] = value; } };
const nodes = [
  { nodeValue: 'HTML ML', parentElement: { closest() { return false; } } },
  { nodeValue: 'Hạ cấp', parentElement: option },
  { nodeValue: 'P1 HTML ML', parentElement: { closest() { return true; } } },
  { nodeValue: 'tab.example', parentElement: { closest() { return true; } } },
];
context.document.createTreeWalker = () => { let index = 0; return { nextNode() { return nodes[index++] || null; } }; };
vm.runInContext('plainWords()', context);
assert.equal(nodes[0].nodeValue, 'HTML phần đánh giá tự động');
assert.equal(nodes[1].nodeValue, 'Dùng cách kiểm tra đơn giản hơn');
assert.equal(attributes.value, 'Hạ cấp');
assert.equal(nodes[2].nodeValue, 'P1 HTML ML');
assert.equal(nodes[3].nodeValue, 'tab.example');
const historyMarkup = vm.runInContext("records=[{host:'tab.example',tm:'09:00:00',sample:-1,stage:2,done:false}]; historyPage()", context);
assert.ok(historyMarkup.includes('<strong id="history-host-0" data-verbatim>tab.example</strong>'));
assert.ok(html.includes('<div data-verbatim>'));
assert.ok(!html.includes("B('Các phần mới','showChanges()')"));
for (const removedCopy of ['Bản thử ngoại tuyến', 'Dữ liệu mô phỏng', '6 ca mô phỏng']) {
  assert.ok(!html.includes(removedCopy));
}
console.log('PASS presentation: professional copy, intact HTML, stable filter values, unchanged quotes.');
