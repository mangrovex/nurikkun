const controls = document.querySelector("#controls");
const filters = controls.querySelectorAll("[data-origin]");
const search = document.querySelector("#search");
const topic = document.querySelector("#topic");
const statusText = controls.querySelector("[role=status]");
const empty = document.querySelector("#empty");
const normalize = (text) =>
  text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "");
const groups = [...document.querySelectorAll(".family")].map((section) => ({
  section,
  cards: [...section.querySelectorAll("details")].map((card) => ({
    card,
    text: normalize(
      [
        card.id,
        card.dataset.topic,
        card.querySelector("h4").textContent,
        card.querySelector("p").textContent,
        card.querySelector("dl").textContent,
      ].join(" "),
    ),
  })),
}));
let origin = "all";

function updateCatalog() {
  const terms = normalize(search.value).trim().split(/\s+/);
  let total = 0;
  for (const { section, cards } of groups) {
    let count = 0;
    for (const { card, text } of cards) {
      card.hidden =
        (topic.value && card.dataset.topic !== topic.value) || !terms.every((term) => text.includes(term));
      if (!card.hidden) count++;
    }
    section.hidden = !count || (origin !== "all" && origin !== section.id);
    section.querySelector("small").textContent = count;
    if (!section.hidden) total += count;
  }
  empty.hidden = total !== 0;
  statusText.textContent = total === 1 ? "1 módulo" : total + " módulos";
  for (const button of filters) button.setAttribute("aria-pressed", button.dataset.origin === origin);
}

for (const button of filters)
  button.addEventListener("click", () => {
    origin = button.dataset.origin;
    updateCatalog();
  });
search.addEventListener("input", updateCatalog);
topic.addEventListener("change", updateCatalog);
document.querySelector("#reset").addEventListener("click", () => {
  origin = "all";
  search.value = "";
  topic.value = "";
  updateCatalog();
  search.focus();
});
updateCatalog();
controls.hidden = false;
