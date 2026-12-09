(() => {
  "use strict";
  document.querySelectorAll("[data-share-title]").forEach(section => {
    const title = section.dataset.shareTitle || document.title;
    const url = section.dataset.shareUrl || window.location.href;
    const description = section.dataset.shareText || "";
    const u = encodeURIComponent(url);
    const t = encodeURIComponent(title);
    const text = encodeURIComponent(title + (description ? " — " + description : ""));
    const links = {
      facebook: "https://www.facebook.com/sharer/sharer.php?u=" + u,
      whatsapp: "https://wa.me/?text=" + encodeURIComponent(title + " " + url),
      x: "https://twitter.com/intent/tweet?text=" + text + "&url=" + u,
      telegram: "https://t.me/share/url?url=" + u + "&text=" + t,
      reddit: "https://www.reddit.com/submit?url=" + u + "&title=" + t,
      email: "mailto:?subject=" + t + "&body=" + encodeURIComponent((description ? description + "\n\n" : "") + url)
    };
    section.querySelectorAll("[data-share-network]").forEach(link => {
      const target = links[link.dataset.shareNetwork];
      if (target) link.href = target;
    });
    const nativeButton = section.querySelector("[data-share-native]");
    if (navigator.share && nativeButton) nativeButton.hidden = false;
    nativeButton?.addEventListener("click", async () => {
      try { await navigator.share({title, text: description, url}); }
      catch (error) { if (error.name !== "AbortError") section.querySelector("[data-share-status]").textContent = "Sharing could not be opened."; }
    });
    section.querySelector("[data-share-copy]")?.addEventListener("click", async event => {
      const status = section.querySelector("[data-share-status]");
      const button = event.currentTarget;
      try {
        if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(url);
        else {
          const field = document.createElement("textarea"); field.value = url;
          field.style.position = "fixed"; field.style.opacity = "0"; document.body.append(field); field.select();
          const copied = document.execCommand("copy"); field.remove();
          if (!copied) throw new Error("Copy unavailable");
        }
        status.textContent = "Link copied. Ready to share!"; button.textContent = "Copied!";
        window.setTimeout(() => { button.textContent = "Copy link"; }, 2200);
      } catch (_) { status.textContent = "Could not copy automatically. You can copy the page address from your browser."; }
    });
  });
})();
