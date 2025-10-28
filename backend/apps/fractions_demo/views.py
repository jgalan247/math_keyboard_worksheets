"""
Fractions Demo Views - Simplified Phase 1
No authentication required for demo mode
"""
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from .models import DemoStudent, FractionsWorksheet, DemoStudentAnswer
from apps.ai_services.openai_service import OpenAIService
import json
import uuid
import logging
import re

logger = logging.getLogger(__name__)


def get_or_create_demo_student(request):
    """Get or create demo student from session"""
    session_id = request.session.get('demo_student_id')

    if not session_id:
        session_id = str(uuid.uuid4())
        request.session['demo_student_id'] = session_id

    student, created = DemoStudent.objects.get_or_create(
        session_id=session_id,
        defaults={'name': 'Demo Student'}
    )

    return student


def index(request):
    """Homepage - Arcade themed worksheet selector"""
    student = get_or_create_demo_student(request)

    # Get recent worksheets for this student (reusable worksheets)
    recent_worksheets = FractionsWorksheet.objects.filter(
        demo_student=student
    ).order_by('-created_at')[:10]

    context = {
        'student': student,
        'topic_choices': FractionsWorksheet.TOPIC_CHOICES,
        'difficulty_choices': FractionsWorksheet.DIFFICULTY_CHOICES,
        'size_choices': FractionsWorksheet.SIZE_CHOICES,
        'recent_worksheets': recent_worksheets,
    }
    return render(request, 'fractions_demo/index.html', context)


@require_http_methods(["POST"])
@csrf_exempt  # For demo purposes only
def generate_worksheet(request):
    """Generate new worksheet using AI - No auth required for demo"""
    try:
        data = json.loads(request.body)
        topic = data.get('topic')
        difficulty = data.get('difficulty')
        num_questions = int(data.get('num_questions', 5))

        # Get demo student
        student = get_or_create_demo_student(request)

        # Map topic to subtopic description
        topic_map = {
            'fractions_same_denom': 'Adding and subtracting fractions with same denominator',
            'fractions_diff_denom': 'Adding and subtracting fractions with different denominators',
            'fractions_mixed': 'Operations with mixed numbers',
            'fractions_multiply': 'Multiplying fractions',
            'fractions_divide': 'Dividing fractions',
        }

        subtopic = topic_map.get(topic, 'Fractions')

        # Generate using existing AI service
        ai_service = OpenAIService()
        result = ai_service.generate_worksheet_questions(
            topic='Fractions',
            subtopic=subtopic,
            difficulty=difficulty.upper(),
            num_questions=num_questions,
            keyboard_type='fractions'
        )

        # Save worksheet
        worksheet = FractionsWorksheet.objects.create(
            topic=topic,
            difficulty=difficulty,
            num_questions=num_questions,
            questions_json=result,
            demo_student=student
        )

        logger.info(f"Generated worksheet {worksheet.id} for demo student {student.session_id}")

        return JsonResponse({
            'success': True,
            'worksheet_id': worksheet.id,
            'questions': result.get('questions', [])
        })

    except Exception as e:
        logger.error(f"Worksheet generation failed: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def worksheet_view(request, worksheet_id):
    """Display worksheet for solving"""
    worksheet = get_object_or_404(FractionsWorksheet, id=worksheet_id)
    student = get_or_create_demo_student(request)

    questions = worksheet.get_questions().get('questions', [])

    context = {
        'worksheet': worksheet,
        'student': student,
        'questions': questions,
        'questions_json': json.dumps(questions),
    }
    return render(request, 'fractions_demo/worksheet.html', context)


@require_http_methods(["POST"])
@csrf_exempt
def check_answer(request):
    """Check student's answer"""
    try:
        data = json.loads(request.body)
        worksheet_id = data.get('worksheet_id')
        question_number = data.get('question_number')
        student_answer = data.get('answer', '').strip()
        working_out = data.get('working_out', '')

        worksheet = FractionsWorksheet.objects.get(id=worksheet_id)
        questions = worksheet.get_questions().get('questions', [])
        question = questions[question_number]

        # Normalize answers for comparison
        def normalize_latex(latex_str):
            """Normalize LaTeX for comparison"""
            if not latex_str:
                return ''

            # Remove all whitespace
            normalized = re.sub(r'\s+', '', latex_str)
            # Convert to lowercase
            normalized = normalized.lower()

            # Convert \frac{num}{den} to num/den (with braces)
            normalized = re.sub(r'\\frac\{([^}]+)\}\{([^}]+)\}', r'\1/\2', normalized)

            # Convert \frac without braces: \frac57 -> 5/7, \fracab -> a/b
            # This handles single digit/char numerator and denominator
            normalized = re.sub(r'\\frac(\w)(\w)', r'\1/\2', normalized)

            # Also convert plain text fractions with line break to /
            # Handle "5\n7" or "5 7" pattern (numerator newline/space denominator)
            normalized = re.sub(r'(\d+)\n(\d+)', r'\1/\2', normalized)

            # Remove extra backslashes from escaped LaTeX
            normalized = normalized.replace('\\\\', '\\')

            # Normalize common operators
            normalized = normalized.replace('\\times', '*')
            normalized = normalized.replace('\\div', '/')
            normalized = normalized.replace('\\cdot', '*')

            return normalized

        correct_answer_raw = question.get('correct_answer', '')
        correct_answer = normalize_latex(correct_answer_raw)
        student_answer_normalized = normalize_latex(student_answer)

        logger.info(f"Answer comparison:")
        logger.info(f"  Student raw: '{student_answer}'")
        logger.info(f"  Student normalized: '{student_answer_normalized}'")
        logger.info(f"  Correct raw: '{correct_answer_raw}'")
        logger.info(f"  Correct normalized: '{correct_answer}'")

        # Check for exact match first
        is_correct = student_answer_normalized == correct_answer

        # If not matching, check for fraction equivalence
        if not is_correct:
            def parse_fraction(s):
                """Parse a fraction string like '3/9' into numerator and denominator"""
                match = re.match(r'^(\d+)/(\d+)$', s)
                if match:
                    return int(match.group(1)), int(match.group(2))
                return None, None

            def fractions_equal(frac1_str, frac2_str):
                """Check if two fractions are mathematically equal"""
                n1, d1 = parse_fraction(frac1_str)
                n2, d2 = parse_fraction(frac2_str)

                if n1 is not None and n2 is not None:
                    # Cross multiply: n1/d1 == n2/d2 if n1*d2 == n2*d1
                    return n1 * d2 == n2 * d1
                return False

            # Try fraction equivalence check
            if fractions_equal(student_answer_normalized, correct_answer):
                is_correct = True
                logger.info(f"Matched using fraction equivalence")
            else:
                # Simple string comparison as fallback
                simple_correct = correct_answer_raw.replace(' ', '').replace('\n', '').lower()
                simple_student = student_answer.replace(' ', '').replace('\n', '').lower()

                # Also try comparing with / converted to frac
                frac_student = re.sub(r'(\d+)/(\d+)', r'\\frac{\1}{\2}', simple_student)
                frac_correct = re.sub(r'(\d+)/(\d+)', r'\\frac{\1}{\2}', simple_correct)

                is_correct = simple_student == simple_correct or frac_student == simple_correct or simple_student == frac_correct

                if is_correct:
                    logger.info(f"Matched using fallback comparison")

        # Get demo student
        student = get_or_create_demo_student(request)

        # Award points if correct
        points = 0
        leveled_up = False
        if is_correct:
            points = question.get('points_value', 10)
            leveled_up = student.add_points(points)

        # Save answer
        DemoStudentAnswer.objects.create(
            demo_student=student,
            worksheet=worksheet,
            question_number=question_number,
            student_answer=student_answer,
            is_correct=is_correct,
            points_earned=points,
            working_out=working_out
        )

        logger.info(f"Answer checked: student={student.session_id}, correct={is_correct}, points={points}")

        return JsonResponse({
            'correct': is_correct,
            'points_earned': points,
            'correct_answer': question.get('correct_answer_latex', question.get('correct_answer', '')),
            'total_points': student.total_points,
            'level': student.level,
            'coins': student.coins,
            'leveled_up': leveled_up,
            'worked_solution': question.get('worked_solution_steps', [])
        })

    except Exception as e:
        logger.error(f"Answer check failed: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def get_tutor_help(request):
    """Get AI tutor assistance - Demo mode with permanent storage"""
    try:
        data = json.loads(request.body)
        question_latex = data.get('question_latex')
        question_text = data.get('question_text')
        worksheet_id = data.get('worksheet_id')
        question_number = data.get('question_number')
        step_number = data.get('step_number', 0)

        # If worksheet_id and question_number provided, check if help already exists
        if worksheet_id and question_number is not None:
            try:
                worksheet = FractionsWorksheet.objects.get(id=worksheet_id)
                questions_data = worksheet.get_questions()
                questions = questions_data.get('questions', [])

                if question_number < len(questions):
                    question = questions[question_number]

                    # Check if tutor help already exists for this question
                    if 'tutor_help' in question and question['tutor_help']:
                        logger.info(f"Using saved tutor help for worksheet {worksheet_id}, question {question_number}")
                        return JsonResponse({
                            'success': True,
                            'help': question['tutor_help'],
                            'cached': True,
                            'source': 'database'
                        })
            except FractionsWorksheet.DoesNotExist:
                pass

        # Generate new tutor help using AI
        ai_service = OpenAIService()
        help_response = ai_service.get_tutoring_help(
            question=question_text or question_latex,
            student_context=f"Student is on step {step_number}" if step_number > 0 else "",
            user_tier="demo"
        )

        # Ensure response has all required fields
        if not isinstance(help_response, dict):
            help_response = {
                "explanation": str(help_response),
                "visual": "Let's visualize this problem with shapes",
                "next_step": "Try working through it step by step.",
                "emoji": "🍕"
            }

        # Save the tutor help permanently in the worksheet JSON
        if worksheet_id and question_number is not None:
            try:
                worksheet = FractionsWorksheet.objects.get(id=worksheet_id)
                questions_data = worksheet.get_questions()

                if 'questions' in questions_data:
                    questions = questions_data['questions']
                    if question_number < len(questions):
                        # Add tutor help to the specific question
                        questions[question_number]['tutor_help'] = help_response

                        # Save back to database
                        worksheet.questions_json = questions_data
                        worksheet.save()

                        logger.info(f"Saved tutor help permanently for worksheet {worksheet_id}, question {question_number}")
            except Exception as save_error:
                logger.error(f"Failed to save tutor help: {str(save_error)}", exc_info=True)

        return JsonResponse({
            'success': True,
            'help': help_response,
            'cached': False,
            'source': 'ai_generated'
        })

    except Exception as e:
        logger.error(f"Tutor help failed: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': str(e),
            'help': {
                "explanation": "I'm here to help! Let's work through this step by step. This question is asking you to perform an operation with fractions.",
                "visual": "Let's visualize the fractions:\n\n███▢▢▢▢  (Example: some slices filled)\n██▢▢▢▢▢  (More slices to work with)",
                "next_step": "First, identify what operation you need to do (addition, subtraction, multiplication, or division). Then check if the denominators are the same.",
                "emoji": "🍕"
            },
            'cached': False,
            'source': 'fallback'
        })


def student_progress(request):
    """View demo student progress"""
    student = get_or_create_demo_student(request)

    # Get all answers for stats calculation (don't slice yet)
    all_answers = DemoStudentAnswer.objects.filter(demo_student=student)

    # Calculate stats on full queryset
    total_attempts = all_answers.count()
    correct_attempts = all_answers.filter(is_correct=True).count()
    accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

    # Now get recent answers for display (slice at the end)
    recent_answers = all_answers.order_by('-timestamp')[:20]

    context = {
        'student': student,
        'recent_answers': recent_answers,
        'total_attempts': total_attempts,
        'correct_attempts': correct_attempts,
        'accuracy': round(accuracy, 1),
    }
    return render(request, 'fractions_demo/progress.html', context)


def test_keyboard(request):
    """Simple test page for keyboard functionality"""
    return render(request, 'fractions_demo/test_keyboard.html')


def test_simple(request):
    """Simple textarea + KaTeX test"""
    return render(request, 'fractions_demo/test_simple.html')
