from django.test import TestCase
from django.urls import reverse

from .models import Project
from .views import _build_log


def make_project(title, year, tech, color="sky", order=0):
    return Project.objects.create(
        title=title,
        tagline=f"{title} tagline",
        problem="Problem.",
        solution="Solution.",
        tech_stack=tech,
        year=year,
        color=color,
        order=order,
        live_url=f"https://{title.lower()}.com",
    )


class BuildLogTests(TestCase):
    def test_groups_projects_by_year_in_order(self):
        a = make_project("Alpha", 2025, "Django")
        b = make_project("Beta", 2024, "Django")
        c = make_project("Gamma", 2025, "Django")
        self.assertEqual(_build_log([a, b, c]), [(2024, [b]), (2025, [a, c])])


class PageTests(TestCase):
    def setUp(self):
        self.project = make_project("Alpha", 2024, "Django, Redis", color="coral")

    def test_home_renders_without_bootstrap(self):
        response = self.client.get(reverse("portfolio:home"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "bootstrap")
        self.assertContains(response, 'class="card c-coral"')
        self.assertNotContains(response, "Redis")

    def test_health_check(self):
        self.assertEqual(self.client.get("/healthz/").status_code, 200)

    def test_stylesheet_url_carries_content_hash(self):
        response = self.client.get(reverse("portfolio:home"))
        self.assertRegex(response.content.decode(), r'/static/css/style\.css\?v=[0-9a-f]{10}"')

    def test_project_detail_uses_product_colour(self):
        response = self.client.get(self.project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "case-study c-coral")
        self.assertContains(response, "Built with Django, Redis.")
