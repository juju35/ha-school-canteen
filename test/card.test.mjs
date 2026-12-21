// Card tests: the card file runs in a VM with minimal DOM stand-ins, then its rendered HTML is checked.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const ROOT = new URL('..', import.meta.url);
const SOURCE = readFileSync(new URL('custom_components/school_canteen/frontend/school-canteen-card.js', ROOT), 'utf8');
const MANIFEST = JSON.parse(readFileSync(new URL('custom_components/school_canteen/manifest.json', ROOT), 'utf8'));

function load() {
  const registry = new Map();
  class FakeShadow {
    constructor() {
      this.innerHTML = '';
      this.listeners = {};
    }
    querySelector(selector) {
      const cls = selector.replace('.', '');
      if (!this.innerHTML.includes(`class="${cls}"`)) return null;
      return { addEventListener: (_type, fn) => (this.listeners[cls] = fn) };
    }
  }
  class HTMLElement {
    attachShadow() {
      this.shadowRoot = new FakeShadow();
      return this.shadowRoot;
    }
    appendChild() {}
    dispatchEvent() {}
  }
  const context = {
    HTMLElement,
    CustomEvent: class {},
    customElements: { define: (name, cls) => registry.set(name, cls), get: (name) => registry.get(name) },
    document: { addEventListener() {}, removeEventListener() {}, createElement: () => ({ addEventListener() {} }) },
    console: { info() {} },
    Intl,
    Date,
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(SOURCE, context);
  return { context, registry };
}

const meal = (date, main, extra = {}) => ({
  date,
  starter: 'Carrot salad',
  main,
  side: 'Rice',
  dairy: 'Yoghurt',
  dessert: 'Fruit',
  snack: 'Bread',
  labels: ['organic', 'eu_dairy'],
  served: true,
  closed_reason: null,
  ...extra,
});

function hass({ today, next, week = [], language = 'en', dark = false }) {
  return {
    locale: { language },
    themes: { darkMode: dark },
    devices: { d: { name: 'Sunny Hill School' } },
    entities: {
      'sensor.t': { entity_id: 'sensor.t', platform: 'school_canteen', translation_key: 'today', device_id: 'd' },
      'sensor.n': { entity_id: 'sensor.n', platform: 'school_canteen', translation_key: 'next', device_id: 'd' },
    },
    states: {
      'sensor.t': { state: today.main || 'unknown', attributes: { ...today, week } },
      'sensor.n': { state: next.main, attributes: next },
    },
  };
}

function render(type, h, config = {}) {
  const { registry } = load();
  const card = new (registry.get(type))();
  card.setConfig(config);
  card.hass = h;
  return card;
}

const TODAY = meal('2027-03-11', 'Chicken curry');
const NEXT = meal('2027-03-12', 'Breaded fish', { labels: ['sustainable'] });

test('version matches the manifest', () => {
  assert.match(SOURCE, new RegExp(`SCHOOL_CANTEEN_CARD_VERSION = '${MANIFEST.version.replaceAll('.', '\\.')}'`));
});

test('every language has every string, with the same placeholders', () => {
  const { context } = load();
  const strings = vm.runInContext('STRINGS', context);
  const keys = Object.keys(strings.en).sort();
  for (const lang of ['fr', 'de', 'es', 'it', 'nl', 'pt', 'pt-BR', 'pl', 'sr', 'sr-Latn', 'ro', 'da', 'sv', 'bg', 'ru', 'uk', 'hu', 'sk', 'cs', 'sl', 'lv', 'el']) {
    assert.deepEqual(Object.keys(strings[lang]).sort(), keys, lang);
    for (const key of keys) {
      assert.ok(strings[lang][key].trim(), `${lang}.${key}`);
      assert.deepEqual(strings[lang][key].match(/\{\w+\}/g), strings.en[key].match(/\{\w+\}/g), `${lang}.${key}`);
    }
  }
});

test('today and tomorrow side by side, with the courses and labels', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT })).shadowRoot.innerHTML;
  assert.match(html, /class="day today"/);
  assert.match(html, /class="day tomorrow"/);
  assert.match(html, /Chicken curry/);
  assert.match(html, /Breaded fish/);
  assert.match(html, /Sunny Hill School/);
  assert.match(html, /Lunch today/);
  assert.match(html, />Organic</);
  assert.match(html, />EU</);
  assert.match(html, />Sustainable</);
  assert.match(html, /class="steam/);
});

test('the entity is found on its own when not configured', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT }), {}).shadowRoot.innerHTML;
  assert.match(html, /Chicken curry/);
});

test('a day without lunch shows the reason, no steam', () => {
  const today = { date: '2027-03-10', served: false, closed_reason: 'Public holiday', labels: [] };
  const html = render('school-canteen-card', hass({ today, next: TODAY })).shadowRoot.innerHTML;
  assert.match(html, /No lunch today/);
  assert.match(html, /class="day today closed"/);
  assert.match(html, /Public holiday/);
  assert.doesNotMatch(html, /class="steam/);
});

test('the snack can be hidden', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT }), { show_snack: false }).shadowRoot.innerHTML;
  assert.doesNotMatch(html, />Bread</);
});

test('the week strip, then the grid on click, closed by a click elsewhere', () => {
  const week = [TODAY, NEXT, { date: '2027-03-13', served: false, closed_reason: 'Holiday' }];
  const card = render('school-canteen-card', hass({ today: TODAY, next: NEXT, week }));
  let html = card.shadowRoot.innerHTML;
  assert.match(html, /class="d is-today"/);
  assert.match(html, /class="d is-next"/);
  assert.match(html, /class="d off"/);
  assert.doesNotMatch(html, /wk grid/);
  card.shadowRoot.listeners['grid-toggle']({ stopPropagation() {} });
  html = card.shadowRoot.innerHTML;
  assert.match(html, /wk grid/);
  assert.match(html, /Holiday/);
  card._onOutside({ composedPath: () => [] });
  assert.doesNotMatch(card.shadowRoot.innerHTML, /wk grid/);
});

test('mini card: today and the next day in the header, expands to the full card', () => {
  const card = render('school-canteen-mini-card', hass({ today: TODAY, next: NEXT }));
  let html = card.shadowRoot.innerHTML;
  assert.match(html, /Today: Chicken curry/);
  assert.match(html, /Friday: Breaded fish/);
  assert.doesNotMatch(html, /class="two"/);
  assert.equal(card.getCardSize(), 2);
  card.shadowRoot.listeners.expand({ stopPropagation() {} });
  html = card.shadowRoot.innerHTML;
  assert.match(html, /class="two"/);
  assert.equal(card.getCardSize(), 6);
});

test('weekend: Monday and Tuesday side by side, next week in the strip', () => {
  const monday = meal('2027-03-15', 'Lentil balls');
  const tuesday = meal('2027-03-16', 'Breaded fish');
  const saturday = { date: '2027-03-13', served: false, closed_reason: null, labels: [] };
  const h = hass({ today: saturday, next: { ...monday, upcoming: [monday, tuesday] }, week: [monday, tuesday] });
  const html = render('school-canteen-card', h).shadowRoot.innerHTML;
  assert.match(html, /<div class="eye">Monday<\/div>/);
  assert.match(html, /<div class="eye">Tuesday<\/div>/);
  assert.match(html, /Lentil balls/);
  assert.match(html, /Breaded fish/);
  assert.doesNotMatch(html, /class="day today closed"/);
  assert.match(html, />Next week</);
  assert.match(html, /class="d is-today"/);
  assert.match(html, /class="d is-next"/);
  const mini = render('school-canteen-mini-card', h).shadowRoot.innerHTML;
  assert.match(mini, /Monday: Lentil balls/);
  assert.match(mini, /Tuesday: Breaded fish/);
});

test('holidays: the next lunch goes by its date, never as tomorrow', () => {
  const closed = (date) => ({ date, served: false, closed_reason: 'Holidays', labels: [] });
  const next = meal('2027-01-05', 'Omelette');
  const week = [closed('2026-12-21'), closed('2026-12-22')];
  const h = hass({ today: week[0], next, week });
  const html = render('school-canteen-card', h).shadowRoot.innerHTML;
  assert.doesNotMatch(html, /Tomorrow/);
  assert.match(html, /<div class="eye">Tue, Jan 5<\/div>/);
  assert.match(render('school-canteen-mini-card', h).shadowRoot.innerHTML, /Tue, Jan 5: Omelette/);
  // Nothing published after the holidays: tomorrow is a day off, with the reason.
  const none = render('school-canteen-card', hass({ today: week[0], next: {}, week })).shadowRoot.innerHTML;
  assert.match(none, /Tomorrow · Tue<\/div><div class="main">Holidays/);
  // A Saturday in the holidays: the dates too.
  const saturday = hass({ today: closed('2026-12-26'), next: { ...next, upcoming: [next] } });
  assert.match(render('school-canteen-card', saturday).shadowRoot.innerHTML, /<div class="eye">Tue, Jan 5<\/div>/);
});

test('Friday: the next lunch is Monday, not tomorrow', () => {
  const html = render('school-canteen-card', hass({ today: NEXT, next: meal('2027-03-15', 'Lentil balls') })).shadowRoot.innerHTML;
  assert.doesNotMatch(html, /Tomorrow/);
  assert.match(html, /<div class="eye">Monday<\/div>/);
});

test('weekday: the strip is this week', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT, week: [TODAY, NEXT] })).shadowRoot.innerHTML;
  assert.match(html, />This week</);
});

test('French, and the night scene with a dark theme', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT, language: 'fr', dark: true })).shadowRoot.innerHTML;
  assert.match(html, /Déjeuner aujourd&#39;hui/);
  assert.match(html, />Bio</);
  assert.match(html, /jeu\./);
  assert.match(html, /<ha-card class="night/);
});

test('illustration_theme forces the scene', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT, dark: true }), { illustration_theme: 'day' }).shadowRoot.innerHTML;
  assert.match(html, /<ha-card class="">/);
});

test('missing entity: a clear error', () => {
  const html = render('school-canteen-card', hass({ today: TODAY, next: NEXT }), { entity: 'sensor.gone' }).shadowRoot.innerHTML;
  assert.match(html, /Entity not found: sensor\.gone/);
});

test('text from the portal is escaped', () => {
  const html = render('school-canteen-card', hass({ today: meal('2027-03-11', '<img src=x onerror=alert(1)>'), next: NEXT })).shadowRoot.innerHTML;
  assert.doesNotMatch(html, /<img src=x/);
  assert.match(html, /&lt;img src=x/);
});

test('both cards are offered in the card picker, with a preview', () => {
  const { context } = load();
  assert.deepEqual(
    JSON.parse(JSON.stringify(context.customCards.map((card) => [card.type, card.preview]))),
    [
      ['school-canteen-card', true],
      ['school-canteen-mini-card', true],
    ],
  );
});
