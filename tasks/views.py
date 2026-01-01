from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime, timedelta
from .models import Task, Category, Comment, ActivityLog, Notification, UserProfile
from .forms import TaskForm, CategoryForm, CommentForm, UserEditForm, UserProfileForm


def log_activity(task, user, action_type, description):
    """Helper function to log task activities"""
    ActivityLog.objects.create(
        task=task,
        user=user,
        action_type=action_type,
        description=description
    )


def create_notification(user, task, notification_type, message):
    """Helper function to create in-app notifications"""
    Notification.objects.create(
        user=user,
        task=task,
        notification_type=notification_type,
        message=message
    )


def send_task_reminder_email(task):
    """Send email reminder for a task"""
    if not task.email_reminder or not task.due_date:
        return
    
    subject = f"Reminder: {task.title} is due soon"
    description_text = f"\nDescription: {task.description}\n" if task.description else ""
    message = f"""Hello {task.user.username},

This is a reminder that your task "{task.title}" is due on {task.due_date.strftime('%B %d, %Y at %I:%M %p')}.{description_text}
Priority: {task.get_priority_display()}
Status: {task.get_status_display()}

View task: {settings.SITE_URL}/task/{task.id}/

Best regards,
ToDo App
"""
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@todoapp.com',
            [task.user.email],
            fail_silently=True,
        )
    except Exception:
        pass  # Fail silently for local development

def create_default_categories(user):
    """Create default categories for a user if they don't exist"""
    if not Category.objects.filter(user=user).exists():
        default_categories = [
            {'name': 'Work', 'color': '#3498db'},
            {'name': 'Personal', 'color': '#27ae60'},
            {'name': 'Shopping', 'color': '#f39c12'},
            {'name': 'Health', 'color': '#e74c3c'},
            {'name': 'Study', 'color': '#9b59b6'},
            {'name': 'Home', 'color': '#e67e22'},
            {'name': 'Travel', 'color': '#1abc9c'},
            {'name': 'Finance', 'color': '#2ecc71'},
        ]
        for cat_data in default_categories:
            Category.objects.create(user=user, name=cat_data['name'], color=cat_data['color'])

# User Registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create default categories for new user
            create_default_categories(user)
            login(request, user)
            return redirect('task_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

# Show all tasks
@login_required
def task_list(request):
    # Create default categories if user doesn't have any
    create_default_categories(request.user)
    # Check for due/overdue tasks and create notifications
    check_and_create_task_notifications(request.user)
    
    tasks = Task.objects.filter(user=request.user, parent_task__isnull=True)
    categories = Category.objects.filter(user=request.user)
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()
    
    # Get filter parameters from GET request
    search_query = request.GET.get('search', '').strip()
    category_id = request.GET.get('category', '')
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    due_date_filter = request.GET.get('due_date', '')
    completion_filter = request.GET.get('completion', '')
    sort_by = request.GET.get('sort', '')
    sort_order = request.GET.get('order', 'desc')
    
    # Search functionality
    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Filter by category
    if category_id:
        if category_id == 'none':
            tasks = tasks.filter(category__isnull=True)
        else:
            tasks = tasks.filter(category_id=category_id)
    
    # Filter by status
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    
    # Filter by priority
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    
    # Filter by due date
    if due_date_filter:
        today = timezone.now().date()
        if due_date_filter == 'today':
            tasks = tasks.filter(due_date__date=today)
        elif due_date_filter == 'overdue':
            tasks = tasks.filter(due_date__lt=timezone.now(), status__in=['TODO', 'IN_PROGRESS'])
        elif due_date_filter == 'upcoming':
            tasks = tasks.filter(due_date__gt=timezone.now())
        elif due_date_filter == 'no_date':
            tasks = tasks.filter(due_date__isnull=True)
    
    # Filter by completion
    if completion_filter:
        if completion_filter == 'completed':
            tasks = tasks.filter(is_completed=True)
        elif completion_filter == 'incomplete':
            tasks = tasks.filter(is_completed=False)
    
    # Sorting
    if sort_by:
        if sort_order == 'asc':
            sort_field = sort_by
        else:
            sort_field = f'-{sort_by}'
        
        # Handle special sorting cases
        if sort_by == 'due_date':
            # Sort nulls last
            tasks = tasks.order_by(sort_field, 'created_at')
        else:
            tasks = tasks.order_by(sort_field)
    else:
        # Default sorting
        tasks = tasks.order_by('is_completed', '-created_at')
    
    # Count active filters
    active_filters = []
    if search_query:
        active_filters.append(('search', search_query))
    if category_id:
        active_filters.append(('category', category_id))
    if status_filter:
        active_filters.append(('status', status_filter))
    if priority_filter:
        active_filters.append(('priority', priority_filter))
    if due_date_filter:
        active_filters.append(('due_date', due_date_filter))
    if completion_filter:
        active_filters.append(('completion', completion_filter))
    
    # Prefetch subtasks for each task
    from django.db.models import Prefetch
    tasks = tasks.prefetch_related(
        Prefetch('subtasks', queryset=Task.objects.filter(user=request.user).order_by('-created_at'))
    )
    
    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'selected_status': status_filter,
        'selected_priority': priority_filter,
        'selected_due_date': due_date_filter,
        'selected_completion': completion_filter,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'active_filters': active_filters,
        'unread_notifications': unread_notifications,
    })

# Add new task
@login_required
def task_create(request):
    parent_id = request.GET.get('parent')
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            # Update is_completed based on status
            task.is_completed = (task.status == 'COMPLETED')
            task.save()
            # Log activity
            if task.parent_task:
                log_activity(task, request.user, 'SUBTASK_ADDED', 
                           f'Created subtask "{task.title}" under "{task.parent_task.title}"')
            else:
                log_activity(task, request.user, 'CREATED', f'Created task "{task.title}"')
            # Check if parent should be auto-completed
            if task.parent_task and task.status == 'COMPLETED':
                task.check_and_complete_parent()
            return redirect('task_detail', pk=task.id)
    else:
        form = TaskForm(user=request.user)
        if parent_id:
            try:
                parent = Task.objects.get(id=parent_id, user=request.user)
                form.initial['parent_task'] = parent
            except Task.DoesNotExist:
                pass
    return render(request, 'tasks/task_form.html', {'form': form})

# Edit task
@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            # Store old values for comparison
            old_status = task.status
            old_priority = task.priority
            old_category = task.category
            old_due_date = task.due_date
            
            task = form.save(commit=False)
            # Update is_completed based on status
            task.is_completed = (task.status == 'COMPLETED')
            task.save()
            
            # Log status change
            if old_status != task.status:
                log_activity(task, request.user, 'STATUS_CHANGED', 
                           f'Status changed from {task.get_status_display()} to {task.get_status_display()}')
            
            # Log priority change
            if old_priority != task.priority:
                log_activity(task, request.user, 'PRIORITY_CHANGED', 
                           f'Priority changed from {task.get_priority_display()} to {task.get_priority_display()}')
            
            # Log category change
            if old_category != task.category:
                old_cat_name = old_category.name if old_category else "No Category"
                new_cat_name = task.category.name if task.category else "No Category"
                log_activity(task, request.user, 'CATEGORY_CHANGED', 
                           f'Category changed from "{old_cat_name}" to "{new_cat_name}"')
            
            # Log due date change
            if old_due_date != task.due_date:
                old_date_str = old_due_date.strftime('%Y-%m-%d %H:%M') if old_due_date else "No due date"
                new_date_str = task.due_date.strftime('%Y-%m-%d %H:%M') if task.due_date else "No due date"
                log_activity(task, request.user, 'DUE_DATE_CHANGED', 
                           f'Due date changed from "{old_date_str}" to "{new_date_str}"')
            
            # Log general update if no specific changes
            if (old_status == task.status and old_priority == task.priority and 
                old_category == task.category and old_due_date == task.due_date):
                log_activity(task, request.user, 'UPDATED', f'Updated task "{task.title}"')
            
            # Create notification if task is completed
            if task.status == 'COMPLETED' and old_status != 'COMPLETED':
                create_notification(
                    request.user, task, 'TASK_COMPLETED',
                    f'Task "{task.title}" has been completed'
                )
            
            # Check if parent should be auto-completed when subtask is completed
            if task.parent_task and task.status == 'COMPLETED' and old_status != 'COMPLETED':
                task.check_and_complete_parent()
            return redirect('task_detail', pk=task.id)
    else:
        form = TaskForm(instance=task, user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'task': task})

# Task detail view
@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    subtasks = task.get_subtasks()
    total_subtasks = subtasks.count()
    completed_subtasks = subtasks.filter(status='COMPLETED').count()
    progress_percentage = int((completed_subtasks / total_subtasks * 100)) if total_subtasks > 0 else 0
    comments = task.comments.all()
    activities = task.activities.all()[:20]  # Show last 20 activities
    
    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'subtasks': subtasks,
        'total_subtasks': total_subtasks,
        'completed_subtasks': completed_subtasks,
        'progress_percentage': progress_percentage,
        'comments': comments,
        'activities': activities,
        'comment_form': CommentForm(),
    })

# Delete task
@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task_title = task.title
        task.delete()
        # Note: Activity log won't be created after deletion, but we can log before
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})

# Comment Views
@login_required
def comment_add(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()
            # Log activity
            log_activity(task, request.user, 'COMMENT_ADDED', 
                        f'Added comment: "{comment.content[:50]}..."')
            return redirect('task_detail', pk=task.id)
    return redirect('task_detail', pk=task.id)

@login_required
def comment_edit(request, pk):
    comment = get_object_or_404(Comment, pk=pk, user=request.user)
    task = comment.task
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('task_detail', pk=task.id)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'tasks/comment_form.html', {'form': form, 'comment': comment, 'task': task})

@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk, user=request.user)
    task = comment.task
    if request.method == 'POST':
        comment.delete()
        return redirect('task_detail', pk=task.id)
    return render(request, 'tasks/comment_confirm_delete.html', {'comment': comment, 'task': task})

# Bulk Actions
@login_required
def task_bulk_action(request):
    if request.method == 'POST':
        task_ids = request.POST.getlist('task_ids')
        action = request.POST.get('action')
        
        if not task_ids:
            return redirect('task_list')
        
        # Get tasks that belong to the user
        tasks = Task.objects.filter(id__in=task_ids, user=request.user)
        
        if action == 'complete':
            for task in tasks:
                old_status = task.status
                task.status = 'COMPLETED'
                task.is_completed = True
                task.save()
                # Create notification if task was not already completed
                if old_status != 'COMPLETED':
                    create_notification(
                        request.user, task, 'TASK_COMPLETED',
                        f'Task "{task.title}" has been completed'
                    )
                # Check if parent should be auto-completed
                if task.parent_task:
                    task.check_and_complete_parent()
        elif action == 'incomplete':
            tasks.update(status='TODO', is_completed=False)
        elif action == 'delete':
            tasks.delete()
        elif action == 'change_priority':
            priority = request.POST.get('priority')
            if priority:
                tasks.update(priority=priority)
        elif action == 'change_category':
            category_id = request.POST.get('category_id')
            if category_id == 'none':
                tasks.update(category=None)
            elif category_id:
                try:
                    category = Category.objects.get(id=category_id, user=request.user)
                    tasks.update(category=category)
                except Category.DoesNotExist:
                    pass
        elif action == 'change_status':
            status = request.POST.get('status')
            if status:
                for task in tasks:
                    old_status = task.status
                    task.status = status
                    if status == 'COMPLETED':
                        task.is_completed = True
                    else:
                        task.is_completed = False
                    task.save()
                    # Check if parent should be auto-completed when status changes to completed
                    if status == 'COMPLETED' and task.parent_task and old_status != 'COMPLETED':
                        task.check_and_complete_parent()
        
        return redirect('task_list')
    
    return redirect('task_list')

# Category Views
@login_required
def category_list(request):
    # Create default categories if user doesn't have any
    create_default_categories(request.user)
    categories = Category.objects.filter(user=request.user)
    return render(request, 'tasks/category_list.html', {'categories': categories})

@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'tasks/category_form.html', {'form': form})

@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'tasks/category_form.html', {'form': form, 'category': category})

@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        category.delete()
        return redirect('category_list')
    return render(request, 'tasks/category_confirm_delete.html', {'category': category})

# Notification Views
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user)
    unread_count = notifications.filter(is_read=False).count()
    
    return render(request, 'tasks/notification_list.html', {
        'notifications': notifications,
        'unread_count': unread_count,
    })

@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.mark_as_read()
    return redirect('notification_list')

@login_required
def notification_mark_all_read(request):
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('notification_list')

@login_required
def notification_delete(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    if request.method == 'POST':
        notification.delete()
    return redirect('notification_list')

@login_required
def user_profile(request):
    """User profile page with statistics and account info"""
    user = request.user
    # Get or create user profile
    profile, created = UserProfile.objects.get_or_create(user=user)
    now = timezone.now()
    today = now.date()
    
    # Get all user's tasks (including subtasks)
    all_tasks = Task.objects.filter(user=user)
    top_level_tasks = Task.objects.filter(user=user, parent_task__isnull=True)
    
    # Statistics
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(status='COMPLETED').count()
    in_progress_tasks = all_tasks.filter(status='IN_PROGRESS').count()
    todo_tasks = all_tasks.filter(status='TODO').count()
    cancelled_tasks = all_tasks.filter(status='CANCELLED').count()
    
    # Overdue tasks
    overdue_tasks = all_tasks.filter(
        due_date__lt=now,
        status__in=['TODO', 'IN_PROGRESS']
    ).count()
    
    # Due today
    due_today = all_tasks.filter(
        due_date__date=today,
        status__in=['TODO', 'IN_PROGRESS']
    ).count()
    
    # Due this week
    week_from_now = today + timedelta(days=7)
    due_this_week = all_tasks.filter(
        due_date__date__range=[today, week_from_now],
        status__in=['TODO', 'IN_PROGRESS']
    ).count()
    
    # Categories
    total_categories = Category.objects.filter(user=user).count()
    
    # Comments
    total_comments = Comment.objects.filter(user=user).count()
    
    # Notifications
    unread_notifications = Notification.objects.filter(user=user, is_read=False).count()
    total_notifications = Notification.objects.filter(user=user).count()
    
    # Activity logs (filter by task's user)
    total_activities = ActivityLog.objects.filter(task__user=user).count()
    
    # Completion rate
    completion_rate = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0
    
    # Recent tasks (last 5)
    recent_tasks = all_tasks.order_by('-created_at')[:5]
    
    # Recent activity (last 10) - filter by task's user
    recent_activities = ActivityLog.objects.filter(task__user=user).order_by('-created_at')[:10]
    
    # Tasks by priority
    urgent_tasks = all_tasks.filter(priority='URGENT', status__in=['TODO', 'IN_PROGRESS']).count()
    high_tasks = all_tasks.filter(priority='HIGH', status__in=['TODO', 'IN_PROGRESS']).count()
    medium_tasks = all_tasks.filter(priority='MEDIUM', status__in=['TODO', 'IN_PROGRESS']).count()
    low_tasks = all_tasks.filter(priority='LOW', status__in=['TODO', 'IN_PROGRESS']).count()
    
    # Tasks by category
    tasks_by_category = []
    for category in Category.objects.filter(user=user):
        cat_tasks = all_tasks.filter(category=category).count()
        cat_completed = all_tasks.filter(category=category, status='COMPLETED').count()
        tasks_by_category.append({
            'category': category,
            'total': cat_tasks,
            'completed': cat_completed,
            'completion_rate': int((cat_completed / cat_tasks * 100)) if cat_tasks > 0 else 0
        })
    
    return render(request, 'tasks/user_profile.html', {
        'user': user,
        'profile': profile,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'todo_tasks': todo_tasks,
        'cancelled_tasks': cancelled_tasks,
        'overdue_tasks': overdue_tasks,
        'due_today': due_today,
        'due_this_week': due_this_week,
        'total_categories': total_categories,
        'total_comments': total_comments,
        'unread_notifications': unread_notifications,
        'total_notifications': total_notifications,
        'total_activities': total_activities,
        'completion_rate': completion_rate,
        'recent_tasks': recent_tasks,
        'recent_activities': recent_activities,
        'urgent_tasks': urgent_tasks,
        'high_tasks': high_tasks,
        'medium_tasks': medium_tasks,
        'low_tasks': low_tasks,
        'tasks_by_category': tasks_by_category,
    })

@login_required
def user_profile_edit(request):
    """Edit user profile and personal information"""
    user = request.user
    # Get or create user profile
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    # Process form submission
    if request.method == 'POST':
        # Initialize forms with POST data and current instances
        user_form = UserEditForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            from django.contrib import messages
            messages.success(request, 'Profile updated successfully.')
            return redirect('user_profile')
        # If invalid, forms will be re-rendered with errors
    else:
        # GET request - always initialize forms fresh with current data
        # This ensures fields are populated and no stale errors
        user_form = UserEditForm(instance=user)
        profile_form = UserProfileForm(instance=profile)
    
    return render(request, 'tasks/user_profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    })

@login_required
def user_profile_delete_image(request):
    """Delete user profile image"""
    if request.method != 'POST':
        return redirect('user_profile_edit')
    
    profile = get_object_or_404(UserProfile, user=request.user)
    
    if profile.profile_image:
        # Delete the file from storage
        profile.profile_image.delete(save=False)
        # Clear the field
        profile.profile_image = None
        profile.save()
        from django.contrib import messages
        messages.success(request, 'Profile image deleted successfully.')
    else:
        from django.contrib import messages
        messages.info(request, 'No profile image to delete.')
    
    # Redirect back to edit page (GET request, forms will be fresh)
    return redirect('user_profile_edit')

def check_and_create_task_notifications(user):
    """Check for due/overdue tasks and create notifications"""
    now = timezone.now()
    today = now.date()
    
    # Get user's tasks with due dates
    tasks = Task.objects.filter(
        user=user,
        due_date__isnull=False,
        status__in=['TODO', 'IN_PROGRESS']
    )
    
    for task in tasks:
        if not task.due_date:
            continue
            
        due_date = task.due_date.date() if hasattr(task.due_date, 'date') else task.due_date
        reminder_date = due_date - timedelta(days=task.reminder_days_before)
        
        # Check if task is overdue
        if due_date < today:
            # Check if notification already exists
            if not Notification.objects.filter(
                user=user,
                task=task,
                notification_type='TASK_OVERDUE',
                is_read=False
            ).exists():
                create_notification(
                    user, task, 'TASK_OVERDUE',
                    f'Task "{task.title}" is overdue (due {due_date.strftime("%B %d, %Y")})'
                )
                if task.email_reminder:
                    send_task_reminder_email(task)
        
        # Check if task is due today
        elif due_date == today:
            if not Notification.objects.filter(
                user=user,
                task=task,
                notification_type='TASK_DUE',
                created_at__date=today
            ).exists():
                create_notification(
                    user, task, 'TASK_DUE',
                    f'Task "{task.title}" is due today'
                )
                if task.email_reminder:
                    send_task_reminder_email(task)
        
        # Check if reminder date is today
        elif reminder_date == today and task.reminder_days_before > 0:
            if not Notification.objects.filter(
                user=user,
                task=task,
                notification_type='TASK_DUE_SOON',
                created_at__date=today
            ).exists():
                create_notification(
                    user, task, 'TASK_DUE_SOON',
                    f'Task "{task.title}" is due in {task.reminder_days_before} day(s)'
                )
                if task.email_reminder:
                    send_task_reminder_email(task)
