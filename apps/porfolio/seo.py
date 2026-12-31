"""Public crawl endpoints, separate from portfolio business logic."""
from django.contrib.sitemaps import Sitemap
from django.http import HttpResponse
from django.urls import reverse
from wagtail.models import Site


class ContactSitemap(Sitemap):
    def items(self):
        return ["contact"]

    def location(self, item):
        return reverse(item)


def robots(request):
    site = Site.find_for_request(request)
    origin = site.root_url if site else request.build_absolute_uri("/").rstrip("/")
    return HttpResponse(
        "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /django-admin/\n"
        f"Sitemap: {origin}{reverse('sitemap')}\n"
        f"# LLM guide: {origin}/llms.txt\n",
        content_type="text/plain",
    )


def llms_txt(request):
    """Plain-language site summary for generative/answer engines (GEO)."""
    site = Site.find_for_request(request)
    origin = site.root_url if site else request.build_absolute_uri("/").rstrip("/")
    contact = reverse("contact")
    body = (
        "# Joshua De Leon (Joshdels)\n\n"
        "> GIS developer who helps land, planning, and survey teams turn scattered "
        "spatial data into reliable databases, automated maps, and web GIS. Based in "
        "Tagum City, Philippines (UTC+8); available for remote projects with "
        "Australian and international teams.\n\n"
        "## Services\n"
        "- Large spatial data systems: parcel and field datasets into the millions, "
        "modelled in PostGIS and kept fast to query and serve.\n"
        "- GeoAI and remote sensing: machine learning on satellite and drone imagery "
        "for land classification, object and change detection.\n"
        "- Drone mapping and photogrammetry: orthomosaics, elevation models, and "
        "survey-ready layers.\n"
        "- Custom WebGIS and GIS, CAD, BIM integration: browser-based GIS a team can "
        "run from.\n\n"
        "## Tools\n"
        "ArcGIS, QGIS, PostGIS, Python, Django, web mapping, Docker.\n\n"
        "## Links\n"
        f"- Home: {origin}/\n"
        f"- Contact: {origin}{contact}\n"
    )
    return HttpResponse(body, content_type="text/plain; charset=utf-8")
