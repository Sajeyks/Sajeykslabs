from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "featured", "order")
    list_filter = ("featured", "year")
    search_fields = ("title", "tagline", "tech_stack")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("order", "-year")
