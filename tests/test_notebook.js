// Isolated interaction-logic checks, not a browser or rendered-layout test.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const page = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const catalog = JSON.parse(fs.readFileSync(path.join(root, 'research/catalog.json'), 'utf8'));
const cards = catalog.sources.map(s => ({dataset:{group:s.group}, hidden:false}));
const buttons = ['All', 'Human personality', 'AI measurement', 'AI engineering'].map(group => ({dataset:{filter:group}, attrs:{}, setAttribute(k,v){this.attrs[k]=v;}}));
const filter = {hidden:true, querySelectorAll:()=>buttons, addEventListener:(name,fn)=>{filter[name]=fn;}};
const status = {textContent:''};
const listeners = {};
const document = {getElementById:id=>id==='research-filter'?filter:status, querySelectorAll:()=>cards, addEventListener:(name,fn)=>{listeners[name]=fn;}};
const location = {hash:''};
const context = vm.createContext({document, location, addEventListener:(name,fn)=>{listeners[name]=fn;}});
vm.runInContext(page.match(/<script>([\s\S]*?)<\/script>/)[1], context);
assert.equal(filter.hidden, false);
for (const [index, count] of [[1,5],[2,3],[3,1],[0,9]]) {
  filter.click({target:{closest:()=>buttons[index]}});
  assert.equal(cards.filter(c=>!c.hidden).length, count);
  assert.equal(status.textContent, 'Showing '+count+' references');
  assert.equal(buttons.filter(b=>b.attrs['aria-pressed']==='true').length, 1);
}
filter.click({target:{closest:()=>buttons[3]}});
listeners.click({target:{closest:()=>({getAttribute:()=> '#source-ipip'})}});
assert.equal(cards.filter(c=>!c.hidden).length, 9);
filter.click({target:{closest:()=>buttons[3]}});
location.hash = '#source-ipip';
listeners.hashchange();
assert.equal(cards.filter(c=>!c.hidden).length, 9);
console.log('Seven isolated notebook interaction scenarios passed; browser rendering remains separate.');
