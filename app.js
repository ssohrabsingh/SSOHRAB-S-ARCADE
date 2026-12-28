const grid = document.getElementById("game-grid");
const searchInput = document.getElementById("search");
const emptyState = document.getElementById("empty-state");
let activeFilter = "All";
const games = Array.isArray(window.ARCADE_GAMES) ? window.ARCADE_GAMES : [];

function renderGames() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = games.filter(game => {
    const matchesCategory = activeFilter === "All" || game.category === activeFilter;
    const matchesSearch = `${game.title} ${game.description} ${game.category}`.toLowerCase().includes(query);
    return matchesCategory && matchesSearch;
  });
  grid.innerHTML = filtered.map((game, index) => {
    const playable = Boolean(game.url);
    const href = playable ? game.url : "#";
    return `<article class="game-card">
      <div class="game-cover"><span class="cover-tag">${escapeHtml(game.category || "OTHER")}</span><span class="cover-icon">${escapeHtml(game.icon || "🎮")}</span></div>
      <div class="game-info"><h3>${escapeHtml(game.title)}</h3><p>${escapeHtml(game.description || "A game from Ssohrab's collection.")}</p>
      <div class="game-meta"><span class="game-type">${playable ? "READY TO PLAY" : "COMING SOON"}</span>
      ${playable ? `<a class="play-link" href="${escapeAttr(href)}">PLAY NOW ↗</a>` : `<span class="play-link" style="opacity:.5">ADD GAME</span>`}</div></div>
    </article>`;
  }).join("");
  emptyState.hidden = filtered.length !== 0;
  document.getElementById("game-count").textContent = String(games.length).padStart(2, "0");
  document.getElementById("visible-count").textContent = String(filtered.length).padStart(2, "0");
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}
function escapeAttr(value) { return escapeHtml(value); }
searchInput.addEventListener("input", renderGames);
document.getElementById("filters").addEventListener("click", event => {
  const button = event.target.closest("button[data-filter]");
  if (!button) return;
  activeFilter = button.dataset.filter;
  document.querySelectorAll(".filter").forEach(item => item.classList.toggle("active", item === button));
  renderGames();
});
renderGames();
