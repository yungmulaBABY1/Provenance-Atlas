'use strict';
const all = s => Array.from(document.querySelectorAll(s));
const byId = id => document.getElementById(id);
const inspector = document.querySelector('aside');
const entries = all('.entry');
const filter = document.querySelector('.filter input');
const prior = [];
let current = byId(inspector.dataset.focus);

function select(item, remember = true) {
  if (remember && item !== current) prior.push(current);
  current.classList.remove('selected');
  current = item;
  current.classList.add('selected');
  inspector.classList.add('open');
  current.scrollTop = 0;
  all('a.active').forEach(a => a.classList.remove('active'));
  all('a[href="#' + current.id + '"]').forEach(a => a.classList.add('active'));
  byId('back').textContent = prior.length ? 'Back' : 'Close';
  byId('back').classList.toggle('idle', prior.length === 0);
  current.focus({preventScroll:true});
}

function closePanel() {
  inspector.classList.remove('open');
  prior.length = 0;
  byId('back').textContent = 'Close';
}
function apply() {
  const term = filter.value.toLowerCase().trim();
  entries.forEach(row => row.hidden =
    !row.textContent.toLowerCase().includes(term));
  document.querySelector('output').textContent =
    entries.filter(row => !row.hidden).length + ' / ' + entries.length + ' entries';
}
document.addEventListener('click', event => {
  const a = event.target.closest('a');
  if (!a || !a.hash || event.metaKey || event.ctrlKey) return;
  const dest = byId(a.hash.slice(1));
  if (!dest) return;
  if (dest.classList.contains('sheet')) {
    event.preventDefault();
    select(dest);
  } else {
    closePanel();
    if (dest.tagName === 'DETAILS') dest.open = true;
  }
});
byId('back').onclick = () => prior.length ? select(prior.pop(), false) : closePanel();
document.addEventListener('keydown', event => { if (event.key === 'Escape') closePanel(); });
filter.oninput = apply;
byId('export').onclick = () => {
  const data = {
    title:document.title, filter:filter.value, selection:current.id,
    selectedText:current.textContent, provenance:byId('receipt').textContent,
    denominator:entries.length, scope:'Filtered list entries including the record index. Graph and evidence states unchanged.',
    entries:entries.filter(row => !row.hidden).map(row => ({
      id:row.querySelector('a').hash.slice(1), text:row.textContent
    }))
  };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], {type:'application/json'}));
  a.download = 'research-atlas-view.json';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
};
if (current) {
  select(current);
  closePanel();
  apply();
  document.body.classList.add('live');
  all('[hidden]:not(.entry)').forEach(el => el.hidden = false);
  const start = byId(location.hash.slice(1));
  if (start && start.classList.contains('sheet')) select(start);
}
