from django.shortcuts import get_object_or_404, render

from .models import Article, Milestone, Project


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
    return render(
        request,
        "portfolio/home.html",
        {
            "projects": projects,
            "articles": articles,
            "milestones": milestones,
            "build_log": build_log,
            "first_year": build_log[0][0] if build_log else None,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, "portfolio/project_detail.html", {"project": project})
