"""
Load initial achievements into database
Run with: python manage.py shell < load_achievements.py
"""
from apps.accounts.models import Achievement

achievements_data = [
    {
        'name': 'First Steps',
        'description': 'Complete your first question',
        'icon': '🎯',
        'unlock_condition': 'points_earned',
        'unlock_value': 10,
        'points_reward': 50,
        'coins_reward': 10,
        'is_active': True
    },
    {
        'name': 'Getting Started',
        'description': 'Earn 50 points',
        'icon': '⭐',
        'unlock_condition': 'points_earned',
        'unlock_value': 50,
        'points_reward': 75,
        'coins_reward': 15,
        'is_active': True
    },
    {
        'name': 'Century Club',
        'description': 'Earn 100 points',
        'icon': '💯',
        'unlock_condition': 'points_earned',
        'unlock_value': 100,
        'points_reward': 100,
        'coins_reward': 20,
        'is_active': True
    },
    {
        'name': 'Points Master',
        'description': 'Earn 500 points',
        'icon': '🌟',
        'unlock_condition': 'points_earned',
        'unlock_value': 500,
        'points_reward': 250,
        'coins_reward': 50,
        'is_active': True
    },
    {
        'name': 'Legend',
        'description': 'Earn 1000 points',
        'icon': '👑',
        'unlock_condition': 'points_earned',
        'unlock_value': 1000,
        'points_reward': 500,
        'coins_reward': 100,
        'is_active': True
    },
    {
        'name': 'Level 3',
        'description': 'Reach level 3',
        'icon': '🥉',
        'unlock_condition': 'level_reached',
        'unlock_value': 3,
        'points_reward': 100,
        'coins_reward': 25,
        'is_active': True
    },
    {
        'name': 'Level 5',
        'description': 'Reach level 5',
        'icon': '🥈',
        'unlock_condition': 'level_reached',
        'unlock_value': 5,
        'points_reward': 200,
        'coins_reward': 50,
        'is_active': True
    },
    {
        'name': 'Level 10',
        'description': 'Reach level 10',
        'icon': '🥇',
        'unlock_condition': 'level_reached',
        'unlock_value': 10,
        'points_reward': 500,
        'coins_reward': 100,
        'is_active': True
    },
    {
        'name': 'Hot Streak',
        'description': 'Maintain a 3-day streak',
        'icon': '🔥',
        'unlock_condition': 'streak_days',
        'unlock_value': 3,
        'points_reward': 75,
        'coins_reward': 15,
        'is_active': True
    },
    {
        'name': 'Week Warrior',
        'description': 'Maintain a 7-day streak',
        'icon': '💪',
        'unlock_condition': 'streak_days',
        'unlock_value': 7,
        'points_reward': 150,
        'coins_reward': 30,
        'is_active': True
    },
    {
        'name': 'Dedication',
        'description': 'Maintain a 30-day streak',
        'icon': '🏆',
        'unlock_condition': 'streak_days',
        'unlock_value': 30,
        'points_reward': 500,
        'coins_reward': 100,
        'is_active': True
    },
    {
        'name': 'Commitment',
        'description': 'Maintain a 100-day streak',
        'icon': '💎',
        'unlock_condition': 'streak_days',
        'unlock_value': 100,
        'points_reward': 2000,
        'coins_reward': 500,
        'is_active': True
    }
]

# Create achievements
created_count = 0
for achievement_data in achievements_data:
    achievement, created = Achievement.objects.get_or_create(
        name=achievement_data['name'],
        defaults=achievement_data
    )
    if created:
        created_count += 1
        print(f"✓ Created: {achievement.icon} {achievement.name}")
    else:
        print(f"- Already exists: {achievement.icon} {achievement.name}")

print(f"\n✓ Loaded {created_count} new achievements")
print(f"✓ Total achievements: {Achievement.objects.count()}")
