from django.contrib import admin
from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id','title','user','status','priority','due_date','completed_at')
    list_filter = ('status','priority','due_date')
    search_fields = ('title','description','user__username')


# Register your models here.
