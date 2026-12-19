# events/serializers.py
from rest_framework import serializers
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source="category", read_only=True)
    organizer_email = serializers.EmailField(source="organizer.email", read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "category",
            "category_detail",
            "organizer",
            "organizer_email",
            "attendees",
            "price",
            "max_capacity",
            "registered_count",
            "start_time",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_max_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("max_capacity must be greater than 0.")
        return value
