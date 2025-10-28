"""
Views for accounts app - Authentication and User Management
"""
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django.conf import settings
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    SubscriptionSerializer,
    AchievementSerializer,
    UserAchievementSerializer
)
from .models import Achievement, UserAchievement

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    User registration endpoint
    POST /api/auth/register/
    """
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response({
            'user': UserProfileSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Registration successful'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """
    User login endpoint
    POST /api/auth/login/
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': 'Please provide both username and password'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)

        if user is None:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response({
            'user': UserProfileSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        })


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get and update user profile
    GET/PUT /api/auth/profile/
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserProgressView(APIView):
    """
    Get user progress and arcade stats
    GET /api/auth/progress/
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            'total_points': user.total_points,
            'level': user.level,
            'coins': user.coins,
            'streak_days': user.streak_days,
            'monthly_questions_used': user.monthly_questions_used,
            'ai_interactions_this_month': user.ai_interactions_this_month,
            'subscription_tier': user.subscription_tier,
            'can_use_questions': user.can_use_questions(),
            'can_use_ai': user.can_use_ai(),
        })


class SubscriptionPlansView(APIView):
    """
    Get available subscription plans
    GET /api/auth/subscription-plans/
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(settings.SUBSCRIPTION_PLANS)


class UserSubscriptionsView(generics.ListAPIView):
    """
    Get user's subscription history
    GET /api/auth/subscriptions/
    """
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return self.request.user.subscriptions.all()


class AchievementsListView(generics.ListAPIView):
    """
    Get all available achievements
    GET /api/auth/achievements/
    """
    serializer_class = AchievementSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Achievement.objects.filter(is_active=True)


class UserAchievementsView(generics.ListAPIView):
    """
    Get user's unlocked achievements
    GET /api/auth/my-achievements/
    """
    serializer_class = UserAchievementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_achievements(request):
    """
    Check and unlock any new achievements for user
    POST /api/auth/check-achievements/
    """
    user = request.user
    newly_unlocked = []

    # Get all achievements user hasn't unlocked yet
    unlocked_ids = UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    available_achievements = Achievement.objects.filter(is_active=True).exclude(id__in=unlocked_ids)

    for achievement in available_achievements:
        should_unlock = False

        # Check unlock conditions
        if achievement.unlock_condition == 'questions_solved':
            # This would need to be tracked separately in Question models
            pass
        elif achievement.unlock_condition == 'points_earned':
            should_unlock = user.total_points >= achievement.unlock_value
        elif achievement.unlock_condition == 'streak_days':
            should_unlock = user.streak_days >= achievement.unlock_value
        elif achievement.unlock_condition == 'level_reached':
            should_unlock = user.level >= achievement.unlock_value

        if should_unlock:
            # Unlock achievement
            user_achievement = UserAchievement.objects.create(
                user=user,
                achievement=achievement
            )
            # Award rewards
            user.add_points(achievement.points_reward)
            user.add_coins(achievement.coins_reward)

            newly_unlocked.append(AchievementSerializer(achievement).data)

    return Response({
        'newly_unlocked': newly_unlocked,
        'message': f'Unlocked {len(newly_unlocked)} new achievements!'
    })
