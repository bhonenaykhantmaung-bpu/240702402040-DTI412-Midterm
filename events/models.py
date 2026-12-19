from decimal import Decimal
from django.conf import settings
from django.db import models
from django.db.models import F, Q


class EventQuerySet(models.QuerySet):
    def active_with_relations(self):
        return (
            self.filter(is_active=True)
            .select_related("category", "organizer")
            .prefetch_related("attendees")
        )


class EventManager(models.Manager):
    def get_queryset(self):
        return EventQuerySet(self.model, using=self._db)

    def active_catalog(self):
        return self.get_queryset().active_with_relations()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="events"
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organized_events",
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="attended_events",
        blank=True,
    )
    price = models.DecimalField(max_digits=8, decimal_places=2)
    max_capacity = models.PositiveIntegerField()
    registered_count = models.PositiveIntegerField(default=0)
    start_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    class Meta:
        ordering = ["-start_time"]
        indexes = [
            models.Index(fields=["is_active", "start_time"]),
        ]

    def __str__(self):
        return self.title


# Helper Logic
def get_budget_or_webdev_events():
    return (
        Event.objects.active_catalog()
        .filter(Q(price__lt=Decimal("50.00")) | Q(category__slug="web-dev"))
    )


def get_overcapacity_events():
    return (
        Event.objects.active_catalog()
        .filter(registered_count__gt=F("max_capacity"))
    )
