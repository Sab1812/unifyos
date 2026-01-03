from django.urls import path
from .views import (
    CEOPredictiveDashboard,
    CEOCommandCenterView,
)

urlpatterns = [
    path("ceo/command-center/", CEOCommandCenterView.as_view()),
    path("ceo/predictive/", CEOPredictiveDashboard.as_view()),
]
