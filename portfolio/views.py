from django.shortcuts import get_object_or_404, render

from .models import Project


def home(request):
    projects = Project.objects.filter(featured=True)
    return render(request, "portfolio/home.html", {"projects": projects})


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, "portfolio/project_detail.html", {"project": project})
