"""Pre-generate image renditions used by public templates.

The first public request for an un-rendered image pulls the original from
Backblaze B2 over the network and resizes it inline, which is the biggest
single source of a slow cold page load. Running this at deploy time (after
``migrate``) makes that cost idempotent and keeps it off the request path.

Renditions are stored in the default (B2) storage and persist across deploys,
so repeat runs only generate what is genuinely missing.
"""

from django.core.management.base import BaseCommand

from apps.porfolio.models.projects import Project, ProjectImage

# Every rendition filter referenced by the public templates and SEO metadata.
# Keep this in sync with project_card.html, project.html, and seo.py.
RENDITION_FILTERS = (
    "width-480",
    "width-900",
    "width-800",
    "width-1600",
    "fill-1200x630",
)


class Command(BaseCommand):
    help = "Pre-generate image renditions used by public project pages."

    def handle(self, *args, **options):
        live_project_ids = Project.objects.live().public().values_list("pk", flat=True)
        images = {
            item.image
            for item in ProjectImage.objects.filter(
                project_id__in=list(live_project_ids)
            ).select_related("image")
        }

        warmed = 0
        failed = 0
        for image in images:
            try:
                # Batch helper generates any missing renditions in one pass.
                image.get_renditions(*RENDITION_FILTERS)
                warmed += 1
            except Exception as exc:  # noqa: BLE001 - deploy warming is best-effort
                failed += 1
                self.stderr.write(
                    f"Could not warm renditions for image {image.pk}: {exc}"
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Warmed renditions for {warmed} image(s)"
                + (f"; {failed} failed." if failed else ".")
            )
        )
