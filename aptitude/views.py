from django.shortcuts import render, redirect
from django.contrib import messages
from accounts.decorators import student_required
from .models import Question, AptitudeResult, UserAnswer
from .scoring import calculate_scores
import time
import random


@student_required
def start_test_view(request):
    """Start or resume an aptitude test. Shows info page before test."""
    questions = Question.objects.filter(is_active=True).select_related('category')
    total = questions.count()
    test_total = min(total, 30)
    if total == 0:
        messages.warning(request, 'No questions available. Please contact admin.')
        return redirect('student:dashboard')

    categories = list(set(questions.values_list('category__name', flat=True)))
    previous_attempts = request.user.aptitude_results.count()

    context = {
        'total_questions': test_total,
        'categories': categories,
        'previous_attempts': previous_attempts,
    }
    return render(request, 'student/aptitude_start.html', context)


@student_required
def take_test_view(request, page=1):
    """Paginated aptitude test — 5 questions per page, shuffled per session."""
    PER_PAGE = 5

    # Initialize session on first visit — shuffle question order once per attempt
    if 'aptitude_answers' not in request.session:
        request.session['aptitude_answers'] = {}
        request.session['aptitude_start_time'] = int(time.time())
        # Shuffle all active question IDs and store the order for this session
        all_ids = list(
            Question.objects.filter(is_active=True).values_list('id', flat=True)
        )
        random.shuffle(all_ids)
        # Select maximum of 30 questions
        request.session['aptitude_question_order'] = all_ids[:30]

    # Use the stored shuffled order (consistent across page navigation)
    question_order = request.session.get('aptitude_question_order', [])
    total = len(question_order)

    if total == 0:
        return redirect('aptitude:start')

    total_pages = (total + PER_PAGE - 1) // PER_PAGE
    page = max(1, min(page, total_pages))

    start_idx = (page - 1) * PER_PAGE
    end_idx = start_idx + PER_PAGE
    page_question_ids = question_order[start_idx:end_idx]

    # Fetch questions and preserve the shuffled order
    q_map = {
        q.id: q for q in Question.objects.filter(
            id__in=page_question_ids
        ).select_related('category')
    }
    page_questions = [q_map[qid] for qid in page_question_ids if qid in q_map]

    # Save answers from current page on POST
    if request.method == 'POST':
        answers = request.session.get('aptitude_answers', {})
        for q in page_questions:
            answer = request.POST.get(f'question_{q.id}')
            if answer:
                answers[str(q.id)] = answer
        request.session['aptitude_answers'] = answers
        request.session.modified = True

        action = request.POST.get('action', 'next')
        if action == 'previous' and page > 1:
            return redirect('aptitude:take_test_page', page=page - 1)
        elif action == 'submit':
            return redirect('aptitude:submit_test')
        elif page < total_pages:
            return redirect('aptitude:take_test_page', page=page + 1)
        else:
            return redirect('aptitude:submit_test')

    saved_answers = request.session.get('aptitude_answers', {})

    context = {
        'questions': page_questions,
        'current_page': page,
        'total_pages': total_pages,
        'total_questions': total,
        'answered_count': len(saved_answers),
        'saved_answers': saved_answers,
        'page_range': range(1, total_pages + 1),
        'start_idx': start_idx,
    }
    return render(request, 'student/aptitude_test.html', context)


@student_required
def submit_test_view(request):
    """Process submitted test and calculate scores."""
    answers_data = request.session.get('aptitude_answers', {})
    start_time = request.session.get('aptitude_start_time')

    if not answers_data:
        messages.error(request, 'No answers found. Please take the test again.')
        return redirect('aptitude:start')

    # Calculate time taken
    time_taken = int(time.time()) - start_time if start_time else None

    # Determine attempt number
    attempt_number = request.user.aptitude_results.count() + 1

    # Build answer list and calculate scores
    user_answers = []
    questions = Question.objects.filter(
        id__in=[int(qid) for qid in answers_data.keys()]
    ).select_related('category')

    question_map = {q.id: q for q in questions}

    for qid_str, selected in answers_data.items():
        q = question_map.get(int(qid_str))
        if q:
            is_correct = selected == q.correct_option
            user_answers.append({
                'question': q,
                'selected': selected,
                'is_correct': is_correct,
            })

    scores = calculate_scores(user_answers)

    # Create result
    result = AptitudeResult.objects.create(
        user=request.user,
        attempt_number=attempt_number,
        total_score=scores['total_score'],
        category_scores=scores['category_scores'],
        total_questions=scores['total_questions'],
        correct_answers=scores['correct_answers'],
        time_taken_seconds=time_taken,
    )

    # Save individual answers
    answer_objects = []
    for ans in user_answers:
        answer_objects.append(UserAnswer(
            result=result,
            question=ans['question'],
            selected_option=ans['selected'],
            is_correct=ans['is_correct'],
        ))
    UserAnswer.objects.bulk_create(answer_objects)

    # Clear session (including shuffled order so next attempt re-shuffles)
    request.session.pop('aptitude_answers', None)
    request.session.pop('aptitude_start_time', None)
    request.session.pop('aptitude_question_order', None)

    messages.success(request, f'Test completed! Your score: {scores["total_score"]}%')
    return redirect('aptitude:result', pk=result.pk)


@student_required
def result_view(request, pk):
    """View a specific aptitude result."""
    result = AptitudeResult.objects.get(pk=pk, user=request.user)
    answers = result.answers.select_related('question', 'question__category').all()
    return render(request, 'student/aptitude_result.html', {
        'result': result,
        'answers': answers,
    })


@student_required
def history_view(request):
    """View all past aptitude results with comparison."""
    results = request.user.aptitude_results.all()
    comparison = None

    if results.count() >= 2:
        latest = results[0]
        previous = results[1]
        comparison = {
            'latest': latest,
            'previous': previous,
            'score_diff': round(latest.total_score - previous.total_score, 1),
            'category_diff': {},
        }
        for cat, score in latest.category_scores.items():
            prev_score = previous.category_scores.get(cat, 0)
            comparison['category_diff'][cat] = {
                'latest': score,
                'previous': prev_score,
                'diff': round(score - prev_score, 1),
            }

    return render(request, 'student/score_comparison.html', {
        'results': results,
        'comparison': comparison,
    })
