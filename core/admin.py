from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from core.models import (
    Organization,
    User,
    Project,
    Task,
    TaskComment,
    AuditLog,
)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "organization_id", "created_at")
    search_fields = ("name", "organization_id")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "id",
        "username",
        "email",
        "role",
        "organization",
        "is_active",
        "is_staff",
    )
    list_filter = ("role", "organization", "is_active", "is_staff")
    search_fields = ("username", "email", "phone")
    ordering = ("-date_joined",)

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Organization Info",
            {
                "fields": ("organization", "role", "phone"),
            },
        ),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "status",
        "organization",
        "created_by",
        "created_at",
    )
    list_filter = ("status", "organization")
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "status",
        "priority",
        "project",
        "assigned_to",
        "is_active",
        "due_date",
    )
    list_filter = ("status", "priority", "is_active", "project")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at", "deleted_at")
    ordering = ("-created_at",)

    actions = ["restore_tasks"]

    def restore_tasks(self, request, queryset):
        updated = queryset.update(is_active=True, deleted_at=None)
        self.message_user(
            request,
            f"{updated} task(s) restored successfully."
        )

    restore_tasks.short_description = "Restore selected soft-deleted tasks"


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ("id", "task", "user", "created_at")
    search_fields = ("comment",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "action",
        "model_name",
        "object_id",
        "user",
        "organization",
        "ip_address",
        "timestamp",
    )
    list_filter = ("action", "model_name", "organization")
    search_fields = ("model_name", "user__username", "ip_address")
    readonly_fields = (
        "organization",
        "user",
        "action",
        "model_name",
        "object_id",
        "changes",
        "ip_address",
        "timestamp",
    )
    ordering = ("-timestamp",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
