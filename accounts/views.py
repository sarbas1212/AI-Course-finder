from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomRegistrationForm, CustomLoginForm


def register_view(request):
    """Student registration."""
    if request.user.is_authenticated:
        return redirect('accounts:redirect')
    if request.method == 'POST':
        form = CustomRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Please complete your profile.')
            return redirect('student:profile_edit')
    else:
        form = CustomRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Email-based login."""
    if request.user.is_authenticated:
        return redirect('accounts:redirect')
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('accounts:redirect')
    else:
        form = CustomLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Logout user."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def role_redirect_view(request):
    """Redirect users to their role-specific dashboard."""
    if request.user.is_admin_user():
        return redirect('admin_panel:dashboard')
    return redirect('student:dashboard')
