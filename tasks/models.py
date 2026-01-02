from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import os

def validate_image_size(image):
    """Validate that image is not too large (max 5MB)"""
    max_size = 5 * 1024 * 1024  # 5MB
    if image.size > max_size:
        raise ValidationError(f'Image size should not exceed 5MB. Current size: {image.size / 1024 / 1024:.2f}MB')

def user_profile_image_path(instance, filename):
    """Generate path for user profile images"""
    ext = filename.split('.')[-1]
    filename = f'profile_{instance.user.id}_{instance.user.username}.{ext}'
    return os.path.join('profile_images', filename)

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_image = models.ImageField(
        upload_to=user_profile_image_path,
        blank=True,
        null=True,
        validators=[validate_image_size],
        help_text="Upload a profile image (max 5MB)"
    )
    bio = models.TextField(max_length=500, blank=True, help_text="Tell us about yourself")
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_profile_image_url(self):
        """Return profile image URL or default avatar"""
        if self.profile_image:
            return self.profile_image.url
        return None  # Return None, template will handle default display

class Category(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#3498db')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ['name']

    def __str__(self):
        return self.name

class Task(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]
    
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    project = models.ForeignKey('Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    parent_task = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subtasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    due_date = models.DateTimeField(blank=True, null=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TODO')
    is_completed = models.BooleanField(default=False)
    reminder_days_before = models.IntegerField(default=1, help_text="Days before due date to send reminder (0 = on due date)")
    email_reminder = models.BooleanField(default=True, help_text="Send email reminder for this task")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['is_completed', '-created_at']

    def __str__(self):
        return self.title
    
    def get_subtasks(self):
        """Get all subtasks of this task"""
        return self.subtasks.all()
    
    def has_subtasks(self):
        """Check if task has subtasks"""
        return self.subtasks.exists()
    
    def get_all_descendants(self):
        """Get all descendant tasks (subtasks and their subtasks)"""
        descendants = []
        for subtask in self.subtasks.all():
            descendants.append(subtask)
            descendants.extend(subtask.get_all_descendants())
        return descendants
    
    def can_be_parent_of(self, potential_child):
        """Check if this task can be a parent of potential_child (prevents circular dependencies)"""
        if potential_child == self:
            return False
        if potential_child in self.get_all_descendants():
            return False
        return True
    
    def check_and_complete_parent(self):
        """Check if all subtasks are completed and auto-complete parent if so"""
        if self.parent_task:
            all_subtasks_completed = all(
                subtask.status == 'COMPLETED' 
                for subtask in self.parent_task.get_subtasks()
            )
            if all_subtasks_completed and self.parent_task.status != 'COMPLETED':
                self.parent_task.status = 'COMPLETED'
                self.parent_task.is_completed = True
                self.parent_task.save()
                # Recursively check parent's parent
                self.parent_task.check_and_complete_parent()


class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.user.username} on {self.task.title}"


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('CREATED', 'Created'),
        ('UPDATED', 'Updated'),
        ('DELETED', 'Deleted'),
        ('STATUS_CHANGED', 'Status Changed'),
        ('PRIORITY_CHANGED', 'Priority Changed'),
        ('CATEGORY_CHANGED', 'Category Changed'),
        ('DUE_DATE_CHANGED', 'Due Date Changed'),
        ('COMMENT_ADDED', 'Comment Added'),
        ('SUBTASK_ADDED', 'Subtask Added'),
    ]
    
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='activities')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        return f"{self.get_action_type_display()} - {self.task.title}"


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('TASK_DUE', 'Task Due'),
        ('TASK_OVERDUE', 'Task Overdue'),
        ('TASK_DUE_SOON', 'Task Due Soon'),
        ('REMINDER', 'Reminder'),
        ('TASK_COMPLETED', 'Task Completed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='task_notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-is_read']

    def __str__(self):
        return f"{self.get_notification_type_display()} - {self.user.username}"
    
    def mark_as_read(self):
        self.is_read = True
        self.save()


def attachment_upload_path(instance, filename):
    """Generate path for attachment files"""
    return f'attachments/{instance.user.id}/{instance.created_at.strftime("%Y/%m/%d")}/{filename}'


class Attachment(models.Model):
    """File attachments for tasks, notes, and projects"""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    note = models.ForeignKey('Note', on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    project = models.ForeignKey('Project', on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to=attachment_upload_path)
    file_name = models.CharField(max_length=255)
    file_size = models.IntegerField(help_text="File size in bytes")
    file_type = models.CharField(max_length=50, help_text="MIME type or file extension")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name_plural = 'Attachments'
    
    def __str__(self):
        return f"{self.file_name} - {self.user.username}"
    
    def get_file_size_display(self):
        """Return human-readable file size"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def is_image(self):
        """Check if file is an image"""
        image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/jpg']
        return self.file_type.lower() in image_types or any(self.file_name.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp'])
    
    def is_pdf(self):
        """Check if file is a PDF"""
        return self.file_type == 'application/pdf' or self.file_name.lower().endswith('.pdf')


class Notebook(models.Model):
    """Notebooks for organizing notes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notebooks')
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#3498db')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        unique_together = ['user', 'name']
    
    def __str__(self):
        return self.name


class Tag(models.Model):
    """Tags for categorizing notes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default='#95a5a6')
    
    class Meta:
        unique_together = ['user', 'name']
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Note(models.Model):
    """Standalone notes independent of tasks"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, help_text="Rich text content")
    notebook = models.ForeignKey(Notebook, on_delete=models.SET_NULL, null=True, blank=True, related_name='notes')
    tags = models.ManyToManyField(Tag, blank=True, related_name='notes')
    linked_task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='linked_notes')
    linked_project = models.ForeignKey('Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='linked_notes')
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_pinned', '-updated_at']
    
    def __str__(self):
        return self.title
    
    def get_tags_display(self):
        """Get comma-separated tag names"""
        return ', '.join([tag.name for tag in self.tags.all()])
    
    diagram_code = models.TextField(blank=True, help_text="Mermaid diagram code")
    diagram_type = models.CharField(max_length=50, blank=True, help_text="Type of diagram: flowchart, mindmap, etc.")


class Project(models.Model):
    """Projects for organizing tasks, notes, and files"""
    STATUS_CHOICES = [
        ('PLANNING', 'Planning'),
        ('ACTIVE', 'Active'),
        ('ON_HOLD', 'On Hold'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, help_text="Rich text project description")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNING')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    color = models.CharField(max_length=7, default='#3498db')
    is_template = models.BooleanField(default=False, help_text="Save as template for reuse")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return self.name
    
    def get_tasks(self):
        """Get all tasks in this project"""
        return self.tasks.all()
    
    def get_completed_tasks_count(self):
        """Get count of completed tasks"""
        return self.tasks.filter(status='COMPLETED').count()
    
    def get_total_tasks_count(self):
        """Get total count of tasks"""
        return self.tasks.count()
    
    def get_progress_percentage(self):
        """Calculate project progress percentage"""
        total = self.get_total_tasks_count()
        if total == 0:
            return 0
        completed = self.get_completed_tasks_count()
        return int((completed / total) * 100)
    
    def get_linked_notes(self):
        """Get notes linked to this project"""
        return Note.objects.filter(linked_project=self)


def drawing_upload_path(instance, filename):
    """Generate path for drawing images"""
    return f'drawings/{instance.user.id}/{instance.created_at.strftime("%Y/%m/%d")}/{filename}'


class Drawing(models.Model):
    """Drawings and sketches created by users"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='drawings')
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to=drawing_upload_path)
    task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='drawings')
    note = models.ForeignKey(Note, on_delete=models.SET_NULL, null=True, blank=True, related_name='drawings')
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='drawings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return self.name

