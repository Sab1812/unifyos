import uuid
from django.db import models


class OrgNode(models.Model):
    """
    A node in the organization graph.
    Can represent a POSITION, ROLE, or DEPARTMENT.
    """

    NODE_TYPES = (
        ("POSITION", "POSITION"),
        ("ROLE", "ROLE"),
        ("DEPARTMENT", "DEPARTMENT"),
    )

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="org_nodes"
    )

    name = models.CharField(max_length=255)

    node_type = models.CharField(
        max_length=20,
        choices=NODE_TYPES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "org_nodes"

    def __str__(self):
        return f"{self.name} [{self.node_type}]"
class OrgEdge(models.Model):
    """
    Relationship between two OrgNodes.
    Defines authority and reporting flow.
    """

    RELATION_TYPES = (
        ("REPORTS_TO", "REPORTS_TO"),
        ("DELEGATES_TO", "DELEGATES_TO"),
        ("TEMP_REPORTS", "TEMP_REPORTS"),
    )

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    from_node = models.ForeignKey(
        OrgNode,
        on_delete=models.CASCADE,
        related_name="outgoing_edges"
    )

    to_node = models.ForeignKey(
        OrgNode,
        on_delete=models.CASCADE,
        related_name="incoming_edges"
    )

    relation = models.CharField(
        max_length=20,
        choices=RELATION_TYPES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "org_edges"
        unique_together = ("from_node", "to_node", "relation")

    def __str__(self):
        return f"{self.from_node} -[{self.relation}]-> {self.to_node}"
