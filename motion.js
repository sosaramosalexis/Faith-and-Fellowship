(() => {
  const root = document.documentElement;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce) return;

  // Reveal individual article blocks rather than the entire long article.
  // A full article can be taller than the viewport, preventing a high
  // IntersectionObserver threshold from ever being reached.
  const targets = document.querySelectorAll(
    ".hero-copy, .hero-art, main > section, .post-card, " +
    ".article-shell article > *, .article-shell .prose > *, " +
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

  if (!("IntersectionObserver" in window)) {
    targets.forEach(element => element.classList.add("in"));
    return;
  }

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("in");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.01, rootMargin: "0px 0px -20px 0px" });

  targets.forEach(element => observer.observe(element));
})();
