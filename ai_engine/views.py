import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from accounts.decorators import student_required
from .models import AIRecommendation, ChatHistory
from .services.ai_service import AICareerService
from .services.chatbot_service import ChatbotService
from student.models import SkillProgress
from market_data.models import CareerMarketData


@student_required
def generate_recommendation_view(request):
    """Trigger AI recommendation generation."""
    if request.method == 'POST':
        service = AICareerService()
        recommendation, error = service.generate_recommendation(request.user)

        if error:
            messages.error(request, error)
            return redirect('student:dashboard')

        # Auto-create SkillProgress entries from recommended skills
        for skill_name in recommendation.get_recommended_skills():
            SkillProgress.objects.get_or_create(
                user=request.user,
                skill_name=skill_name,
                defaults={'recommendation': recommendation}
            )

        messages.success(request, 'AI recommendations generated successfully!')
        return redirect('ai_engine:recommendation_detail', pk=recommendation.pk)

    return render(request, 'student/generate_recommendation.html')


@student_required
def recommendation_detail_view(request, pk):
    """View a specific recommendation with market data enrichment."""
    recommendation = get_object_or_404(AIRecommendation, pk=pk, user=request.user)

    # Enrich career paths with market data
    career_paths = recommendation.get_career_paths()
    for career in career_paths:
        market = CareerMarketData.objects.filter(
            career_name__icontains=career.get('name', '')
        ).first()
        if market:
            career['demand_score'] = market.demand_score
            career['average_salary'] = str(market.average_salary)
            career['growth_rate'] = market.growth_rate
            career['trend'] = market.trend
        else:
            career['demand_score'] = None

    context = {
        'rec': recommendation,
        'career_paths': career_paths,
        'skill_gaps': recommendation.get_skill_gaps(),
        'roadmap': recommendation.get_roadmap(),
        'certifications': recommendation.get_certifications(),
        'entrance_exams': recommendation.get_entrance_exams(),
        'explainability': recommendation.get_explainability(),
        'confidence_reasoning': recommendation.get_confidence_reasoning(),
    }
    return render(request, 'student/recommendation_detail.html', context)


@student_required
def recommendation_history_view(request):
    """View all recommendation versions."""
    recommendations = request.user.recommendations.all()
    return render(request, 'student/recommendations.html', {
        'recommendations': recommendations,
    })


@student_required
def roadmap_view(request):
    """View the roadmap from the active recommendation."""
    active_rec = request.user.recommendations.filter(is_active=True).first()
    if not active_rec:
        messages.info(request, 'No active recommendation found. Generate one first.')
        return redirect('ai_engine:generate')

    return render(request, 'student/roadmap.html', {
        'rec': active_rec,
        'roadmap': active_rec.get_roadmap(),
    })


# ─── Chatbot Views ───────────────────────────────────────

@student_required
def chatbot_view(request):
    """Main chatbot page with session management."""
    service = ChatbotService()
    sessions = service.get_user_sessions(request.user)

    session_id = request.GET.get('session')
    chat_messages = []

    if session_id:
        try:
            session_uuid = uuid.UUID(session_id)
            chat_messages = service.get_session_messages(request.user, session_uuid)
        except (ValueError, TypeError):
            session_id = None

    context = {
        'sessions': sessions,
        'current_session': session_id,
        'chat_messages': chat_messages,
    }
    return render(request, 'student/chatbot.html', context)


@student_required
def chatbot_new_session_view(request):
    """Start a new chat session."""
    service = ChatbotService()
    session_id = service.start_new_session(request.user)
    return redirect(f"/ai/chatbot/?session={session_id}")


@student_required
@require_POST
def chatbot_send_view(request):
    """AJAX endpoint: send message and get AI response."""
    user_message = request.POST.get('message', '').strip()
    session_id = request.POST.get('session_id', '').strip()

    if not user_message or not session_id:
        return JsonResponse({'error': 'Message and session are required.'}, status=400)

    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        return JsonResponse({'error': 'Invalid session.'}, status=400)

    service = ChatbotService()
    response_text = service.get_response(request.user, user_message, session_uuid)

    return JsonResponse({
        'response': response_text,
        'session_id': session_id,
    })
