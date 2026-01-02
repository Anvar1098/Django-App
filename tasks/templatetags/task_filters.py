from django import template
from django.utils import timezone
from datetime import timedelta

register = template.Library()

@register.filter
def is_overdue(due_date):
    """Check if a task is overdue"""
    if not due_date:
        return False
    return due_date.date() < timezone.now().date()

@register.filter
def is_due_today(due_date):
    """Check if a task is due today"""
    if not due_date:
        return False
    return due_date.date() == timezone.now().date()

@register.filter
def is_due_soon(due_date, days=3):
    """Check if a task is due within the next N days"""
    if not due_date:
        return False
    today = timezone.now().date()
    due = due_date.date()
    return today < due <= (today + timedelta(days=days))


