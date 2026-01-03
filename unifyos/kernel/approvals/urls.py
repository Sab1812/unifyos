from django.urls import path
from .views import (
    TriggerApprovalView,
    ApprovalDetailView,
    ApprovalInboxView,
    ApprovalActionView,
    CEODashboardView,
    BreakGlassOverrideView,
    CEOAIAdvisoryView,
    CEOAINarrativeView,
    CEOBriefingView,
    CEODepartmentIntelligenceView,
    ApprovalAIAdviceView,
    ApprovalTimelineView,
)

urlpatterns = [
    path("approvals/trigger/", TriggerApprovalView.as_view()),
    path("approvals/inbox/", ApprovalInboxView.as_view()),
    path("approvals/<uuid:pk>/", ApprovalDetailView.as_view()),
    path("approvals/<uuid:pk>/<str:action>/", ApprovalActionView.as_view()),
    path("ceo/dashboard/", CEODashboardView.as_view()),
    path(
    "approvals/<uuid:pk>/break-glass/",
    BreakGlassOverrideView.as_view()
),
    path(
    "approvals/<uuid:pk>/timeline/", ApprovalTimelineView.as_view(), ), 
   
    path("ceo/ai-advisory/", CEOAIAdvisoryView.as_view()),
    path("ceo/ai-narrative/", CEOAINarrativeView.as_view()),
    path("ceo/briefing/", CEOBriefingView.as_view()),
    path("ceo/departments/", CEODepartmentIntelligenceView.as_view()),
    path("approvals/<uuid:pk>/ai-advice/", ApprovalAIAdviceView.as_view()),


]
