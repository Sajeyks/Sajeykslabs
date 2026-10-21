from django.shortcuts import get_object_or_404, render

from .models import Article, Milestone, Project

TECH_CATEGORIES = [
    (
        "Backend & Data",
        ["Django", "REST API", "PostgreSQL", "Redis", "PyMuPDF", "SeaweedFS", "ClamAV", "k-means clustering"],
    ),
    (
        "Infrastructure & DevOps",
        ["Docker", "Docker Compose", "Celery", "Celery Beat", "Traefik", "S3 backups", "Cloudflare"],
    ),
    (
        "Networking & Identity",
        ["FreeRADIUS", "MikroTik RouterOS API", "WireGuard"],
    ),
    (
        "Integrations",
        ["Google Calendar API", "Google Cloud Vision"],
    ),
    (
        "Payments & Messaging",
        ["Paystack", "Stalwart Mail"],
    ),
    (
        "Frontend & Client",
        ["Bootstrap", "JavaScript", "Client-side JavaScript"],
    ),
]


def _architecture_groups(projects):
    """Group every tech used across projects by category, keeping track of
    which projects use each one so the template can trace tools back to them."""
    used_by = {}
    for project in projects:
        for tech in project.tech_list:
            used_by.setdefault(tech, []).append(project)

    categorized = set()
    groups = []
    for label, known in TECH_CATEGORIES:
        present = [(t, used_by[t]) for t in known if t in used_by]
        if present:
            groups.append((label, present))
            categorized.update(t for t, _ in present)

    other = [(t, ps) for t, ps in used_by.items() if t not in categorized]
    if other:
        groups.append(("Other", other))

    return groups


def _build_log(projects):
    by_year = {}
    for project in projects:
        by_year.setdefault(project.year, []).append(project)
    return sorted(by_year.items())


def home(request):
    projects = list(Project.objects.filter(featured=True))
    articles = Article.objects.all()
    milestones = Milestone.objects.all()
    build_log = _build_log(projects)
    all_tech = []
    for project in projects:
        all_tech.extend(t for t in project.tech_list if t not in all_tech)
    return render(
        request,
        "portfolio/home.html",
        {
            "projects": projects,
            "articles": articles,
            "milestones": milestones,
            "architecture_groups": _architecture_groups(projects),
            "build_log": build_log,
            "first_year": build_log[0][0] if build_log else None,
            "all_tech": all_tech,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, "portfolio/project_detail.html", {"project": project})
