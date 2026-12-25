/* Progressive enhancement only. Every story and link is in the HTML. */
(() => {
  const panel = document.querySelector("[data-blog-filter]");
  if (!panel) return;
  const grid = panel.parentElement.querySelector(".blog-grid");
  const cards = [...grid.querySelectorAll("[data-category]")];
  const buttons = [...panel.querySelectorAll("[data-show-category]")];
  const count = panel.querySelector("output span");
  panel.addEventListener("click", event => {
    const button = event.target.closest("button[data-show-category]");
    if (!button || !panel.contains(button)) return;
    const value = button.dataset.showCategory;
    buttons.forEach(b => b.setAttribute("aria-pressed", String(b === button)));
    cards.forEach(card => { card.hidden = Boolean(value && card.dataset.category !== value); });
    count.textContent = String(cards.filter(card => !card.hidden).length);
  });
  panel.hidden = false;
})();
