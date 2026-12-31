from django.db import models

from wagtail.admin.panels import FieldPanel
from wagtail.snippets.models import register_snippet


@register_snippet
class Testimonial(models.Model):
    """A client or colleague quote, managed in Wagtail Snippets.

    Content is entered by the site owner; nothing here is auto-generated.
    """

    quote = models.TextField(
        help_text="The testimonial text, in the person's own words.",
    )

    author = models.CharField(
        max_length=200,
        help_text="Name of the person giving the testimonial.",
    )

    role = models.CharField(
        max_length=200,
        blank=True,
        help_text="Their role or title, e.g. GIS Team Lead.",
    )

    company = models.CharField(
        max_length=200,
        blank=True,
        help_text="Their company or team.",
    )

    featured = models.BooleanField(
        default=True,
        help_text="Show this testimonial on the home page.",
    )

    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first).",
    )

    panels = [
        FieldPanel("quote"),
        FieldPanel("author"),
        FieldPanel("role"),
        FieldPanel("company"),
        FieldPanel("featured"),
        FieldPanel("order"),
    ]

    class Meta:
        ordering = ["order", "author"]
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"

    def __str__(self):
        if self.company:
            return f"{self.author} ({self.company})"
        return self.author
