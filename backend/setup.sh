#!/bin/bash
# Math Arcade Platform - Setup Script

echo "========================================="
echo "Math Arcade Platform - Django Backend Setup"
echo "========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f "../.env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example ../.env
    echo "⚠️  IMPORTANT: Edit ../.env and add your API keys:"
    echo "   - OPENAI_API_KEY"
    echo "   - CITYPAY_MERCHANT_ID"
    echo "   - CITYPAY_LICENSE_KEY"
    echo "   - CITYPAY_API_KEY"
    echo ""
    read -p "Press enter to continue after editing .env file..."
fi

# Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo "Creating admin superuser..."
python manage.py createsuperuser --username admin --email admin@matharcade.com

# Load initial data (achievements)
echo "Loading initial achievements..."
python manage.py shell <<EOF
from apps.accounts.models import Achievement

achievements = [
    {
        'name': 'First Steps',
        'description': 'Complete your first question',
        'icon': '🎯',
        'unlock_condition': 'points_earned',
        'unlock_value': 10,
        'points_reward': 50,
        'coins_reward': 10
    },
    {
        'name': 'Century Club',
        'description': 'Earn 100 points',
        'icon': '💯',
        'unlock_condition': 'points_earned',
        'unlock_value': 100,
        'points_reward': 100,
        'coins_reward': 20
    },
    {
        'name': 'Level 5 Master',
        'description': 'Reach level 5',
        'icon': '⭐',
        'unlock_condition': 'level_reached',
        'unlock_value': 5,
        'points_reward': 200,
        'coins_reward': 50
    },
    {
        'name': 'Week Warrior',
        'description': 'Maintain a 7-day streak',
        'icon': '🔥',
        'unlock_condition': 'streak_days',
        'unlock_value': 7,
        'points_reward': 150,
        'coins_reward': 30
    },
    {
        'name': 'Dedication',
        'description': 'Maintain a 30-day streak',
        'icon': '🏆',
        'unlock_condition': 'streak_days',
        'unlock_value': 30,
        'points_reward': 500,
        'coins_reward': 100
    }
]

for achievement_data in achievements:
    Achievement.objects.get_or_create(**achievement_data)

print("✓ Loaded achievements")
EOF

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "========================================="
echo "✓ Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Start the development server:"
echo "   python manage.py runserver"
echo ""
echo "2. Access the admin panel:"
echo "   http://localhost:8000/admin"
echo ""
echo "3. API Documentation:"
echo "   http://localhost:8000/api/docs/"
echo ""
echo "4. Test API endpoints with your frontend"
echo ""
echo "========================================="
