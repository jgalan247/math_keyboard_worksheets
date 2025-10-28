"""
AI Services API Views
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle
from .openai_service import OpenAIService
from .models import AIInteraction, GeneratedWorksheet
import logging

logger = logging.getLogger(__name__)

# Lazy-load OpenAI service to avoid initialization errors at import time
def get_openai_service():
    """Get or create OpenAI service instance"""
    if not hasattr(get_openai_service, '_instance'):
        get_openai_service._instance = OpenAIService()
    return get_openai_service._instance


class AIRequestThrottle(UserRateThrottle):
    rate = '50/hour'


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AIRequestThrottle])
def generate_worksheet(request):
    """
    Generate custom worksheet using AI
    Tier 2+ only (Learning/Premium)

    POST /api/ai/generate-worksheet/
    Body:
    {
        "topic": "Fractions",
        "subtopic": "Adding Fractions",
        "difficulty": "KS3",
        "num_questions": 10,
        "keyboard_type": "fractions"
    }
    """
    user = request.user

    # Check subscription tier
    if user.subscription_tier == 'free':
        return Response(
            {'error': 'AI features require Learning or Premium subscription'},
            status=status.HTTP_403_FORBIDDEN
        )

    # Check AI usage limit
    if not user.can_use_ai():
        return Response(
            {'error': 'Monthly AI interaction limit reached. Upgrade to Premium for unlimited access.'},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )

    # Extract request data
    topic = request.data.get('topic')
    subtopic = request.data.get('subtopic', topic)
    difficulty = request.data.get('difficulty', 'KS3')
    num_questions = int(request.data.get('num_questions', 5))
    keyboard_type = request.data.get('keyboard_type', 'basic')

    try:
        # Generate questions
        result = get_openai_service().generate_worksheet_questions(
            topic=topic,
            subtopic=subtopic,
            difficulty=difficulty,
            num_questions=num_questions,
            keyboard_type=keyboard_type
        )

        # Save generated worksheet
        worksheet = GeneratedWorksheet.objects.create(
            user=user,
            title=f"{topic} - {subtopic}",
            topic=topic,
            subtopic=subtopic,
            difficulty=difficulty,
            questions_data=result,
            num_questions=len(result.get('questions', []))
        )

        # Track AI interaction
        user.increment_ai_usage()
        AIInteraction.objects.create(
            user=user,
            interaction_type='worksheet_generation',
            request_data=request.data,
            response_data=result,
            success=True
        )

        return Response({
            'worksheet_id': worksheet.id,
            'questions': result.get('questions', []),
            'message': f'Generated {len(result.get("questions", []))} questions'
        })

    except Exception as e:
        logger.error(f"Worksheet generation failed: {str(e)}")
        AIInteraction.objects.create(
            user=user,
            interaction_type='worksheet_generation',
            request_data=request.data,
            success=False,
            error_message=str(e)
        )
        return Response(
            {'error': f'Failed to generate worksheet: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AIRequestThrottle])
def get_tutoring_help(request):
    """
    Get AI tutoring help for a question
    Tier 2+ only

    POST /api/ai/tutoring-help/
    Body:
    {
        "question": "What is 2/5 + 3/4?",
        "context": "I don't know how to find common denominators"
    }
    """
    user = request.user

    if user.subscription_tier == 'free':
        return Response(
            {'error': 'AI tutoring requires Learning or Premium subscription'},
            status=status.HTTP_403_FORBIDDEN
        )

    if not user.can_use_ai():
        return Response(
            {'error': 'Monthly AI interaction limit reached'},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )

    question = request.data.get('question')
    context = request.data.get('context', '')

    try:
        help_text = get_openai_service().get_tutoring_help(
            question=question,
            student_context=context,
            user_tier=user.subscription_tier
        )

        user.increment_ai_usage()
        AIInteraction.objects.create(
            user=user,
            interaction_type='tutoring',
            request_data=request.data,
            response_data={'help_text': help_text},
            success=True
        )

        return Response({'help_text': help_text})

    except Exception as e:
        logger.error(f"Tutoring help failed: {str(e)}")
        return Response(
            {'error': f'Failed to get tutoring help: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([AIRequestThrottle])
def get_answer_feedback(request):
    """
    Get detailed feedback on incorrect answer
    Tier 3 only (Premium)

    POST /api/ai/answer-feedback/
    Body:
    {
        "question": "What is 2/5 + 3/4?",
        "correct_answer": "1 3/20",
        "student_answer": "5/9",
        "question_type": "fractions"
    }
    """
    user = request.user

    if user.subscription_tier != 'premium':
        return Response(
            {'error': 'AI feedback requires Premium subscription'},
            status=status.HTTP_403_FORBIDDEN
        )

    question = request.data.get('question')
    correct_answer = request.data.get('correct_answer')
    student_answer = request.data.get('student_answer')
    question_type = request.data.get('question_type', 'general')

    try:
        feedback = get_openai_service().analyze_student_answer(
            question=question,
            correct_answer=correct_answer,
            student_answer=student_answer,
            question_type=question_type
        )

        user.increment_ai_usage()
        AIInteraction.objects.create(
            user=user,
            interaction_type='feedback',
            request_data=request.data,
            response_data={'feedback': feedback},
            success=True
        )

        return Response({'feedback': feedback})

    except Exception as e:
        logger.error(f"Answer feedback failed: {str(e)}")
        return Response(
            {'error': f'Failed to generate feedback: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_generated_worksheets(request):
    """
    Get user's previously generated worksheets
    GET /api/ai/my-worksheets/
    """
    worksheets = GeneratedWorksheet.objects.filter(user=request.user)[:20]

    return Response([{
        'id': w.id,
        'title': w.title,
        'topic': w.topic,
        'subtopic': w.subtopic,
        'difficulty': w.difficulty,
        'num_questions': w.num_questions,
        'created_at': w.created_at
    } for w in worksheets])


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def worksheet_detail(request, worksheet_id):
    """
    Get details of a generated worksheet
    GET /api/ai/worksheet/<id>/
    """
    try:
        worksheet = GeneratedWorksheet.objects.get(id=worksheet_id, user=request.user)
        return Response({
            'id': worksheet.id,
            'title': worksheet.title,
            'topic': worksheet.topic,
            'subtopic': worksheet.subtopic,
            'difficulty': worksheet.difficulty,
            'questions': worksheet.questions_data.get('questions', []),
            'created_at': worksheet.created_at
        })
    except GeneratedWorksheet.DoesNotExist:
        return Response(
            {'error': 'Worksheet not found'},
            status=status.HTTP_404_NOT_FOUND
        )
