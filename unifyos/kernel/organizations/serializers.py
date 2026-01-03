from rest_framework import serializers
from .models import Organization


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "legal_name",
            "industry",
            "timezone",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]
