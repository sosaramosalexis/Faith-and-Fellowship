#!/usr/bin/env python3
"""Build the Faith & Fellowship static site from its post content files."""

from __future__ import annotations

import html
import json
import re
import shutil
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / "content" / "posts"
OUT = ROOT / "site"
BASE = "https://sosaramosalexis.github.io/Faith-and-Fellowship"
ALLOWED = {"p", "br", "strong", "b", "em", "i", "blockquote", "ul", "ol", "li", "h2", "h3", "a"}


class SafeHTML(HTMLParser):
    """Keep simple article formatting while dropping unsafe markup and attributes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ALLOWED:
            return
        if tag == "a":
            href = next((v for k, v in attrs if k == "href" and v), "")
            if href.startswith(("https://", "http://", "mailto:")):
                self.parts.append(f'<a href="{html.escape(href, quote=True)}" rel="noopener noreferrer">')
                self.stack.append("a")
                return
            self.stack.append("")
            return
        self.parts.append(f"<{tag}>")
        if tag != "br":
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag not in ALLOWED or tag == "br" or not self.stack:
            return
        opened = self.stack.pop()
        if opened:
            self.parts.append(f"</{opened}>")

    def handle_data(self, data: str) -> None:
        self.parts.append(html.escape(data))

    def finish(self) -> str:
        while self.stack:
            tag = self.stack.pop()
            if tag:
                self.parts.append(f"</{tag}>")
        return "".join(self.parts)


def article_body(raw: str) -> str:
    if re.search(r"</?(?:p|h[23]|ul|ol|blockquote|strong|em|a)\b", raw, re.I):
        parser = SafeHTML()
        parser.feed(raw)
        return parser.finish()
    return "\n".join(f"<p>{html.escape(p.strip())}</p>" for p in re.split(r"\n\s*\n", raw) if p.strip())


def load_posts() -> list[dict]:
    posts = [json.loads(path.read_text(encoding="utf-8")) for path in CONTENT.glob("*.json")]
    posts.sort(key=lambda post: post.get("date", ""), reverse=True)
    return posts


def json_ld(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{payload}</script>'


def shell(title: str, description: str, body: str, canonical: str, extra_head: str = "", og_type: str = "website", image_url: str = "") -> str:
    safe_image = html.escape(image_url, quote=True) if image_url.startswith(("https://", "http://")) else ""
    image_meta = (f"<meta property='og:image' content='{safe_image}'><meta property='og:image:alt' content='{html.escape(title, quote=True)}'><meta name='twitter:image' content='{safe_image}'>" if safe_image else "")
    twitter_card = "summary_large_image" if safe_image else "summary"
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · Faith &amp; Fellowship</title>
  <meta name="description" content="{html.escape(description, quote=True)}">
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Faith &amp; Fellowship">
  <meta property="og:title" content="{html.escape(title, quote=True)}">
  <meta property="og:description" content="{html.escape(description, quote=True)}"><meta property="og:url" content="{html.escape(canonical, quote=True)}">
  {image_meta}<meta name="twitter:card" content="{twitter_card}"><meta name="twitter:title" content="{html.escape(title, quote=True)}"><meta name="twitter:description" content="{html.escape(description, quote=True)}">
  <meta name="theme-color" content="#17382f"><link rel="icon" href="/Faith-and-Fellowship/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/Faith-and-Fellowship/styles.css">{extra_head}
  <link rel="stylesheet" href="/Faith-and-Fellowship/theme.css">
</head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="nav-wrap"><a class="brand" href="/Faith-and-Fellowship/" aria-label="Faith and Fellowship home"><span class="brand-mark">✦</span><span>Faith <i>&amp;</i> Fellowship</span></a>
<nav aria-label="Main navigation"><a href="/Faith-and-Fellowship/">Home</a><a href="/Faith-and-Fellowship/#reflections">Reflections</a><a href="/Faith-and-Fellowship/#about">About</a><button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch to dark theme" aria-pressed="false"><span aria-hidden="true">◐</span><span class="theme-label">Dark</span></button></nav></div></header>
{body}
<footer class="footer"><div class="footer-inner"><a class="brand" href="/Faith-and-Fellowship/"><span class="brand-mark">✦</span><span>Faith <i>&amp;</i> Fellowship</span></a><p>Growing in grace, one reflection at a time.</p><small>Written by Alexis Sosa Ramos · © {date.today().year}</small><small>Scripture quotations are from the New King James Version® (NKJV). Scripture taken from the New King James Version®. Copyright © 1982 by Thomas Nelson. Used by permission. All rights reserved.</small></div></footer>
<script defer src="/Faith-and-Fellowship/theme.js"></script><script defer src="/Faith-and-Fellowship/motion.js"></script>
</body></html>'''


def share_section(title: str, url: str, description: str) -> str:
    """Render native sharing and direct social sharing options."""
    safe_title = html.escape(title, quote=True)
    safe_url = html.escape(url, quote=True)
    safe_description = html.escape(description, quote=True)
    qr_url = "https://api.qrserver.com/v1/create-qr-code/?size=240x240&format=png&margin=10&data=https%3A%2F%2Fsosaramosalexis.github.io%2FFaith-and-Fellowship%2F"
    safe_qr_url = html.escape(qr_url, quote=True)
    kind = "reflection" if "/posts/" in url else "page"
    return f"""<section class="share-section" data-share-title="{safe_title}" data-share-url="{safe_url}" data-share-text="{safe_description}">
<div class="share-copy"><span class="eyebrow">PASS IT ALONG</span><h2>Share this {kind}</h2><p>If this encouraged you, share it with someone.</p></div>
<div class="share-actions"><button class="share-button share-primary" type="button" data-share-native hidden>Share</button>
<button class="share-button" type="button" data-share-copy>Copy link</button>
<a class="share-button" data-share-network="facebook" target="_blank" rel="noopener noreferrer">Facebook</a>
<a class="share-button" data-share-network="whatsapp" target="_blank" rel="noopener noreferrer">WhatsApp</a>
<a class="share-button" data-share-network="x" target="_blank" rel="noopener noreferrer">X</a>
<a class="share-button" data-share-network="telegram" target="_blank" rel="noopener noreferrer">Telegram</a>
<a class="share-button" data-share-network="reddit" target="_blank" rel="noopener noreferrer">Reddit</a>
<a class="share-button" data-share-network="email">Email</a></div>
<div class="share-qr"><img src="{safe_qr_url}" alt="QR code to visit Faith and Fellowship" width="144" height="144" loading="lazy"><div class="share-qr-copy"><strong>Prefer to share in person?</strong><p>Scan this code to open the Faith &amp; Fellowship homepage.</p><a href="{safe_qr_url}" target="_blank" rel="noopener noreferrer">Open QR image to save or print</a></div></div>
<p class="share-status" data-share-status role="status" aria-live="polite"></p></section>"""

def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    # The published pages use root-relative URLs, so ship shared assets beside
    # the generated homepage and article pages.
    shutil.copy2(ROOT / "styles.css", OUT / "styles.css")
    shutil.copy2(ROOT / "search.js", OUT / "search.js")
    shutil.copy2(ROOT / "share.js", OUT / "share.js")
    shutil.copy2(ROOT / "theme.js", OUT / "theme.js")
    shutil.copy2(ROOT / "motion.js", OUT / "motion.js")
    shutil.copy2(ROOT / "theme.css", OUT / "theme.css")
    shutil.copy2(ROOT / "push.js", OUT / "push.js")
    shutil.copy2(ROOT / "sw.js", OUT / "sw.js")
    shutil.copy2(ROOT / "admin.html", OUT / "admin.html")
    # Preserve Google Search Console HTML-file verification in the published root.
    google_verification = ROOT / "google9524991f017a409c.html"
    if google_verification.is_file():
        shutil.copy2(google_verification, OUT / google_verification.name)
    posts = load_posts()
    for post in posts:
        slug = re.sub(r"[^a-z0-9-]+", "-", post.get("id", "reflection").lower()).strip("-")
        title = post.get("title", "A reflection")
        excerpt = post.get("excerpt", "A reflection on faith and scripture.")
        category = post.get("category", "Faith")
        author = post.get("author", "Alexis Sosa Ramos")
        published = post.get("date", "")
        image = post.get("image", "")
        if image.startswith("https://images.unsplash.com/"):
            image = re.sub(r"([?&])w=\d+", r"\1w=1200", image)
        image_alt = post.get("imageAlt") or title
        image_html = f'<img class="article-image" src="{html.escape(image, quote=True)}" alt="{html.escape(image_alt, quote=True)}" loading="eager" decoding="async" fetchpriority="high">' if image.startswith(("https://", "http://")) else ""
        article = f'''<main id="main" class="article-shell"><a class="back-link" href="/Faith-and-Fellowship/#reflections">← All reflections</a>
<article><div class="article-meta"><span>{html.escape(category)}</span><time datetime="{html.escape(published)}">{html.escape(published)}</time></div>
<h1>{html.escape(title)}</h1><p class="article-deck">{html.escape(excerpt)}</p><p class="byline">By {html.escape(author)}</p>{image_html}
<div class="prose">{article_body(post.get("content", ""))}</div></article>{share_section(title, f"{BASE}/posts/{slug}/", excerpt)}</main>'''
        folder = OUT / "posts" / slug
        folder.mkdir(parents=True)
        article_url = f"{BASE}/posts/{slug}/"
        article_schema = {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "@id": article_url + "#article",
            "headline": title,
            "description": excerpt,
            "datePublished": published,
            "author": {"@type": "Person", "name": author},
            "publisher": {"@type": "Organization", "name": "Faith & Fellowship", "url": BASE + "/"},
            "mainEntityOfPage": {"@type": "WebPage", "@id": article_url},
            "isPartOf": {"@type": "Blog", "name": "Faith & Fellowship", "url": BASE + "/"},
            "inLanguage": "en",
            **({"image": image} if image.startswith(("https://", "http://")) else {}),
            **({"articleSection": category} if category else {}),
        }
        article_head = json_ld(article_schema) + '<script defer src="/Faith-and-Fellowship/share.js"></script>'
        (folder / "index.html").write_text(shell(title, excerpt, article, article_url, article_head, og_type="article", image_url=image), encoding="utf-8")

    cards = []
    for post in posts:
        slug = re.sub(r"[^a-z0-9-]+", "-", post.get("id", "reflection").lower()).strip("-")
        title = html.escape(post.get("title", "A reflection"))
        excerpt = html.escape(post.get("excerpt", ""))
        category = html.escape(post.get("category", "Faith"))
        published = html.escape(post.get("date", ""))
        cards.append(f'''<article class="post-card"><a class="card-link" href="/Faith-and-Fellowship/posts/{slug}/"><span class="card-category">{category}</span><h3>{title}</h3><p>{excerpt}</p><span class="card-bottom"><time datetime="{published}">{published}</time><span>Read reflection <b>↗</b></span></span></a></article>''')
    home = f'''<main id="main"><section class="hero"><div class="hero-inner"><div class="hero-copy"><span class="eyebrow"><span class="eyebrow-line"></span> Scripture · Faith · Everyday life</span>
<h1>A little space<br>to <em>grow in faith.</em></h1><p class="hero-lede">Honest reflections on scripture, grace, and following Jesus in the middle of ordinary life.</p><a class="button" href="#reflections">Explore the reflections <span>↓</span></a></div>
<div class="hero-art" aria-hidden="true"><div class="sun"></div><div class="moon"></div><div class="night-stars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div><div class="hill hill-back"></div><div class="hill hill-front"></div><span class="art-verse">“Be still, and know<br>that I am God.”<small>PSALM 46:10</small></span><span class="art-star">✳</span></div></div><div class="hero-foot"><span>WORDS TO CARRY WITH YOU</span><span>✦ &nbsp; A journal of faith &amp; becoming</span></div></section>
<section class="reflections section-wrap" id="reflections"><div class="section-heading"><div><span class="eyebrow">THE JOURNAL</span><h2>Recent reflections</h2><p>Notes from the journey of learning to live by the Word.</p></div><label class="search"><span class="sr-only">Search reflections</span><span aria-hidden="true">⌕</span><input id="search" type="search" placeholder="Search reflections…"></label></div>
<div class="post-grid">{''.join(cards)}</div><p class="no-results" id="no-results" hidden>No reflections match that search. Try another word.</p></section>
<section class="push-optin section-wrap" id="push-notifications" hidden><div><span class="eyebrow">STAY CONNECTED</span><h2>New reflections, delivered.</h2><p>Receive an optional browser notification when a new reflection is published. No email address or public profile is collected. Your browser creates a private push subscription that is stored securely to deliver notifications.</p><button class="button" id="push-enable" type="button">Enable notifications</button><button class="button" id="push-disable" type="button" hidden>Turn off notifications</button><p id="push-status" role="status" aria-live="polite"></p></div></section><section class="quote-band"><div class="quote-mark">“</div><blockquote>Let all that you do be done with love.</blockquote><cite>1 CORINTHIANS 16:14 (NKJV)</cite></section>
{share_section("Faith & Fellowship", BASE + "/", "Christian reflections on scripture, grace, and following Jesus.")}<section class="about section-wrap" id="about"><div class="about-icon">✦</div><div><span class="eyebrow">A NOTE FROM ALEXIS</span><h2>Faith is a journey<br>we take together.</h2></div><div class="about-copy"><p>Welcome to my little corner for scripture study and honest reflection. I write to better understand what I believe, to remember the grace I’ve received, and to share the questions along the way.</p><p>May these words point you back to the hope found in Jesus.</p></div></section></main>'''
    site_schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Faith & Fellowship", "inLanguage": "en", "publisher": {"@id": BASE + "/#publisher"}},
            {"@type": "Blog", "@id": BASE + "/#blog", "url": BASE + "/", "name": "Faith & Fellowship", "description": "Christian reflections on scripture, grace, and following Jesus.", "inLanguage": "en", "author": {"@id": BASE + "/#author"}, "publisher": {"@id": BASE + "/#publisher"}},
            {"@type": "Organization", "@id": BASE + "/#publisher", "name": "Faith & Fellowship", "url": BASE + "/"},
            {"@type": "Person", "@id": BASE + "/#author", "name": "Alexis Sosa Ramos"}
        ]
    }
    extra = json_ld(site_schema) + '<script>window.FF_PUSH_CONFIG = {enabled:false, workerUrl:""};</script><script defer src="/Faith-and-Fellowship/search.js"></script><script defer src="/Faith-and-Fellowship/share.js"></script><script defer src="/Faith-and-Fellowship/push.js"></script>'
    (OUT / "index.html").write_text(shell("A little space to grow in faith", "Honest Christian reflections on scripture, grace, and following Jesus in everyday life.", home, BASE + "/", extra, image_url=posts[0].get("image", "") if posts else ""), encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + BASE + "/sitemap.xml\n", encoding="utf-8")
    urls = [f"<url><loc>{BASE}/</loc></url>"] + [f"<url><loc>{BASE}/posts/{re.sub(r'[^a-z0-9-]+', '-', p.get('id','reflection').lower()).strip('-')}/</loc><lastmod>{html.escape(p.get('date',''))}</lastmod></url>" for p in posts]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(urls) + '</urlset>', encoding="utf-8")
    (OUT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="18" fill="#17382f"/><path d="M32 10l5.3 16.7L54 32l-16.7 5.3L32 54l-5.3-16.7L10 32l16.7-5.3z" fill="#e7bd79"/></svg>', encoding="utf-8")
    print(f"Built homepage and {len(posts)} article pages in {OUT}")


if __name__ == "__main__":
    main()
