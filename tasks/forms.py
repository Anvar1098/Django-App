from django import forms
from django.contrib.auth.models import User
from .models import Task, Category, Comment, UserProfile

class TaskForm(forms.ModelForm):
    due_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'class': 'form-control',
            'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
        }),
        input_formats=['%Y-%m-%dT%H:%M']
    )
    
    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date', 'priority', 'status', 'category', 'parent_task', 'reminder_days_before', 'email_reminder']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title...',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task description (optional)...',
                'rows': 4,
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box; resize: vertical;'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'parent_task': forms.Select(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'reminder_days_before': forms.NumberInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;',
                'min': '0',
                'max': '30'
            }),
            'email_reminder': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px; cursor: pointer;'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.due_date:
            # Format datetime for datetime-local input
            self.initial['due_date'] = self.instance.due_date.strftime('%Y-%m-%dT%H:%M')
        # Filter categories by user
        if user:
            self.fields['category'].queryset = Category.objects.filter(user=user)
            self.fields['category'].empty_label = "No Category"
            # Filter parent tasks by user and exclude current task and its descendants
            parent_queryset = Task.objects.filter(user=user, parent_task__isnull=True)
            if self.instance and self.instance.pk:
                # Exclude current task and all its descendants
                descendants = self.instance.get_all_descendants()
                descendant_ids = [desc.id for desc in descendants]
                descendant_ids.append(self.instance.id)
                parent_queryset = parent_queryset.exclude(id__in=descendant_ids)
            self.fields['parent_task'].queryset = parent_queryset
            self.fields['parent_task'].empty_label = "No Parent (Top-level Task)"
            self.fields['parent_task'].required = False


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category name...',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'color': forms.TextInput(attrs={
                'type': 'color',
                'class': 'form-control',
                'style': 'padding: 5px; border: 1px solid #ccc; border-radius: 8px; width: 100%; box-sizing: border-box; height: 50px; cursor: pointer;'
            }),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write a comment...',
                'rows': 3,
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 14px; width: 100%; box-sizing: border-box; resize: vertical;'
            }),
        }

class UserEditForm(forms.ModelForm):
    """Form for editing User model fields"""
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
        }

class UserProfileForm(forms.ModelForm):
    """Form for editing UserProfile model fields"""
    class Meta:
        model = UserProfile
        fields = ['profile_image', 'bio', 'phone', 'location', 'website']
        widgets = {
            'profile_image': forms.FileInput(attrs={
                'class': 'form-control',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;',
                'accept': 'image/*'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Tell us about yourself...',
                'rows': 4,
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box; resize: vertical;'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 234 567 8900',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City, Country',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com',
                'style': 'padding: 12px; border: 1px solid #ccc; border-radius: 8px; font-size: 16px; width: 100%; box-sizing: border-box;'
            }),
        }

