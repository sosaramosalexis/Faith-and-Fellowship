(() => {
  const root = document.documentElement;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) return;

  // Reveal the article header and each prose block separately.
  // Never hide the .prose wrapper: its opacity would hide every paragraph
  // inside it, even after the individual paragraphs have been revealed.
  const targets = document.querySelectorAll(
    ".hero-copy, .hero-art, main > section, .post-card, " +
    ".article-shell article > :not(.prose), .article-shell .prose > *, " +
    ".share-section, .about"
  );
  if (!targets.length) return;

  root.classList.add("motion-ready");
  targets.forEach((element, index) => {
    element.classList.add("reveal");
    if (element.classList.contains("post-card")) {
      element.style.setProperty("--reveal-delay", `${(index % 3) * 90}ms`);
    }
  });

  const revealAll = () => targets.forEach(element => element.classList.add("in"));
  if (!("IntersectionObserver" in window)) {
    revealAll();
    return;
  }

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("in");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0, rootMargin: "0px 0px 0px 0px" });

  targets.forEach(element => observer.observe(element));

  // Safety net: content must never remain hidden if an observer event is missed.
  window.setTimeout(() => {
    revealAll();
    observer.disconnect();
  }, 1800);
})();
