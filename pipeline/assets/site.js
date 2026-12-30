const menu = document.querySelector(".menu");
const nav = document.getElementById("navigation");
const topics = nav.querySelector("details");
function setMenu(open) {
  nav.classList.toggle("expanded", open);
  menu.setAttribute("aria-expanded", String(open));
  if (!open) topics.open = false;
}
menu.addEventListener("click", () => setMenu(!nav.classList.contains("expanded")));
document.addEventListener("click", event => {
  if (!topics.contains(event.target)) topics.open = false;
  if (event.target.closest("a") || !event.target.closest(".mast")) setMenu(false);
});
document.addEventListener("keydown", event => {
  if (event.key !== "Escape") return;
  if (topics.open) {
    topics.open = false;
    topics.querySelector("summary").focus();
  } else if (nav.classList.contains("expanded")) {
    setMenu(false);
    menu.focus();
  }
});
document.querySelector(".mast").addEventListener("focusout", event => {
  if (!event.currentTarget.contains(event.relatedTarget)) setMenu(false);
});

const search = document.getElementById("guide-search");
if (search) {
  const cards = Array.from(document.querySelectorAll("#guide-grid .card"));
  const status = document.getElementById("search-status");
  function filterGuides() {
    const term = search.value.trim().toLowerCase();
    let count = 0;
    for (const card of cards) {
      card.hidden = !card.dataset.search.includes(term);
      if (!card.hidden) count++;
    }
    status.textContent = !term ? "" : count ?
      count + (count === 1 ? " guide found" : " guides found") :
      "No matching guides. Try a shorter search or clear the field.";
  }
  search.addEventListener("input", filterGuides);
  window.addEventListener("pageshow", filterGuides);
  document.querySelector(".find").addEventListener("click", () => search.focus());
  if (location.hash === "#guide-search") search.focus();
}

for (const chip of document.querySelectorAll(".palette-chip")) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = chip.className;
  button.append(...chip.childNodes);
  const code = button.querySelector("b").textContent;
  const status = document.createElement("span");
  status.setAttribute("role", "status");
  status.textContent = "Copy hex";
  button.append(status);
  chip.replaceWith(button);
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(code);
      status.textContent = "Copied";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(button.querySelector("b"));
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      status.textContent = "Select to copy";
    }
    setTimeout(() => { status.textContent = "Copy hex"; }, 2200);
  });
}
