/* Isolated DOM geometry/state checks, not browser or font-rendering QA. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../docs/charts.html'), 'utf8');
const payload = html.match(/id="personality-chart-data">([\s\S]*?)<\/script>/)[1];
const script = html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];

function scenario(width, initial) {
  class Node {
    constructor(tag) { this.tag = tag; this.attrs = {}; this.children = []; this.dataset = {}; this.style = {}; this.events = {}; this.textContent = ''; }
    set textContent(value) { this.text = String(value); }
    get textContent() { return this.text; }
    setAttribute(k, v) { this.attrs[k] = String(v); if (k.startsWith('data-')) this.dataset[k.slice(5)] = String(v); }
    getAttribute(k) { return this.attrs[k]; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren(...nodes) { this.children = nodes; }
    addEventListener(k, handler) { this.events[k] = handler; }
    getBoundingClientRect() { return {width}; }
    getBBox() {
      const w = this.textContent.length * 6;
      const anchor = this.attrs['text-anchor'];
      return {x: Number(this.attrs.x || 0) - (anchor === 'end' ? w : anchor === 'middle' ? w / 2 : 0), y: Number(this.attrs.y || 0) - 12, width: w, height: 12};
    }
    querySelectorAll(selector) { return this.children.flatMap(n => n instanceof Node ? [...(n.tag === selector ? [n] : []), ...n.querySelectorAll(selector)] : []); }
  }
  const root = new Node('div');
  const plot = new Node('svg'), sample = new Node('svg');
  const line = new Node('button'), radar = new Node('button');
  line.dataset.view = 'line'; radar.dataset.view = 'radar';
  const fields = {'#personality-chart-data': {textContent: payload}, '.profile-svg': plot, '.sample-svg': sample, '.profile-legend': new Node('div'), '.sample-key': new Node('div')};
  root.querySelector = s => { assert.ok(fields[s], s); return fields[s]; };
  root.querySelectorAll = s => { assert.equal(s, '[data-view]'); return [line, radar]; };
  const saves = [], events = {};
  const window = {openai: {widgetState: {modelContent: {chartView: initial}}, setWidgetState: x => {saves.push(x); return Promise.resolve();}}, addEventListener: (k, fn) => {events[k] = fn;}};
  vm.runInNewContext(script, {
    document: {getElementById: id => {assert.equal(id, 'personality-evidence-charts'); return root;}, createElementNS: (_, tag) => new Node(tag), createElement: tag => new Node(tag), createTextNode: text => ({textContent: text})},
    window, ResizeObserver: class { observe() {} }
  });
  function verify(kind) {
    const paths = plot.querySelectorAll('path').filter(n => n.attrs['data-profile']);
    assert.equal(paths.length, 2);
    assert.equal(paths[0].attrs['data-profile'], 'chatgpt');
    assert.equal(paths[1].attrs['data-profile'], 'claude');
    assert.equal(paths[0].attrs.d.endsWith('Z'), kind === 'radar');
    assert.ok(!paths.some(p => /NaN|undefined/.test(p.attrs.d)));
    assert.equal(plot.querySelectorAll('circle').length, 5);
    assert.equal(plot.querySelectorAll('path').filter(n => n.attrs['data-percent']).length, 5);
    for (const n of plot.querySelectorAll('text')) {
      const box = n.getBBox(); assert.ok(box.x >= -0.01 && box.x + box.width <= width + .01);
    }
    assert.equal(Number(sample.querySelectorAll('path').reduce((sum, n) => sum + Number(n.attrs['data-count']), 0)), 78);
  }
  verify(initial === 'radar' ? 'radar' : 'line');
  assert.equal(saves.length, 0, 'No default state write on load');
  radar.events.click(); verify('radar'); assert.equal(radar.attrs['aria-pressed'], 'true');
  line.events.click(); verify('line'); assert.equal(line.attrs['aria-pressed'], 'true');
  assert.equal(saves.length, 2);
  events['openai:set_globals']({detail: {globals: {widgetState: {modelContent: {chartView: 'radar'}}}}});
  verify('radar'); assert.equal(saves.length, 2, 'Incoming state must not echo a write');
}
for (const width of [320, 360, 720]) for (const initial of ['line', 'radar']) scenario(width, initial);
console.log('6 isolated chart rendering/toggle/state scenarios passed; not browser QA.');
