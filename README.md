# Faith & Fellowship

A fresh, static Christian reflection blog by Alexis Sosa Ramos. Built with original HTML, CSS, JavaScript, and Python; the article text and post metadata were carried over from the previous blog.

## Run locally

Requires Python 3.10 or newer. From the repository root:

```sh
python build.py
python -m http.server 8000 --directory site
```

Then open <http://localhost:8000>.

## Add a reflection

Add a JSON file to `content/posts/` with `id`, `title`, `date` (YYYY-MM-DD), `author`, `excerpt`, `category`, `image`, and `content` fields. The build creates a search-enabled homepage, one static page per reflection, and a sitemap.

## Publish

Push to `main`. GitHub Actions builds and publishes the `site/` directory to GitHub Pages. In the repository settings, set Pages' build source to **GitHub Actions**.
