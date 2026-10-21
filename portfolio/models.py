from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Project(models.Model):
    COLOR_CHOICES = [
        ("sky", "Sky"),
        ("coral", "Coral"),
        ("mint", "Mint"),
        ("lilac", "Lilac"),
        ("butter", "Butter"),
        ("indigo", "Indigo"),
    ]

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    tagline = models.CharField(
        max_length=200,
        help_text="One line describing what this product is.",
    )
    problem = models.TextField(
        help_text="The operational problem this product solves. One paragraph per line."
    )
    solution = models.TextField(
        help_text="What you built and how it works. One paragraph per line."
    )
    features = models.TextField(
        blank=True,
        help_text="Key features, one per line.",
    )
    responsibilities = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma-separated, e.g. 'Product, Backend, Infrastructure, DevOps, Customer Support, Marketing'",
    )
    tech_stack = models.CharField(
        max_length=300,
        help_text="Comma-separated, e.g. 'Django, PostgreSQL, Redis, Celery'",
    )
    highlight_stat = models.CharField(
        max_length=80,
        blank=True,
        help_text="A single headline metric, e.g. '4,000 monthly active users'",
    )
    lessons = models.TextField(
        blank=True,
        help_text="Lessons learned building and operating this product, one per line.",
    )
    year = models.PositiveIntegerField()
    live_url = models.URLField(blank=True)
    repo_url = models.URLField(blank=True)
    cover_image = models.ImageField(upload_to="projects/", blank=True, null=True)
    color = models.CharField(
        max_length=10,
        choices=COLOR_CHOICES,
        default="sky",
        help_text="Signature colour used for this product across the site.",
    )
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

    @staticmethod
    def _split_lines(text):
        return [line.strip() for line in text.split("\n") if line.strip()]

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]

    @property
    def responsibilities_list(self):
        return [r.strip() for r in self.responsibilities.split(",") if r.strip()]

    @property
    def problem_paragraphs(self):
        return self._split_lines(self.problem)

    @property
    def solution_paragraphs(self):
        return self._split_lines(self.solution)

    @property
    def features_list(self):
        return self._split_lines(self.features)

    @property
    def lessons_list(self):
        return self._split_lines(self.lessons)


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, related_name="gallery", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="projects/gallery/")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.project.title} image {self.order}"


class Article(models.Model):
    title = models.CharField(max_length=200)
    url = models.URLField()
    publisher = models.CharField(max_length=100, help_text="e.g. 'Vultr', 'LinkedIn'")
    summary = models.CharField(max_length=300, blank=True)
    published_on = models.DateField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-published_on"]

    def __str__(self):
        return self.title


class Milestone(models.Model):
    period = models.CharField(max_length=40, help_text="e.g. '2023' or '2024 to present'")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.period}: {self.title}"
