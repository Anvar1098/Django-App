from django.contrib import admin
from .models import Task, Category, Comment, ActivityLog, Notification, UserProfile

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'color', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'status', 'priority', 'due_date', 'created_at']
    list_filter = ['user', 'category', 'status', 'priority', 'is_completed', 'created_at']
    search_fields = ['title', 'description']
    date_hierarchy = 'created_at'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'user', 'content', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['content', 'task__title']
    date_hierarchy = 'created_at'

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['task', 'user', 'action_type', 'created_at']
    list_filter = ['action_type', 'user', 'created_at']
    search_fields = ['description', 'task__title']
    date_hierarchy = 'created_at'
    readonly_fields = ['task', 'user', 'action_type', 'description', 'created_at']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'task', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'user', 'created_at']
    search_fields = ['message', 'task__title']
    date_hierarchy = 'created_at'
    readonly_fields = ['user', 'task', 'notification_type', 'message', 'created_at']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'location', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email', 'phone', 'location']
    date_hierarchy = 'created_at'
