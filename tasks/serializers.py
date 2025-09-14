from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Task
from django.utils import timezone

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        if 'password' in validated_data:
            pw = validated_data.pop('password')
            instance.set_password(pw)
        return super().update(instance, validated_data)


class TaskSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'due_date', 'priority',
            'status', 'completed_at', 'user', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'completed_at', 'created_at', 'updated_at', 'user']

    def validate_due_date(self, value):
        # due date must be in the future
        if value <= timezone.now():
            raise serializers.ValidationError("Due date must be in the future.")
        return value

    def validate(self, data):
        # If status is completed on update/create, set completed_at (but business rule
        # might require marking done via dedicated endpoint; here we allow if provided)
        # We'll enforce edit restrictions in the view.
        return data
