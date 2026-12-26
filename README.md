# sajeykslabs.com

My portfolio. Plain HTML, built from one content file and hosted on GitHub Pages.

| To change | Edit |
| --- | --- |
| Products, articles, contact links | `content.toml` |
| Other page text and layout | `templates/` |
| Styles and scripts | `static/` |

Preview it at http://localhost:8000:

```sh
uv run build.py && uv run python -m http.server -d dist
```

Pushing to `main` builds and publishes the site.
