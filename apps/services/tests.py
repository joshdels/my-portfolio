from unittest.mock import patch

from django.apps import apps
from django.contrib.auth.models import AnonymousUser
from django.core.cache import cache
from django.db import OperationalError
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import get_resolver, path, resolve, reverse
from wagtail.models import Page, Site

from apps.porfolio.models import HomePage
from config.urls import custom_500
from config.middleware import PublicPageCacheMiddleware


def broken_view(request):
    raise RuntimeError("Simulated application failure")


urlpatterns = [path("broken/", broken_view)]
handler500 = "config.urls.custom_500"


class ServicesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        home = root.add_child(instance=HomePage(title="Home", slug="home-services"))
        site = Site.objects.get(is_default_site=True)
        site.root_page = home
        site.hostname = "testserver"
        site.port = 80
        site.save()

    def test_placeholder_metadata_navigation_and_contact(self):
        response = self.client.get(reverse("services:index"))
        self.assertContains(response, "How I approach GIS work.")
        self.assertContains(response, "Map production &amp; GIS/CAD support")
        self.assertContains(response, 'href="/services/" aria-current="page"')
        self.assertContains(response, 'href="/guest/contact/"')
        self.assertContains(response, 'href="http://testserver/services/"')
        self.assertNotContains(response, 'content="noindex, follow"')
        self.assertContains(response, 'application/ld+json')
        self.assertNotContains(response, "Page not found")
        self.assertNotContains(self.client.get("/sitemap.xml"), "/services/")
        self.assertEqual(self.client.head("/services/").status_code, 200)
        self.assertEqual(self.client.post("/services/").status_code, 405)

    def test_relocated_app_retains_database_identity(self):
        config = apps.get_app_config("porfolio")
        self.assertEqual(config.name, "apps.porfolio")
        self.assertEqual(HomePage._meta.db_table, "porfolio_homepage")
        self.assertFalse(list(apps.get_app_config("services").get_models()))

    def test_services_route_takes_precedence_over_wagtail(self):
        match = resolve("/services/")
        self.assertEqual(match.view_name, "services:index")
        response = self.client.get("/services/")
        self.assertTemplateUsed(response, "services/index.html")
        self.assertTemplateUsed(response, "porfolio/base.html")

    def test_health_endpoint_is_dependency_free(self):
        response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")

    def test_query_parameters_do_not_change_placeholder_canonical(self):
        response = self.client.get("/services/?q=parcels&type=1")
        self.assertContains(response, '<link rel="canonical" href="http://testserver/services/">', html=True)
        self.assertContains(response, 'content="noindex, follow"')
        self.assertNotContains(response, "application/ld+json")


@override_settings(PUBLIC_PAGE_CACHE_SECONDS=60)
class PublicPageCacheMiddlewareTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.factory = RequestFactory()
        self.calls = 0

        def view(request):
            self.calls += 1
            return HttpResponse(f"response {self.calls}")

        self.middleware = PublicPageCacheMiddleware(view)

    def request(self, path):
        request = self.factory.get(path)
        request.user = AnonymousUser()
        return request

    def test_anonymous_public_wagtail_response_is_cached(self):
        first = self.middleware(self.request("/projects/example/"))
        second = self.middleware(self.request("/projects/example/"))

        self.assertEqual(first.content, b"response 1")
        self.assertEqual(second.content, b"response 1")
        self.assertEqual(self.calls, 1)

    def test_filter_urls_are_cached_per_query_and_admin_bypasses(self):
        # Identical public filter/search URLs are served from cache (one view
        # call), since they are deterministic and anonymous.
        self.middleware(self.request("/projects/?q=gis"))
        self.middleware(self.request("/projects/?q=gis"))
        self.assertEqual(self.calls, 1)

        # A different query string is a distinct cache entry.
        self.middleware(self.request("/projects/?q=survey"))
        self.assertEqual(self.calls, 2)

        # Admin is never cached and is marked no-cache.
        admin_response = self.middleware(self.request("/admin/"))
        self.assertEqual(self.calls, 3)
        self.assertIn("no-cache", admin_response.headers["Cache-Control"])


class ServerErrorTests(SimpleTestCase):
    def test_error_template_is_independent_of_database_and_static_storage(self):
        with patch("wagtail.models.Site.find_for_request", side_effect=OperationalError):
            with patch("django.contrib.staticfiles.storage.staticfiles_storage.url", side_effect=ValueError):
                response = custom_500(RequestFactory().get("/broken/"))
        self.assertContains(response, "Something went wrong.", status_code=500)
        self.assertContains(response, 'content="noindex, nofollow"', status_code=500)
        self.assertNotContains(response, "application/ld+json", status_code=500)

    @override_settings(DEBUG=False, ROOT_URLCONF=__name__)
    def test_django_uses_error_handler_for_uncaught_exceptions(self):
        self.client.raise_request_exception = False
        response = self.client.get("/broken/")
        self.assertContains(response, "Something went wrong.", status_code=500)

    def test_production_urlconf_registers_standalone_error_handler(self):
        self.assertIs(get_resolver("config.urls").resolve_error_handler(500), custom_500)

    @override_settings(DEBUG=False, ROOT_URLCONF=__name__)
    def test_error_response_does_not_expose_exception_details(self):
        self.client.raise_request_exception = False
        response = self.client.get("/broken/")
        self.assertNotContains(response, "Simulated application failure", status_code=500)
        self.assertNotContains(response, "Traceback", status_code=500)
        self.assertContains(response, '<a href="/">Back to homepage</a>', status_code=500, html=True)
