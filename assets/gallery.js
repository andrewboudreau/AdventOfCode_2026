const cards = document.querySelector('.cards');
const search = document.querySelector('input');
const views = document.querySelectorAll('[data-view]');
const empty = document.querySelector('.empty');
const title = document.querySelector('.toolbar h2');
title.setAttribute('aria-live', 'polite');

function filter() {
  const query = search.value.trim().toLowerCase();
  const day = query.match(/^(?:day\s*)?(\d+)$/);
  let count = 0;
  for (const card of cards.children) {
    card.hidden = day ? Number(card.id.slice(3)) !== Number(day[1])
                      : !card.textContent.toLowerCase().includes(query);
    if (!card.hidden) count++;
  }
  empty.hidden = count > 0;
  title.textContent = query ? count + (count === 1 ? ' puzzle' : ' puzzles') : 'All puzzles';
}

search.addEventListener('input', filter);
window.addEventListener('pageshow', filter);
empty.querySelector('button').onclick = () => {
  search.value = '';
  filter();
  search.focus();
};

function setView(mode) {
  cards.classList.toggle('list', mode === 'list');
  for (const button of views) button.setAttribute('aria-pressed', button.dataset.view === mode);
}

for (const button of views) {
  button.onclick = () => {
    setView(button.dataset.view);
    try { localStorage.setItem('aoc-layout', button.dataset.view); } catch {}
  };
}
try { setView(localStorage.getItem('aoc-layout') || 'grid'); } catch {}

const dialog = document.querySelector('dialog');
const player = dialog.querySelector('video');
for (const link of document.querySelectorAll('.video')) {
  link.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const card = link.closest('article');
    dialog.querySelector('h2').textContent =
      card.querySelector('.cover').textContent + ' · ' + card.querySelector('h3').textContent;
    player.src = link.href;
    dialog.showModal();
    player.play().catch(() => {}); // Native controls remain available if autoplay is blocked.
  };
}
dialog.querySelector('button').onclick = () => dialog.close();
dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
dialog.onclose = () => {
  player.removeAttribute('src');
  player.load();
};
