"""Build the site: content.toml + templates/ + static/ -> dist/ (plain HTML).

Preview at http://localhost:8000:
    uv run build.py && uv run python -m http.server -d dist
Pushing to main builds and publishes it (.github/workflows/deploy.yml).
After changing products, redraw the README cards: uv run .github/readme/make.py
"""

import hashlib
import shutil
import tomllib
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
COLORS = {"sky", "coral", "mint", "lilac", "butter", "indigo"}
REQUIRED = ("title", "slug", "year", "color", "tagline", "roles", "tech", "problem", "solution")
OPTIONAL = {"highlight": "", "live_url": "", "repo_url": "", "features": [], "lessons": []}


def load_content():
    content = tomllib.loads((ROOT / "content.toml").read_text(encoding="utf-8"))
    slugs = set()
    for project in content["projects"]:
        name = project.get("title", "a project with no title")
        missing = [field for field in REQUIRED if not project.get(field)]
        unknown = project.keys() - set(REQUIRED) - OPTIONAL.keys()
        if missing or unknown:
            raise SystemExit(f"content.toml, {name}: missing {missing}, unknown {sorted(unknown)}")
        if project["color"] not in COLORS:
            raise SystemExit(f"content.toml, {name}: color must be one of {sorted(COLORS)}")
        if project["slug"] in slugs:
            raise SystemExit(f"content.toml, {name}: slug {project['slug']!r} is used twice")
        slugs.add(project["slug"])
        for field, default in OPTIONAL.items():
            project.setdefault(field, default)
    return content


def by_year(projects):
    years = {}
    for project in projects:
        years.setdefault(project["year"], []).append(project)
    return sorted(years.items())


def static(name):
    """Static URL with a content hash, so browsers refetch a file after it changes."""
    digest = hashlib.sha256((ROOT / "static" / name).read_bytes()).hexdigest()[:10]
    return f"/static/{name}?v={digest}"


def domain(url):
    return url.split("://", 1)[-1].strip("/")


def write(path, html):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def build():
    content = load_content()
    projects = content["projects"]
    log = by_year(projects)

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["domain"] = domain
    env.globals.update(static=static, site=content["site"], build_year=date.today().year)

    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "static", DIST / "static")
    write(
        DIST / "index.html",
        env.get_template("home.html").render(
            projects=projects,
            articles=content.get("articles", []),
            build_log=log,
            first_year=log[0][0],
        ),
    )
    for project in projects:
        write(
            DIST / "work" / project["slug"] / "index.html",
            env.get_template("project.html").render(project=project),
        )
    print(f"Built {len(projects) + 1} pages in {DIST.name}/")


if __name__ == "__main__":
    build()
