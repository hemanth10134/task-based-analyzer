# tasks/urls.py
from django.urls import path
from .views import AnalyzeTasksView, SuggestTasksView

urlpatterns = [
    # This maps the URL to the View
    path('analyze/', AnalyzeTasksView.as_view(), name='analyze-tasks'),
    path('suggest/', SuggestTasksView.as_view(), name='suggest-tasks'),
]