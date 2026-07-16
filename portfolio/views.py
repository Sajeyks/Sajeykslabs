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
        "Payments & Messaging",
        ["Paystack", "Stalwart Mail"],
    ),
    (
        "Frontend & Client",
        ["Bootstrap", "JavaScript", "Client-side JavaScript"],
    ),
]


def _architecture_groups(projects):
    all_tech = []
    for project in projects:
        for tech in project.tech_list:
            if tech not in all_tech:
                all_tech.append(tech)

    categorized = set()
    groups = []
    for label, known in TECH_CATEGORIES:
        present = [t for t in known if t in all_tech]
        if present:
            groups.append((label, present))
            categorized.update(present)

    other = [t for t in all_tech if t not in categorized]
    if other:
        groups.append(("Other", other))

    return groups


def home(request):
    projects = Project.objects.filter(featured=True)
    articles = Article.objects.all()
    milestones = Milestone.objects.all()
    architecture_groups = _architecture_groups(projects)
    return render(
        request,
        "portfolio/home.html",
        {
            "projects": projects,
            "articles": articles,
            "milestones": milestones,
            "architecture_groups": architecture_groups,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, "portfolio/project_detail.html", {"project": project})
