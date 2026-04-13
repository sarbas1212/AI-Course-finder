"""
Score calculation engine for aptitude tests.
Computes per-category weighted scores.
"""
from collections import defaultdict
from .models import AptitudeCategory


def calculate_scores(user_answers):
    """
    Calculate category-wise and total weighted scores.

    Args:
        user_answers: list of dicts [{'question': Question, 'selected': str, 'is_correct': bool}]

    Returns:
        dict with 'total_score', 'category_scores', 'total_questions', 'correct_answers'
    """
    category_stats = defaultdict(lambda: {'correct': 0, 'total': 0, 'weight': 1.0})

    for ans in user_answers:
        cat_name = ans['question'].category.name
        cat_weight = ans['question'].category.weight
        category_stats[cat_name]['total'] += 1
        category_stats[cat_name]['weight'] = cat_weight
        if ans['is_correct']:
            category_stats[cat_name]['correct'] += 1

    # Per-category percentage
    category_scores = {}
    weighted_sum = 0
    total_weight = 0

    for cat_name, stats in category_stats.items():
        pct = (stats['correct'] / stats['total']) * 100 if stats['total'] > 0 else 0
        category_scores[cat_name] = round(pct, 1)
        weighted_sum += pct * stats['weight']
        total_weight += stats['weight']

    total_score = round(weighted_sum / total_weight, 1) if total_weight > 0 else 0
    total_questions = sum(s['total'] for s in category_stats.values())
    correct_answers = sum(s['correct'] for s in category_stats.values())

    return {
        'total_score': total_score,
        'category_scores': category_scores,
        'total_questions': total_questions,
        'correct_answers': correct_answers,
    }
