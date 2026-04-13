from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from accounts.decorators import student_required
from .models import UserProfile, SkillProgress
from .forms import UserProfileForm


@student_required
def dashboard_view(request):
    """Student main dashboard."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    latest_result = request.user.aptitude_results.first()
    active_recommendation = request.user.recommendations.filter(is_active=True).first()
    skill_progress = request.user.skill_progress.all()

    total_skills = skill_progress.count()
    completed_skills = skill_progress.filter(is_completed=True).count()
    progress_pct = int((completed_skills / total_skills) * 100) if total_skills > 0 else 0

    context = {
        'profile': profile,
        'latest_result': latest_result,
        'active_recommendation': active_recommendation,
        'total_skills': total_skills,
        'completed_skills': completed_skills,
        'progress_pct': progress_pct,
    }
    return render(request, 'student/dashboard.html', context)


@student_required
def profile_edit_view(request):
    """Edit student profile."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('student:dashboard')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'student/profile_edit.html', {'form': form, 'profile': profile})


@student_required
def skill_progress_view(request):
    """View and manage skill progress."""
    skills = request.user.skill_progress.all()
    return render(request, 'student/skill_progress.html', {'skills': skills})


@student_required
def toggle_skill_view(request, pk):
    """Toggle a skill's completion status."""
    skill = get_object_or_404(SkillProgress, pk=pk, user=request.user)
    skill.is_completed = not skill.is_completed
    skill.completed_at = timezone.now() if skill.is_completed else None
    skill.save()
    return redirect('student:skill_progress')
