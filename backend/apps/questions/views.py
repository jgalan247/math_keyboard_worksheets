"""
Questions API views
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import StudentAttempt
from apps.accounts.models import UserAchievement, Achievement
import logging

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_answer(request):
    """
    Submit an answer and track progress
    POST /api/questions/submit-answer/

    Body:
    {
        "worksheet_id": "quadratic-equations-demo",
        "question_index": 0,
        "student_answer": "2, 3",
        "student_answer_latex": "x=2, x=3",
        "is_correct": true,
        "time_spent": 45
    }
    """
    user = request.user

    # Check if user can use questions
    if not user.can_use_questions():
        return Response(
            {'error': 'Monthly question limit reached. Upgrade to Learning or Premium for unlimited access.'},
            status=status.HTTP_403_FORBIDDEN
        )

    worksheet_id = request.data.get('worksheet_id')
    question_index = request.data.get('question_index')
    student_answer = request.data.get('student_answer')
    student_answer_latex = request.data.get('student_answer_latex', student_answer)
    is_correct = request.data.get('is_correct', False)
    time_spent = request.data.get('time_spent', 0)

    # Calculate points
    points = 10 if is_correct else 2  # Award points for effort even if wrong

    # Create attempt record
    attempt = StudentAttempt.objects.create(
        user=user,
        worksheet_id=worksheet_id,
        question_index=question_index,
        student_answer=student_answer,
        student_answer_latex=student_answer_latex,
        is_correct=is_correct,
        time_spent_seconds=time_spent,
        points_earned=points
    )

    # Update user progress
    leveled_up = user.add_points(points)
    user.increment_question_usage()

    # Check for achievements
    check_and_unlock_achievements(user)

    return Response({
        'attempt_id': attempt.id,
        'points_earned': points,
        'total_points': user.total_points,
        'level': user.level,
        'leveled_up': leveled_up,
        'questions_remaining': None if user.subscription_tier != 'free' else (50 - user.monthly_questions_used)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_stats(request):
    """
    Get user's question statistics
    GET /api/questions/stats/
    """
    user = request.user
    attempts = StudentAttempt.objects.filter(user=user)

    total_attempts = attempts.count()
    correct_attempts = attempts.filter(is_correct=True).count()
    accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

    return Response({
        'total_attempts': total_attempts,
        'correct_attempts': correct_attempts,
        'accuracy': round(accuracy, 1),
        'total_points': user.total_points,
        'level': user.level,
        'coins': user.coins,
        'streak_days': user.streak_days
    })


def check_and_unlock_achievements(user):
    """Helper function to check and unlock achievements"""
    unlocked_ids = UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    available = Achievement.objects.filter(is_active=True).exclude(id__in=unlocked_ids)

    for achievement in available:
        should_unlock = False

        if achievement.unlock_condition == 'points_earned':
            should_unlock = user.total_points >= achievement.unlock_value
        elif achievement.unlock_condition == 'level_reached':
            should_unlock = user.level >= achievement.unlock_value
        elif achievement.unlock_condition == 'streak_days':
            should_unlock = user.streak_days >= achievement.unlock_value

        if should_unlock:
            UserAchievement.objects.create(user=user, achievement=achievement)
            user.add_points(achievement.points_reward)
            user.add_coins(achievement.coins_reward)
