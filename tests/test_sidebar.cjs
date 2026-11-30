const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../app/assets/sidebar.js'), 'utf8');

function browser({ narrow = false, expanded = false, controlVisible = true } = {}) {
  const listeners = {};
  let closes = 0;
  let focuses = 0;
  let opens = 0;
  const sidebar = {
    dataset: { collapsed: String(!expanded) },
    querySelector: () => ({
      getClientRects: () => controlVisible ? [{}] : [],
      click: () => { closes++; sidebar.dataset.collapsed = 'true'; },
    }),
  };
  const media = { matches: narrow, addEventListener: (_, fn) => { listeners.resize = fn; } };
  class Element {
    constructor(nav = false) { this.nav = nav; }
    closest() { return this.nav ? this : null; }
  }
  const context = vm.createContext({
    window: { matchMedia: () => media }, Element,
    requestAnimationFrame: fn => fn(),
    document: {
      querySelector: selector => selector === '[data-testid="stSidebar"]'
        ? sidebar : { focus: () => focuses++, click: () => { opens++; sidebar.dataset.collapsed = 'false'; } },
      addEventListener: (name, fn) => { (listeners[name] ??= []).push(fn); },
    },
  });
  const run = () => vm.runInContext(source, context);
  run();
  return {
    run, listeners,
    open: () => { sidebar.dataset.collapsed = 'false'; },
    resize: matches => { media.matches = matches; listeners.resize(); },
    click: nav => listeners.click.forEach(fn => fn({ target: new Element(nav) })),
    escape: () => listeners.keydown.forEach(fn => fn({ key: 'Escape' })),
    closes: () => closes, focuses: () => focuses, opens: () => opens,
  };
}

test('narrow initial load never opens an already collapsed drawer', () => {
  const ui = browser({ narrow: true });
  assert.equal(ui.closes(), 0);
});
test('initially expanded narrow drawer closes', () => {
  assert.equal(browser({ narrow: true, expanded: true }).closes(), 1);
});
test('choosing a page closes the narrow drawer', () => {
  const ui = browser({ narrow: true });
  ui.open(); ui.click(true);
  assert.equal(ui.closes(), 1);
});
test('filter interactions leave an opened drawer unchanged', () => {
  const ui = browser({ narrow: true });
  ui.open(); ui.click(false);
  assert.equal(ui.closes(), 0);
});
test('desktop navigation keeps the sidebar visible', () => {
  const ui = browser({ expanded: true });
  ui.click(true);
  assert.equal(ui.closes(), 0);
});
test('shrinking a desktop closes the drawer', () => {
  const ui = browser({ expanded: true });
  ui.resize(true);
  assert.equal(ui.closes(), 1);
});
test('Escape closes narrow navigation and restores focus', () => {
  const ui = browser({ narrow: true });
  ui.open(); ui.escape();
  assert.equal(ui.closes(), 1);
  assert.equal(ui.focuses(), 1);
});
test('Streamlit reruns do not install duplicate listeners', () => {
  const ui = browser({ narrow: true });
  ui.run(); ui.run(); ui.open(); ui.click(true);
  assert.equal(ui.listeners.click.length, 1);
  assert.equal(ui.closes(), 1);
});
test('hidden sidebar controls are left to Streamlit', () => {
  const ui = browser({ narrow: true, expanded: true, controlVisible: false });
  ui.click(true);
  assert.equal(ui.closes(), 0);
});

test('growing to desktop restores the fixed sidebar', () => {
  const ui = browser({ narrow: true });
  ui.resize(false);
  assert.equal(ui.opens(), 1);
  ui.escape();
  assert.equal(ui.closes(), 0);
});
