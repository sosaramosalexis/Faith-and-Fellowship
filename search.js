const search = document.querySelector("#search");
const cards = [...document.querySelectorAll(".post-card")];
const empty = document.querySelector("#no-results");

search?.addEventListener("input", () => {
  const query = search.value.trim().toLocaleLowerCase();
  let visible = 0;
  for (const card of cards) {
    const match = card.textContent.toLocaleLowerCase().includes(query);
    card.hidden = !match;
    if (match) visible += 1;
  }
  empty.hidden = visible !== 0;
});
