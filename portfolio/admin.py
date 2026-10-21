from django.contrib import admin

from .models import Article, Milestone, Project, ProjectImage


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "color", "featured", "order")
    list_filter = ("featured", "year")
    search_fields = ("title", "tagline", "tech_stack")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("order", "-year")
    inlines = [ProjectImageInline]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "publisher", "published_on", "order")
    list_filter = ("publisher",)
    search_fields = ("title", "publisher")
    ordering = ("order", "-published_on")


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ("period", "title", "order")
    ordering = ("order",)
