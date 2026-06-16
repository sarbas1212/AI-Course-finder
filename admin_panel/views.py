"""
Admin Panel views — custom dashboard (not Django admin).
Analytics, user management, AI monitoring, CSV/PDF export.
"""
import csv
import io
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Avg, Count
from django.contrib import messages
from accounts.decorators import admin_required
from accounts.models import CustomUser
from aptitude.models import AptitudeCategory, Question, AptitudeResult
from ai_engine.models import AIRecommendation, AIRequestLog
from market_data.models import CareerMarketData


@admin_required
def dashboard_view(request):
    """Admin analytics dashboard."""
    total_users = CustomUser.objects.filter(role='STUDENT').count()
    total_tests = AptitudeResult.objects.count()
    avg_score = AptitudeResult.objects.aggregate(avg=Avg('total_score'))['avg']
    total_recommendations = AIRecommendation.objects.count()
    total_ai_requests = AIRequestLog.objects.count()
    failed_requests = AIRequestLog.objects.filter(
        status__in=['FAILED', 'TIMEOUT', 'INVALID_JSON']
    ).count()

    # Most recommended careers
    top_careers = _get_top_careers()

    # Recent AI logs
    recent_logs = AIRequestLog.objects.select_related('user')[:10]

    context = {
        'total_users': total_users,
        'total_tests': total_tests,
        'avg_score': round(avg_score, 1) if avg_score else 0,
        'total_recommendations': total_recommendations,
        'total_ai_requests': total_ai_requests,
        'failed_requests': failed_requests,
        'success_rate': round(
            ((total_ai_requests - failed_requests) / total_ai_requests) * 100, 1
        ) if total_ai_requests > 0 else 100,
        'top_careers': top_careers,
        'recent_logs': recent_logs,
    }
    return render(request, 'admin_panel/dashboard.html', context)


def _get_top_careers():
    """Extract most recommended careers from AI recommendations."""
    career_counts = {}
    for rec in AIRecommendation.objects.all():
        for career in rec.get_career_paths():
            name = career.get('name', 'Unknown')
            career_counts[name] = career_counts.get(name, 0) + 1

    sorted_careers = sorted(career_counts.items(), key=lambda x: x[1], reverse=True)
    return sorted_careers[:10]


# ─── Category Management ────────────────────────────────

@admin_required
def manage_categories_view(request):
    """CRUD for aptitude categories."""
    categories = AptitudeCategory.objects.annotate(question_count=Count('questions'))

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            name = request.POST.get('name', '').strip()
            description = request.POST.get('description', '').strip()
            weight = float(request.POST.get('weight', 1.0))
            if name:
                AptitudeCategory.objects.create(
                    name=name, description=description, weight=weight
                )
                messages.success(request, f'Category "{name}" created.')
        elif action == 'delete':
            cat_id = request.POST.get('category_id')
            AptitudeCategory.objects.filter(id=cat_id).delete()
            messages.success(request, 'Category deleted.')
        elif action == 'toggle':
            cat_id = request.POST.get('category_id')
            cat = AptitudeCategory.objects.get(id=cat_id)
            cat.is_active = not cat.is_active
            cat.save()
            messages.success(request, f'Category {"activated" if cat.is_active else "deactivated"}.')
        return redirect('admin_panel:manage_categories')

    return render(request, 'admin_panel/manage_categories.html', {'categories': categories})


# ─── Question Management ────────────────────────────────

@admin_required
def manage_questions_view(request):
    """CRUD for aptitude questions."""
    questions = Question.objects.select_related('category').all()
    categories = AptitudeCategory.objects.filter(is_active=True)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            if Question.objects.count() >= 50:
                messages.error(request, 'Question limit reached. You can only have up to 50 questions.')
            else:
                Question.objects.create(
                    category_id=request.POST.get('category'),
                    text=request.POST.get('text', '').strip(),
                    option_a=request.POST.get('option_a', '').strip(),
                    option_b=request.POST.get('option_b', '').strip(),
                    option_c=request.POST.get('option_c', '').strip(),
                    option_d=request.POST.get('option_d', '').strip(),
                    correct_option=request.POST.get('correct_option', 'A'),
                    difficulty=request.POST.get('difficulty', 'MEDIUM'),
                )
                messages.success(request, 'Question created.')
        elif action == 'delete':
            Question.objects.filter(id=request.POST.get('question_id')).delete()
            messages.success(request, 'Question deleted.')
        elif action == 'toggle':
            q = Question.objects.get(id=request.POST.get('question_id'))
            q.is_active = not q.is_active
            q.save()
        return redirect('admin_panel:manage_questions')

    return render(request, 'admin_panel/manage_questions.html', {
        'questions': questions, 'categories': categories,
    })


# ─── User & Score Views ─────────────────────────────────

@admin_required
def users_list_view(request):
    """List all student users."""
    users = CustomUser.objects.filter(role='STUDENT').select_related('profile')
    return render(request, 'admin_panel/users_list.html', {'users': users})


@admin_required
def scores_list_view(request):
    """View all aptitude scores."""
    results = AptitudeResult.objects.select_related('user').all()
    return render(request, 'admin_panel/scores_list.html', {'results': results})


@admin_required
def recommendations_list_view(request):
    """View all AI recommendations (all versions)."""
    recs = AIRecommendation.objects.select_related('user').all()
    return render(request, 'admin_panel/recommendations_list.html', {'recommendations': recs})


# ─── AI Monitoring ───────────────────────────────────────

@admin_required
def ai_monitoring_view(request):
    """AI monitoring panel with request logs and stats."""
    logs = AIRequestLog.objects.select_related('user').all()[:50]
    total = AIRequestLog.objects.count()
    success = AIRequestLog.objects.filter(status='SUCCESS').count()
    failed = AIRequestLog.objects.exclude(status='SUCCESS').count()
    avg_latency = AIRequestLog.objects.filter(
        latency_ms__isnull=False
    ).aggregate(avg=Avg('latency_ms'))['avg']

    context = {
        'logs': logs,
        'total': total,
        'success': success,
        'failed': failed,
        'avg_latency': round(avg_latency, 0) if avg_latency else 0,
    }
    return render(request, 'admin_panel/ai_monitoring.html', context)


# ─── Export ──────────────────────────────────────────────

@admin_required
def export_users_csv(request):
    """Export student users as CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'

    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'First Name', 'Last Name', 'Joined'])
    for user in CustomUser.objects.filter(role='STUDENT'):
        writer.writerow([
            user.username, user.email, user.first_name,
            user.last_name, user.date_joined.strftime('%Y-%m-%d')
        ])
    return response


@admin_required
def export_scores_csv(request):
    """Export aptitude scores as CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="aptitude_scores.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student', 'Attempt', 'Score', 'Correct', 'Total', 'Date'])
    for r in AptitudeResult.objects.select_related('user').all():
        writer.writerow([
            r.user.username, r.attempt_number, r.total_score,
            r.correct_answers, r.total_questions,
            r.completed_at.strftime('%Y-%m-%d %H:%M')
        ])
    return response


@admin_required
def export_report_pdf(request):
    """Export basic analytics report as PDF."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("AI Career Guidance System — Analytics Report", styles['Title']))
    elements.append(Spacer(1, 20))

    # Stats table
    total_users = CustomUser.objects.filter(role='STUDENT').count()
    total_tests = AptitudeResult.objects.count()
    avg_score = AptitudeResult.objects.aggregate(avg=Avg('total_score'))['avg']
    total_recs = AIRecommendation.objects.count()

    stats_data = [
        ['Metric', 'Value'],
        ['Total Students', str(total_users)],
        ['Total Tests Taken', str(total_tests)],
        ['Average Score', f"{avg_score:.1f}%" if avg_score else 'N/A'],
        ['Total AI Recommendations', str(total_recs)],
        ['Total AI API Calls', str(AIRequestLog.objects.count())],
    ]

    table = Table(stats_data, colWidths=[250, 200])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    # Top careers
    elements.append(Paragraph("Top Recommended Careers", styles['Heading2']))
    top_careers = _get_top_careers()
    if top_careers:
        career_data = [['Career', 'Times Recommended']]
        for name, count in top_careers[:10]:
            career_data.append([name, str(count)])
        career_table = Table(career_data, colWidths=[300, 150])
        career_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#16213e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ]))
        elements.append(career_table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="analytics_report.pdf"'
    return response
