from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    """Decorator that restricts access to ADMIN users only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_admin_user():
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper


def student_required(view_func):
    """Decorator that restricts access to STUDENT users only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_student():
            messages.error(request, 'Access denied. Student account required.')
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper
