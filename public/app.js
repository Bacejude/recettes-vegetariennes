const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
));

const dialog = $('detail');
let timer;

function badge(text, cls = '') {
  return `<span class="badge ${cls}">${esc(text)}</span>`;
}

function queryString() {
  const params = new URLSearchParams();
  const q = $('q').value.trim();
  const saison = $('saison').value;
  const ingredient = $('ingredient').value;
  const difficulte = $('difficulte').value;
  const tag = $('tag').value;
  const maxTime = $('max_time').value;
  if (q) params.set('q', q);
  if (saison) params.set('saison', saison);
  if (ingredient) params.set('ingredient', ingredient);
  if (difficulte) params.set('difficulte', difficulte);
  if (tag) params.set('tag', tag);
  if (Number(maxTime) < 120) params.set('max_time', maxTime);
  $('time_value').textContent = Number(maxTime) >= 120 ? 'sans limite' : `${maxTime} min`;
  return params.toString();
}

async function getJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

async function loadRecipes() {
  const cards = $('cards');
  try {
    const recipes = await getJson(`/api/recipes?${queryString()}`);
    $('count').textContent = `${recipes.length} recette${recipes.length > 1 ? 's' : ''}`;
    if (!recipes.length) {
      cards.innerHTML = '<p class="empty">Aucune recette ne correspond à ces filtres.</p>';
      return;
    }
    cards.innerHTML = recipes.map((r) => `
      <article class="card" tabindex="0" role="button" data-id="${r.id_recette}">
        <h3>${esc(r.titre)}</h3>
        <p class="desc">${esc(r.description || '')}</p>
        <div class="badges">
          ${(r.saisons || []).map((s) => badge(s, 'season')).join('')}
          ${badge(r.categorie)}
          ${badge(r.difficulte, 'neutral')}
          ${(r.tags || []).slice(0, 2).map((t) => badge(t, 'neutral')).join('')}
        </div>
        <div class="meta">⏱ ${r.temps_total} min · 🍽 ${r.nombre_portions} parts</div>
      </article>
    `).join('');

    cards.querySelectorAll('.card').forEach((card) => {
      const open = () => openDetail(card.dataset.id);
      card.addEventListener('click', open);
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); }
      });
    });
  } catch (err) {
    cards.innerHTML = `<p class="error">Erreur de chargement : ${esc(err.message)}</p>`;
  }
}

async function openDetail(id) {
  try {
    const r = await getJson(`/api/recipes/${id}`);
    const ingredients = r.ingredients.map((i) => {
      const qty = i.quantite != null ? `${Number(i.quantite)} ${esc(i.unite || '')}` : '';
      return `<li>${esc(i.nom)}${qty ? ` — ${qty}` : ''}${
        i.preparation ? `<small>${esc(i.preparation)}</small>` : ''}</li>`;
    }).join('');
    const steps = r.etapes.map((e) => `<li>${esc(e.instruction)}</li>`).join('');
    $('detail-body').innerHTML = `
      <h2 id="detail-title">${esc(r.titre)}</h2>
      <p class="sub">${esc(r.categorie)} · ${esc(r.difficulte)} · ⏱ ${r.temps_preparation_min + r.temps_cuisson_min} min · 🍽 ${r.nombre_portions} parts</p>
      <div class="badges" style="margin-bottom:18px">
        ${(r.saisons || []).map((s) => badge(s, 'season')).join('')}
        ${(r.tags || []).map((t) => badge(t)).join('')}
      </div>
      ${r.description ? `<p>${esc(r.description)}</p>` : ''}
      <div class="detail-grid">
        <section><h3>Ingrédients</h3><ul class="ingredients">${ingredients}</ul></section>
        <section><h3>Préparation</h3><ol class="steps">${steps}</ol></section>
      </div>
    `;
    dialog.showModal();
  } catch (err) {
    alert(`Impossible d'ouvrir la recette : ${err.message}`);
  }
}

async function loadFilters() {
  const f = await getJson('/api/filters');
  const fill = (id, items) => {
    const el = $(id);
    items.forEach((item) => {
      const opt = document.createElement('option');
      opt.value = item.id;
      opt.textContent = item.nom;
      el.appendChild(opt);
    });
  };
  fill('saison', f.saisons);
  fill('ingredient', f.ingredients);
  fill('tag', f.tags);
  $('difficulte').innerHTML += f.difficultes
    .map((d) => `<option value="${esc(d.nom)}">${esc(d.nom)}</option>`).join('');

  const stats = await getJson('/api/stats');
  $('stats').innerHTML = `
    <span class="stat"><strong>${stats.recettes}</strong> recettes</span>
    <span class="stat"><strong>${stats.saisons}</strong> saisons</span>
    <span class="stat"><strong>${stats.ingredients}</strong> ingrédients</span>
    <span class="stat"><strong>${stats.etapes}</strong> étapes</span>
  `;
}

['q', 'saison', 'ingredient', 'difficulte', 'tag', 'max_time'].forEach((id) => {
  $(id).addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(loadRecipes, id === 'q' ? 180 : 0);
  });
});

$('reset').addEventListener('click', () => {
  ['q', 'saison', 'ingredient', 'difficulte', 'tag'].forEach((id) => { $(id).value = ''; });
  $('max_time').value = 120;
  loadRecipes();
});

$('close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', (e) => {
  if (e.target === dialog) dialog.close();
});

loadFilters().then(loadRecipes).catch((err) => {
  $('cards').innerHTML = `<p class="error">Erreur d'initialisation : ${esc(err.message)}</p>`;
});
