const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function load(url){ const r = await fetch(url, {cache:'no-cache'}); if(!r.ok) throw new Error(url); return r.json(); }

load('data/papers.json').then(d => {
  document.getElementById('papers-updated').textContent = d.updated ? `마지막 수집: ${d.updated}` : '';
  document.getElementById('papers-list').innerHTML = (d.items||[]).map(p =>
    `<li><a href="https://pubmed.ncbi.nlm.nih.gov/${esc(p.pmid)}/" target="_blank" rel="noopener">${esc(p.title)}</a><br><span class="meta">${esc(p.journal)} · ${esc(p.date)}</span></li>`).join('') || '<li>아직 수집된 논문이 없습니다.</li>';
}).catch(() => document.getElementById('papers-list').innerHTML = '<li>논문 목록을 불러오지 못했습니다.</li>');

load('data/news.json').then(d => {
  document.getElementById('news-list').innerHTML = (d.items||[]).map(n =>
    `<li><a href="${esc(n.link)}" target="_blank" rel="noopener">${esc(n.title)}</a> <span class="meta">${esc(n.date)}</span></li>`).join('') || '<li>아직 수집된 뉴스가 없습니다.</li>';
}).catch(() => document.getElementById('news-list').innerHTML = '<li>뉴스를 불러오지 못했습니다.</li>');

load('qna/qna.json').then(d => {
  document.getElementById('qna-list').innerHTML = (d.questions||[]).map(q => {
    const v = (q.versions||[]).at(-1) || {};
    return `<div class="q"><h3>${esc(q.question)}</h3><span class="ver">v${esc(v.version)} · ${esc(v.date)}</span><p>${esc(v.answer)}</p></div>`;
  }).join('');
}).catch(() => document.getElementById('qna-list').textContent = '연구 노트를 불러오지 못했습니다.');

const aside = document.getElementById('qna'), btn = document.getElementById('qna-toggle');
btn.addEventListener('click', () => { const c = aside.classList.toggle('closed'); btn.setAttribute('aria-expanded', String(!c)); });
if (window.matchMedia('(max-width:900px)').matches) { aside.classList.add('closed'); btn.setAttribute('aria-expanded','false'); }
