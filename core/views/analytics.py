import csv
from django.http import StreamingHttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db.models import Count

from core.models import Project, Task, AuditLog


class AnalyticsDashboardAPIView(APIView):

    def get(self, request):
        now = timezone.now().date()

        # Total projects
        total_projects = Project.objects.count()

        # Tasks by status
        task_status_qs = (
            Task.objects
            .filter(is_active=True)
            .values("status")
            .annotate(count=Count("id"))
        )

        tasks_by_status = {
            item["status"]: item["count"]
            for item in task_status_qs
        }

        # Overdue tasks (not done & due_date < today)
        overdue_tasks = Task.objects.filter(
            is_active=True,
            due_date__lt=now
        ).exclude(status="done").count()

        response = {
            "total_projects": total_projects,
            "tasks_by_status": tasks_by_status,
            "overdue_tasks": overdue_tasks,
        }

        return Response(response, status=status.HTTP_200_OK)


class UserProductivityAPIView(APIView):
    def get(self, request):
        productivity_qs = (
            Task.objects
            .filter(
                is_active=True,
                status="done",
                assigned_to__isnull=False
            )
            .values(
                "assigned_to__id",
                "assigned_to__username"
            )
            .annotate(completed_tasks=Count("id"))
            .order_by("-completed_tasks")
        )

        response = [
            {
                "user_id": item["assigned_to__id"],
                "username": item["assigned_to__username"],
                "completed_tasks": item["completed_tasks"],
            }
            for item in productivity_qs
        ]

        return Response(response, status=status.HTTP_200_OK)


class AuditLogListAPIView(APIView):
    def get(self, request):
        # 🔒 Admin-only check
        if request.user.role != "admin":
            return Response(
                {"detail": "Only admins can view audit logs."},
                status=status.HTTP_403_FORBIDDEN
            )

        audit_logs = (
            AuditLog.objects
            .select_related("user", "organization")
            .order_by("-timestamp")
        )

        response = [
            {
                "id": log.id,
                "action": log.action,
                "model_name": log.model_name,
                "object_id": log.object_id,
                "user": {
                    "id": log.user.id,
                    "username": log.user.username,
                    "role": log.user.role,
                },
                "organization": log.organization.organization_id,
                "changes": log.changes,
                "ip_address": log.ip_address,
                "timestamp": log.timestamp,
            }
            for log in audit_logs
        ]

        return Response(response, status=status.HTTP_200_OK)


class AuditLogExportCSVAPIView(APIView):

    def get(self, request):
        # 🔒 Admin-only check
        if request.user.role != "admin":
            return Response(
                {"detail": "Only admins can export audit logs."},
                status=status.HTTP_403_FORBIDDEN
            )

        audit_logs = (
            AuditLog.objects
            .select_related("user", "organization")
            .order_by("-timestamp")
        )

        response = StreamingHttpResponse(
            content_type="text/csv"
        )
        response["Content-Disposition"] = (
            'attachment; filename="audit_logs.csv"'
        )

        writer = csv.writer(response)

        # CSV Header
        writer.writerow([
            "Log ID",
            "Action",
            "Model Name",
            "Object ID",
            "User ID",
            "Username",
            "User Role",
            "Organization",
            "IP Address",
            "Timestamp",
            "Changes",
        ])

        # CSV Rows
        for log in audit_logs:
            writer.writerow([
                log.id,
                log.action,
                log.model_name,
                log.object_id,
                log.user.id if log.user else "",
                log.user.username if log.user else "",
                log.user.role if log.user else "",
                log.organization.organization_id if log.organization else "",
                log.ip_address,
                log.timestamp,
                log.changes,
            ])

        return response
