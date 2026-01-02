from django.contrib import admin
from .models import Task, Category, Comment, ActivityLog, Notification, UserProfile, Attachment, Note, Notebook, Tag, Project, Drawing, Project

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

@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'user', 'task', 'file_type', 'file_size', 'uploaded_at']
    list_filter = ['file_type', 'user', 'uploaded_at']
    search_fields = ['file_name', 'user__username', 'task__title']
    date_hierarchy = 'uploaded_at'
    readonly_fields = ['file_size', 'file_type', 'uploaded_at']

@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'notebook', 'is_pinned', 'is_archived', 'created_at']
    list_filter = ['is_pinned', 'is_archived', 'user', 'notebook', 'created_at']
    search_fields = ['title', 'content', 'user__username']
    date_hierarchy = 'created_at'
    filter_horizontal = ['tags']

@admin.register(Notebook)
class NotebookAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'color', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name', 'user__username']

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'color']
    list_filter = ['user']
    search_fields = ['name', 'user__username']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'status', 'is_template', 'start_date', 'end_date', 'created_at']
    list_filter = ['user', 'status', 'is_template', 'created_at']
    search_fields = ['name', 'description', 'user__username']
    date_hierarchy = 'created_at'

@admin.register(Drawing)
class DrawingAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'task', 'note', 'project', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name', 'user__username']
    date_hierarchy = 'created_at'
    raw_id_fields = ['task', 'note', 'project']
