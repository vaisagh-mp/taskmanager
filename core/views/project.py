from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Count

from core.models import Project, Task
from core.serializers.project import ProjectSerializer
from core.permissions import IsAdmin
from rest_framework.permissions import IsAuthenticated



class ProjectListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = Project.objects.all()
        serializer = ProjectSerializer(projects, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role != 'admin':
            return Response(
                {"detail": "Only admins can create projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ProjectSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                organization=request.user.organization,
                created_by=request.user
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class ProjectDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        serializer = ProjectSerializer(project)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        if request.user.role != 'admin':
            return Response(
                {"detail": "Only admins can update projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        project = get_object_or_404(Project, pk=pk)
        serializer = ProjectSerializer(project, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        if request.user.role != 'admin':
            return Response(
                {"detail": "Only admins can delete projects."},
                status=status.HTTP_403_FORBIDDEN
            )

        project = get_object_or_404(Project, pk=pk)
        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectStatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)

        # Aggregate task counts by status
        stats = (
            Task.objects
            .filter(project=project, is_active=True)
            .values('status')
            .annotate(count=Count('id'))
        )

        # Convert queryset to dict
        status_counts = {item['status']: item['count'] for item in stats}

        response = {
            "project_id": project.id,
            "project_name": project.name,
            "total_tasks": sum(status_counts.values()),
            "by_status": status_counts
        }

        return Response(response, status=status.HTTP_200_OK)
