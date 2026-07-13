from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Project(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    tagline = models.CharField(
        max_length=200,
        help_text="One line describing the problem this project solves.",
    )
    description = models.TextField(
        help_text="Longer case-study description. Plain text, one paragraph per line."
    )
    tech_stack = models.CharField(
        max_length=200,
        help_text="Comma-separated, e.g. 'Django, PostgreSQL, HTMX'",
    )
    role = models.CharField(max_length=120, blank=True)
    year = models.PositiveIntegerField()
    live_url = models.URLField(blank=True)
    repo_url = models.URLField(blank=True)
    cover_image = models.ImageField(upload_to="projects/", blank=True, null=True)
    featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "-year"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("portfolio:project_detail", args=[self.slug])

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]

    @property
    def description_paragraphs(self):
        return [p.strip() for p in self.description.split("\n") if p.strip()]
