from rest_framework.views import APIView
import csv
from django.http import StreamingHttpResponse
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone

from core.models import Task, User, TaskComment
from core.serializers.task import TaskSerializer, TaskCommentSerializer
from core.permissions import IsOwnerOrAdmin
from rest_framework.permissions import IsAuthenticated


class TaskListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        List all active tasks (tenant-scoped via DB router)
        """
        tasks = Task.objects.filter(is_active=True)
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """
        Create a new task
        """
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            task = serializer.save()
            return Response(TaskSerializer(task).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class TaskDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        task = get_object_or_404(Task, pk=pk, is_active=True)
        self.check_object_permissions(self.request, task)
        return task

    def get(self, request, pk):
        task = self.get_object(pk)
        serializer = TaskSerializer(task)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        task = self.get_object(pk)
        serializer = TaskSerializer(task, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        task = self.get_object(pk)

        task.is_active = False
        task.deleted_at = timezone.now()
        task.save()

        return Response(status=status.HTTP_204_NO_CONTENT)

    def get_permissions(self):
        """
        Apply object-level permission (owner or admin)
        """
        return [IsOwnerOrAdmin()]


class TaskAssignAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk, is_active=True)

        # Object-level permission check
        self.check_object_permissions(request, task)

        user_id = request.data.get("user_id")
        if not user_id:
            return Response(
                {"detail": "user_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        assignee = get_object_or_404(User, pk=user_id)

        # Assign task
        task.assigned_to = assignee
        task.save(update_fields=["assigned_to"])

        return Response(
            {
                "detail": "Task assigned successfully",
                "task_id": task.id,
                "assigned_to": {
                    "id": assignee.id,
                    "username": assignee.username
                }
            },
            status=status.HTTP_200_OK
        )

    def get_permissions(self):
        return [IsOwnerOrAdmin()]


class TaskCommentCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk, is_active=True)

        # Object-level permission:
        # owner OR admin OR assigned user
        self.check_object_permissions(request, task)

        comment_text = request.data.get("comment")
        if not comment_text:
            return Response(
                {"detail": "comment is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        comment = TaskComment.objects.create(
            task=task,
            user=request.user,
            comment=comment_text
        )

        serializer = TaskCommentSerializer(comment)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def get_permissions(self):
        return [IsOwnerOrAdmin()]



class MyTasksAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tasks = Task.objects.filter(
            assigned_to=request.user,
            is_active=True
        )

        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class TaskExportCSVAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Admin-only check
        if request.user.role != 'admin':
            return Response(
                {"detail": "Only admins can export tasks."},
                status=status.HTTP_403_FORBIDDEN
            )

        tasks = Task.objects.filter(is_active=True).select_related(
            'project', 'assigned_to'
        )

        response = StreamingHttpResponse(
            content_type='text/csv'
        )
        response['Content-Disposition'] = 'attachment; filename="tasks.csv"'

        writer = csv.writer(response)

        # CSV Header
        writer.writerow([
            'Task ID',
            'Title',
            'Project',
            'Status',
            'Priority',
            'Assigned To',
            'Due Date',
            'Created At'
        ])

        # CSV Rows
        for task in tasks:
            writer.writerow([
                task.id,
                task.title,
                task.project.name if task.project else '',
                task.status,
                task.priority,
                task.assigned_to.username if task.assigned_to else '',
                task.due_date,
                task.created_at
            ])

        return response
