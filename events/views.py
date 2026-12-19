# events/views.py
from decimal import Decimal
from django.db.models import F, Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_active", "category__slug"]
    search_fields = ["title", "description"]
    ordering_fields = ["price", "start_time", "registered_count"]

    def get_queryset(self):
        qs = Event.objects.active_catalog()
        if self.request.query_params.get("include_inactive") == "true":
            qs = Event.objects.all().select_related("category", "organizer").prefetch_related("attendees")

        if self.request.query_params.get("budget_or_webdev") == "true":
            qs = qs.filter(Q(price__lt=Decimal("50.00")) | Q(category__slug="web-dev"))

        if self.request.query_params.get("overcapacity") == "true":
            qs = qs.filter(registered_count__gt=F("max_capacity"))

        return qs


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all().select_related("category", "organizer").prefetch_related("attendees")
    serializer_class = EventSerializer

#Helper Logic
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