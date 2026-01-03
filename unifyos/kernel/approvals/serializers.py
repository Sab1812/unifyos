from rest_framework import serializers
from .models import ApprovalInstance, ApprovalAction


class ApprovalInstanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalInstance
        fields = [
            "id",
            "entity_type",
            "entity_id",
            "status",
            "current_step",
            "created_at",
        ]


class ApprovalActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalAction
        fields = [
            "id",
            "actor_id",
            "actor_type",
            "action",
            "remarks",
            "acted_at",
        ]
class ApprovalActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalAction
        fields = [
            "id",
            "actor_id",
            "actor_type",
            "action",
            "remarks",
            "created_at",
        ]
class ApprovalActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalAction
        fields = [
            "id",
            "actor_id",
            "actor_type",
            "action",
            "remarks",
            "created_at",
            "metadata",
        ]
