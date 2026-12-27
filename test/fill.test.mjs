// The card is written in place from one draw to the next: <ha-card> and what it holds stay, only what changed is written,
// and a node loses its listeners before the card binds it again. Run on minimal DOM stand-ins.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const SOURCE = readFileSync(new URL('../custom_components/school_canteen/frontend/school-canteen-card.js', import.meta.url), 'utf8');

const registry = new Map();
class Node {
  constructor(name, attrs = {}, ...children) {
    Object.assign(this, { nodeType: name === '#text' ? 3 : 1, nodeName: name.toUpperCase(), localName: name, attrs, childNodes: [], live: [] });
    if (name === '#text') this.nodeValue = attrs;
    for (const child of children) this.insertBefore(child, null);
  }
  get attributes() {
    return Object.entries(this.attrs).map(([name, value]) => ({ name, value }));
  }
  get firstChild() {
    return this.childNodes[0] ?? null;
  }
  get nextSibling() {
    return this.parentNode.childNodes[this.parentNode.childNodes.indexOf(this) + 1] ?? null;
  }
  hasAttribute(name) {
    return name in this.attrs;
  }
  getAttribute(name) {
    return this.attrs[name] ?? null;
  }
  setAttribute(name, value) {
    this.attrs[name] = value;
  }
  removeAttribute(name) {
    delete this.attrs[name];
  }
  insertBefore(node, ref) {
    node.remove();
    this.childNodes.splice(ref ? this.childNodes.indexOf(ref) : this.childNodes.length, 0, node);
    node.parentNode = this;
  }
  remove() {
    const all = this.parentNode?.childNodes;
    if (all) all.splice(all.indexOf(this), 1);
    this.parentNode = null;
  }
  addEventListener(type) {
    this.live.push(type);
  }
  removeEventListener(type) {
    this.live.splice(this.live.indexOf(type), 1);
  }
}
const text = (value) => new Node('#text', value);
let next = null;
const context = {
  HTMLElement: class {
    attachShadow() {
      this.shadowRoot = Object.assign(new Node('#root'), { querySelector: () => null, querySelectorAll: () => [], addEventListener() {} });
      return this.shadowRoot;
    }
  },
  CustomEvent: class {},
  customElements: { define: (name, cls) => registry.set(name, cls), get: (name) => registry.get(name) },
  document: { addEventListener() {}, removeEventListener() {}, createElement: () => ({ content: next }) },
  console: { info() {} },
};
context.window = context;
vm.createContext(context);
vm.runInContext(`${SOURCE}\n;globalThis.rcOn = rcOn;`, context);

test('a redraw writes the card in place', () => {
  const card = new (registry.get('school-canteen-card'))();
  if (!card.shadowRoot) card.attachShadow();
  const root = card.shadowRoot;
  const draw = (cls, state, ...more) => {
    next = new Node('#root', {}, new Node('ha-card', { class: cls }, new Node('p', {}, text(state)), ...more));
    card._fill('');
  };
  draw('old', '1');
  const [haCard] = root.childNodes;
  const [line] = haCard.childNodes;
  context.rcOn(line, 'click', () => {});
  haCard.setAttribute('style', 'min-height: 9px');
  draw('new', '2', new Node('b'));
  assert.equal(root.childNodes[0], haCard, '<ha-card> stays');
  assert.equal(haCard.childNodes[0], line, 'and what it holds');
  assert.deepEqual(haCard.attrs, { class: 'new' });
  assert.equal(line.firstChild.nodeValue, '2');
  assert.deepEqual(line.live, [], 'its listener is gone, for the card to bind it again');
  assert.equal(haCard.childNodes.length, 2, 'the new part is there');
  draw('new', '2');
  assert.equal(haCard.childNodes.length, 1, 'then removed');
});
