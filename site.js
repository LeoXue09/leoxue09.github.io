'use strict';

const byId = id => document.getElementById(id);
const normalize = value => String(value).normalize('NFKC').toLowerCase().trim();
const rows = [...document.querySelectorAll('.paper')].map(element => ({
  element,
  searchText: normalize(element.textContent + ' ' + element.dataset.year),
}));
const filters = [...document.querySelectorAll('select[data-field]')];
const years = [...document.querySelectorAll('.year')];
const search = byId('search');

function filterPapers() {
  const terms = normalize(search.value).split(/\s+/).filter(Boolean);
  let count = 0;
  for (const {element, searchText} of rows) {
    const matches = filters.every(control => !control.value ||
      element.dataset[control.dataset.field].split('|').includes(control.value));
    element.hidden = !(matches && terms.every(term => searchText.includes(term)));
    if (!element.hidden) count++;
  }
  for (const year of years) year.hidden = !year.querySelector('.paper:not([hidden])');
  byId('count').textContent = count === rows.length ? count + ' publications' : count + ' of ' + rows.length + ' publications';
  byId('empty').hidden = count !== 0;
  byId('reset').hidden = !(terms.length || filters.some(control => control.value));
}

function switchView(id, key, apply) {
  const control = byId(id);
  let enabled = false;
  try { enabled = localStorage.getItem(key) === 'true'; } catch {}
  function draw() {
    control.setAttribute('aria-checked', String(enabled));
    apply(enabled);
  }
  draw();
  control.addEventListener('click', () => {
    enabled = !enabled;
    try { localStorage.setItem(key, String(enabled)); } catch {}
    draw();
  });
}

switchView('light', 'song-pubs-light', enabled => {
  document.documentElement.dataset.theme = enabled ? 'light' : 'dark';
});
switchView('cards', 'song-pubs-cards', enabled => {
  for (const group of document.querySelectorAll('.records')) group.classList.toggle('cards', enabled);
});

search.addEventListener('input', filterPapers);
for (const control of filters) control.addEventListener('change', filterPapers);
byId('reset').addEventListener('click', () => {
  search.value = '';
  for (const control of filters) control.value = '';
  filterPapers();
  search.focus();
});
for (const control of document.querySelectorAll('[data-interactive]')) control.hidden = false;
