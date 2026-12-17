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
];
context.document.createTreeWalker = () => { let index = 0; return { nextNode() { return nodes[index++] || null; } }; };
vm.runInContext('plainWords()', context);
assert.equal(nodes[0].nodeValue, 'HTML phần đánh giá tự động');
assert.equal(nodes[1].nodeValue, 'Dùng cách kiểm tra đơn giản hơn');
assert.equal(attributes.value, 'Hạ cấp');
assert.equal(nodes[2].nodeValue, 'P1 HTML ML');
assert.ok(html.includes('<div data-verbatim>'));
assert.ok(html.includes("B('Các phần mới','showChanges()')"));
console.log('PASS presentation: familiar wording, intact HTML, stable filter values, unchanged quotes.');
