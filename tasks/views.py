from django.shortcuts import render
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from django.contrib.auth import get_user_model
from .models import Task
from .serializers import UserSerializer, TaskSerializer
from .permissions import IsOwner

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]  # allow sign-up; you might restrict some ops

    def get_permissions(self):
        # allow anyone to create a user, but require auth for other actions
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]  # adjust as desired (or IsAuthenticated & owner checks)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['status', 'priority', 'due_date']
    ordering_fields = ['due_date', 'priority']
    search_fields = ['title', 'description']

    def get_queryset(self):
        # ensure users only see their own tasks
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        # prevent editing if task is completed (unless status set to pending)
        instance = self.get_object()
        # If instance is completed and the incoming data doesn't set status back to pending, disallow
        incoming_status = self.request.data.get('status', None)
        if instance.status == Task.Status.COMPLETED and incoming_status != Task.Status.PENDING:
            # cannot edit a completed task unless reverting it to pending
            raise serializers.ValidationError("Cannot edit a completed task. Revert it to pending first.")
        serializer.save()

    @action(detail=True, methods=['patch'], url_path='complete')
    def mark_complete(self, request, pk=None):
        task = self.get_object()
        if task.status == Task.Status.COMPLETED:
            return Response({'detail': 'Task already completed.'}, status=status.HTTP_400_BAD_REQUEST)
        task.status = Task.Status.COMPLETED
        task.completed_at = timezone.now()
        task.save()
        return Response(self.get_serializer(task).data)

    @action(detail=True, methods=['patch'], url_path='incomplete')
    def mark_incomplete(self, request, pk=None):
        task = self.get_object()
        if task.status == Task.Status.PENDING:
            return Response({'detail': 'Task is already pending/incomplete.'}, status=status.HTTP_400_BAD_REQUEST)
        task.status = Task.Status.PENDING
        task.completed_at = None
        task.save()
        return Response(self.get_serializer(task).data)


# Create your views here.
