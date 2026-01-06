from django.urls import path
from core.views.auth import RegisterAPIView, LoginAPIView, LogoutAPIView

from core.views.project import (
    ProjectListCreateAPIView,
    ProjectDetailAPIView,
    ProjectStatsAPIView
)
from core.views.task import TaskListCreateAPIView, TaskDetailAPIView, TaskAssignAPIView, TaskCommentCreateAPIView, MyTasksAPIView, TaskExportCSVAPIView

from core.views.analytics import AnalyticsDashboardAPIView, UserProductivityAPIView, AuditLogListAPIView, AuditLogExportCSVAPIView


urlpatterns = [

    # Auth
    path("auth/register/", RegisterAPIView.as_view(), name="register"),
    path("auth/login/", LoginAPIView.as_view(), name="login"),
    path("auth/logout/", LogoutAPIView.as_view(), name="logout"),


    # Projects
    path('projects/', ProjectListCreateAPIView.as_view(), name='project-list-create'),
    path('projects/<int:pk>/', ProjectDetailAPIView.as_view(), name='project-detail'),
    path('projects/<int:pk>/stats/', ProjectStatsAPIView.as_view(), name='project-stats'),

    # Tasks
    path('tasks/', TaskListCreateAPIView.as_view(), name='task-list-create'),
    path('tasks/my-tasks/', MyTasksAPIView.as_view(), name='my-tasks'),
    path('tasks/<int:pk>/', TaskDetailAPIView.as_view(), name='task-detail'),
    path('tasks/<int:pk>/assign/', TaskAssignAPIView.as_view(), name='task-assign'),
    path('tasks/<int:pk>/comments/', TaskCommentCreateAPIView.as_view(), name='task-comment-create'),

    # CSV Export Tasks
    path('export/tasks/', TaskExportCSVAPIView.as_view(), name='export-tasks'),

    # Analytics 
    path("analytics/dashboard/", AnalyticsDashboardAPIView.as_view(), name="analytics-dashboard"),
    path("analytics/user-productivity/", UserProductivityAPIView.as_view(), name="user-productivity"),
    path("audit-logs/", AuditLogListAPIView.as_view(), name="audit-log-list"),

    # CSV Export Audit Logs
    path("export/audit-logs/", AuditLogExportCSVAPIView.as_view(), name="export-audit-logs"),
]

