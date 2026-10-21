from django.test import TestCase
from django.urls import reverse

from .models import Project
from .views import _architecture_groups, _build_log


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


class ArchitectureGroupsTests(TestCase):
    def test_tracks_which_projects_use_each_tech(self):
        a = make_project("Alpha", 2024, "Django, Redis")
        b = make_project("Beta", 2025, "Django, Paystack")
        groups = dict(_architecture_groups([a, b]))

        backend = dict(groups["Backend & Data"])
        self.assertEqual(backend["Django"], [a, b])
        self.assertEqual(backend["Redis"], [a])
        self.assertEqual(dict(groups["Payments & Messaging"])["Paystack"], [b])

    def test_unknown_tech_goes_to_other(self):
        a = make_project("Alpha", 2024, "Something New")
        groups = dict(_architecture_groups([a]))
        self.assertEqual(dict(groups["Other"])["Something New"], [a])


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
        self.assertContains(response, 'data-projects="alpha "')

    def test_stylesheet_url_carries_content_hash(self):
        response = self.client.get(reverse("portfolio:home"))
        self.assertRegex(response.content.decode(), r'/static/css/style\.css\?v=[0-9a-f]{10}"')

    def test_project_detail_uses_product_colour(self):
        response = self.client.get(self.project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "case-study c-coral")
