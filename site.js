'use strict';

const byId = id => document.getElementById(id);
const normalize = value => String(value).normalize('NFKC').toLowerCase().trim();
const useChinese = document.documentElement.lang === 'zh-CN';
const publicationGroups = byId('publication-groups');
const grouping = byId('grouping');
const topicGroups = [...publicationGroups.children].map(section => ({
  section,
  papers: [...section.querySelectorAll('.paper')],
}));
const rows = [...document.querySelectorAll('.paper')].map(element => ({
  element,
  searchText: normalize([
    element.querySelector('.info').textContent,
    element.querySelector('.roles').textContent,
    element.dataset.alternateTitle,
    element.dataset.alternateLabels,
    element.dataset.disease,
    element.dataset.technique,
    element.dataset.role,
    element.dataset.year,
    '薛嵩',
  ].join(' ')),
}));
const filters = [...document.querySelectorAll('select[data-field]')];
const search = byId('search');
const languageLink = document.querySelector('[data-language-switch]');
let yearGroups;
let groupByYear = false;
const alternatePage = new URL(languageLink.getAttribute('href'), window.location.href);
if (alternatePage.protocol !== 'file:') {
  alternatePage.pathname = alternatePage.pathname.replace(/index\.html$/, '');
}

function loadFilters() {
  const params = new URLSearchParams(window.location.search);
  setGrouping(params.get('group') === 'year');
  search.value = params.get('q') || '';
  for (const control of filters) {
    control.value = params.get(control.dataset.field) || '';
    if (control.selectedIndex < 0) control.value = '';
  }
}

function dateWithinYear(paper) {
  const date = paper.querySelector('.meta').textContent.split(' · ')[1];
  if (useChinese) {
    const parts = date.match(/\d+ 年 (\d+) 月(?: (\d+) 日)?/);
    return parts ? Number(parts[1]) * 100 + Number(parts[2] || 0) : 0;
  }
  const parts = date.match(/^(?:(\d+) )?([A-Z][a-z]{2}) \d{4}$/);
  if (!parts) return 0;
  const months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
  return (months.indexOf(parts[2]) + 1) * 100 + Number(parts[1] || 0);
}

function buildYearGroups() {
  const papersByYear = new Map();
  for (const {element} of rows) {
    const {year} = element.dataset;
    if (!papersByYear.has(year)) papersByYear.set(year, []);
    papersByYear.get(year).push({element, date: dateWithinYear(element)});
  }
  return [...papersByYear.keys()].sort((first, second) => second - first).map(year => {
    const section = document.createElement('section');
    const heading = document.createElement('h2');
    const records = document.createElement('div');
    section.className = 'publication-group';
    heading.id = `year-${year}`;
    heading.textContent = useChinese ? `${year} 年` : year;
    section.setAttribute('aria-labelledby', heading.id);
    records.className = 'records';
    section.append(heading, records);
    const papers = papersByYear.get(year).sort((first, second) => second.date - first.date)
      .map(({element}) => element);
    return {section, papers};
  });
}

function setGrouping(byYear) {
  if (byYear === groupByYear) return;
  groupByYear = byYear;
  grouping.setAttribute('aria-checked', String(byYear));
  if (byYear) yearGroups ??= buildYearGroups();
  const groups = byYear ? yearGroups : topicGroups;
  const useCards = byId('cards').getAttribute('aria-checked') === 'true';
  for (const {section, papers} of groups) {
    const records = section.querySelector('.records');
    records.classList.toggle('cards', useCards);
    records.replaceChildren(...papers);
  }
  publicationGroups.replaceChildren(...groups.map(({section}) => section));
}

function updateLanguageLink(query = window.location.search) {
  alternatePage.search = query;
  alternatePage.hash = window.location.hash;
  languageLink.href = alternatePage.href;
}

function applyFilters() {
  filterPapers();
  const url = new URL(window.location.href);
  const fields = [
    ['q', search.value],
    ['group', groupByYear ? 'year' : ''],
    ...filters.map(control => [control.dataset.field, control.value]),
  ];
  for (const [field, value] of fields) {
    if (value) url.searchParams.set(field, value);
    else url.searchParams.delete(field);
  }
  if (url.href !== window.location.href) {
    try { window.history.replaceState(window.history.state, '', url.href); } catch {}
  }
  updateLanguageLink(url.search);
}

function filterPapers() {
  const terms = normalize(search.value).split(/\s+/).filter(Boolean);
  let count = 0;
  for (const {element, searchText} of rows) {
    const matches = filters.every(control => !control.value ||
      element.dataset[control.dataset.field].split('|').includes(control.value));
    element.hidden = !(matches && terms.every(term => searchText.includes(term)));
    if (!element.hidden) count++;
  }
  for (const group of publicationGroups.children) {
    group.hidden = !group.querySelector('.paper:not([hidden])');
  }
  const jump = byId('jump-group');
  const prompt = groupByYear
    ? (useChinese ? '跳转至年份' : 'Jump to year')
    : (useChinese ? '跳转至主题' : 'Jump to topic');
  const visible = [...publicationGroups.children].filter(section => !section.hidden);
  jump.replaceChildren(new Option(prompt, ''), ...visible.map(section => {
    const heading = section.querySelector('h2');
    return new Option(heading.textContent, heading.id);
  }));
  jump.hidden = visible.length < 2;
  if (useChinese) {
    byId('count').textContent = count === rows.length ? `共 ${count} 篇成果` : `显示 ${count} 篇，共 ${rows.length} 篇`;
  } else {
    byId('count').textContent = count === rows.length ? `${count} publications` : `${count} of ${rows.length} publications`;
  }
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

switchView('art', 'song-pubs-generated', useGenerated => {
  for (const {element} of rows) {
    const versions = [...element.querySelectorAll('.paper-frame')];
    const preferred = versions.find(frame => frame.dataset.version === (useGenerated ? 'generated' : 'original'));
    for (const frame of versions) frame.hidden = frame !== (preferred || versions[0]);
  }
});

const viewer = byId('viewer');
document.addEventListener('click', event => {
  const link = event.target.closest('.enlarge');
  if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !viewer.showModal) return;
  event.preventDefault();
  const figure = link.closest('figure');
  byId('viewer-title').textContent = link.closest('.paper').querySelector('h3').textContent;
  const image = viewer.querySelector('img');
  image.src = link.href;
  image.alt = link.querySelector('img').alt;
  const credit = viewer.querySelector('.viewer-credit');
  const paragraphs = [...figure.querySelectorAll('figcaption p')].map(paragraph => paragraph.cloneNode(true));
  paragraphs[0].prepend(figure.querySelector('summary').textContent + ' · ');
  credit.replaceChildren(...paragraphs);
  viewer.showModal();
});
viewer.addEventListener('click', event => {
  if (event.target !== viewer) return;
  const r = viewer.getBoundingClientRect();
  if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) viewer.close();
});

byId('jump-group').addEventListener('change', event => {
  const heading = byId(event.target.value);
  if (!heading) return;
  window.location.hash = heading.id;
  heading.tabIndex = -1;
  heading.focus();
  event.target.selectedIndex = 0;
});
search.addEventListener('input', applyFilters);
for (const control of filters) control.addEventListener('change', applyFilters);
grouping.addEventListener('click', () => {
  setGrouping(!groupByYear);
  applyFilters();
});
byId('reset').addEventListener('click', () => {
  search.value = '';
  for (const control of filters) control.value = '';
  applyFilters();
  search.focus();
});
function restorePageState() {
  loadFilters();
  filterPapers();
  updateLanguageLink();
}

window.addEventListener('popstate', restorePageState);
window.addEventListener('hashchange', () => updateLanguageLink());
restorePageState();
for (const control of document.querySelectorAll('[data-interactive]')) control.hidden = false;
