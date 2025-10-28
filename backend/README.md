# Math Arcade Platform - Django Backend

Django REST API backend for the Math Arcade platform with 3-tier subscriptions, OpenAI GPT-4 integration, and CityPay payment processing.

## Features

### 🔐 Authentication & Authorization
- JWT token-based authentication
- Custom user model with arcade features
- 3-tier subscription system (Free, Learning, Premium)
- Session management and middleware

### 💳 Payment Processing (CityPay)
- Hosted payment page integration
- Webhook handling for payment confirmation
- Recurring subscription management
- Jersey-based payment processor

### 🤖 AI Features (OpenAI GPT-4)
- **Tier 2 (Learning):**
  - AI Worksheet Generator
  - AI Tutoring assistant
  - 100 AI interactions/month

- **Tier 3 (Premium):**
  - All Tier 2 features
  - AI Answer Feedback
  - Personalized practice generation
  - Unlimited AI interactions

### 🎮 Arcade Features
- Points and leveling system
- Coins and achievements
- Daily streak tracking
- Progress analytics

## Tech Stack

- **Django 5.0** - Web framework
- **Django REST Framework** - API endpoints
- **PostgreSQL/SQLite** - Database
- **OpenAI GPT-4** - AI features
- **CityPay API** - Payment processing
- **JWT** - Authentication
- **Redis** - Caching (optional)

## Quick Start

### 1. Install Dependencies

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `../.env` and fill in your credentials:

```bash
# Required API Keys
OPENAI_API_KEY=sk-your-openai-api-key
CITYPAY_MERCHANT_ID=your-merchant-id
CITYPAY_LICENSE_KEY=your-license-key
CITYPAY_API_KEY=your-api-key
CITYPAY_POSTBACK_URL=https://yourdomain.com/api/payments/citypay/webhook/

# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 3. Run Setup Script

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create database and run migrations
- Create admin superuser
- Load initial achievements
- Collect static files

### 4. Start Development Server

```bash
python manage.py runserver
```

Server will be available at `http://localhost:8000`

## API Endpoints

### Authentication
```
POST   /api/auth/register/          - Register new user
POST   /api/auth/login/             - Login and get JWT tokens
POST   /api/auth/token/refresh/     - Refresh access token
GET    /api/auth/profile/           - Get user profile
GET    /api/auth/progress/          - Get arcade stats
GET    /api/auth/subscription-plans/ - Get available plans
GET    /api/auth/achievements/      - List all achievements
GET    /api/auth/my-achievements/   - Get user's achievements
```

### Payments
```
POST   /api/payments/create-subscription/   - Create payment page
POST   /api/payments/cancel-subscription/   - Cancel subscription
GET    /api/payments/subscription-status/   - Get subscription info
POST   /api/payments/citypay/webhook/       - CityPay webhook (public)
```

### AI Services
```
POST   /api/ai/generate-worksheet/   - Generate custom worksheet (Tier 2+)
POST   /api/ai/tutoring-help/        - Get AI tutoring help (Tier 2+)
POST   /api/ai/answer-feedback/      - Get answer feedback (Tier 3)
GET    /api/ai/my-worksheets/        - Get generated worksheets
GET    /api/ai/worksheet/<id>/       - Get worksheet details
```

### Questions
```
POST   /api/questions/submit-answer/  - Submit answer and track progress
GET    /api/questions/stats/          - Get user statistics
```

## API Documentation

Interactive API documentation (Swagger):
```
http://localhost:8000/api/docs/
```

API Schema:
```
http://localhost:8000/api/schema/
```

## Admin Panel

Access admin panel at `http://localhost:8000/admin/`

Default credentials (if created with setup.sh):
- Username: `admin`
- Password: (set during setup)

### Admin Features:
- User management
- Subscription monitoring
- Payment logs
- AI interaction tracking
- Achievement management

## Subscription Tiers

### Free (£0/month)
- 50 questions/month
- Basic keyboards
- Progress tracking
- No AI features

### Learning (£9.99/month)
- Unlimited questions
- AI Worksheet Generator
- AI Tutoring
- 100 AI interactions/month
- Achievements

### Premium (£19.99/month)
- All Learning features
- AI Answer Feedback
- Personalized practice
- Unlimited AI interactions
- Leaderboard access
- Exclusive themes

## CityPay Integration

### Testing
Use CityPay's test credentials for development. Configure in `.env`:

```env
CITYPAY_MERCHANT_ID=test-merchant-id
CITYPAY_LICENSE_KEY=test-license-key
CITYPAY_API_URL=https://sandbox.citypay.com/
```

### Production Setup
1. Get production credentials from CityPay
2. Update `.env` with production values
3. Set webhook URL: `https://yourdomain.com/api/payments/citypay/webhook/`
4. Test webhook with CityPay's testing tools

### Webhook Security
- All webhooks verified using HMAC-SHA256
- Signatures checked against license key
- Invalid requests rejected

## OpenAI API Setup

### Get API Key
1. Sign up at https://platform.openai.com/
2. Create API key
3. Add to `.env`: `OPENAI_API_KEY=sk-...`

### Cost Management
- Implement rate limiting (50/hour default)
- Monitor usage in OpenAI dashboard
- Estimated costs:
  - Worksheet generation: $0.10-0.30 per request
  - Tutoring help: $0.05-0.10 per request
  - Answer feedback: $0.05-0.15 per request

### Rate Limiting
Configured in `settings.py`:
```python
'DEFAULT_THROTTLE_RATES': {
    'anon': '100/hour',
    'user': '1000/hour',
    'ai_request': '50/hour',
}
```

## Database Migrations

Create migrations after model changes:
```bash
python manage.py makemigrations
python manage.py migrate
```

## Testing

Run tests:
```bash
python manage.py test
```

## Deployment

### Option 1: DigitalOcean App Platform

1. Push code to GitHub
2. Create new App on DigitalOcean
3. Connect repository
4. Set environment variables
5. Add PostgreSQL database
6. Deploy

### Option 2: Traditional VPS

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment
export DJANGO_SETTINGS_MODULE=config.settings.production

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Start with Gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Environment Variables for Production

```env
DEBUG=False
SECRET_KEY=strong-random-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:pass@host:5432/dbname
OPENAI_API_KEY=sk-...
CITYPAY_MERCHANT_ID=...
CITYPAY_LICENSE_KEY=...
CITYPAY_POSTBACK_URL=https://yourdomain.com/api/payments/citypay/webhook/
```

## Frontend Integration

Your existing static frontend needs these updates:

### 1. Add Authentication

```javascript
// Store JWT tokens
localStorage.setItem('access_token', token);
localStorage.setItem('refresh_token', refresh);

// Add to API requests
headers: {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
    'Content-Type': 'application/json'
}
```

### 2. Update Worksheet Submission

```javascript
// After checking answer
await fetch('http://localhost:8000/api/questions/submit-answer/', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        worksheet_id: 'quadratic-equations-demo',
        question_index: 0,
        student_answer: studentAnswer,
        student_answer_latex: latexAnswer,
        is_correct: isCorrect,
        time_spent: timeSpent
    })
});
```

### 3. Add AI Features

```javascript
// AI Tutoring
const response = await fetch('http://localhost:8000/api/ai/tutoring-help/', {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        question: questionText,
        context: 'Student is stuck on this problem'
    })
});
const { help_text } = await response.json();
```

## Troubleshooting

### Common Issues

**ImportError: No module named 'apps'**
```bash
# Make sure you're in backend/ directory
cd backend
python manage.py runserver
```

**Database errors**
```bash
# Reset database
rm db.sqlite3
python manage.py migrate
```

**CORS errors**
```bash
# Add your frontend URL to settings.py
CORS_ALLOWED_ORIGINS = ['http://localhost:8000']
```

**OpenAI API errors**
- Check API key is valid
- Verify account has credits
- Check rate limits

**CityPay webhook not working**
- Verify webhook URL is publicly accessible
- Check HMAC signature generation
- Review payment logs in admin panel

## Development

### Project Structure
```
backend/
├── apps/
│   ├── accounts/      # User auth & subscriptions
│   ├── questions/     # Question attempts tracking
│   ├── payments/      # CityPay integration
│   └── ai_services/   # OpenAI GPT-4 features
├── config/
│   ├── settings/      # Django settings
│   ├── urls.py        # URL routing
│   └── wsgi.py        # WSGI config
├── manage.py
├── requirements.txt
└── setup.sh
```

### Adding New Features

1. Create app: `python manage.py startapp myapp`
2. Add to `INSTALLED_APPS` in settings
3. Create models, views, serializers
4. Add URLs to `config/urls.py`
5. Run migrations

## Support

For issues and questions:
- Check logs: `backend/*.log`
- Admin panel: `/admin/`
- API docs: `/api/docs/`

## License

Proprietary - Math Arcade Platform
