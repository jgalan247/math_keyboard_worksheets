# Math Arcade - Fractions Demo (Phase 1)

Simplified fractions learning platform with AI-generated worksheets, arcade theming, and no authentication required.

## Features

### 🎮 Arcade Theme
- Retro arcade styling with animated stars and power-ups
- Points, levels, and coins system
- Real-time HUD showing player stats
- Animated feedback for correct/incorrect answers

### 🤖 AI-Powered Learning
- **GPT-4 Worksheet Generation**: Unlimited unique fraction problems
- **AI Tutor**: Get instant help with visual explanations
- **Step-by-Step Solutions**: Detailed worked solutions with pizza slice analogies
- **Progressive Hints**: 2-3 hints per question to guide learning

### 🍕 Visual Learning
- Pizza slice analogies for fraction concepts
- LaTeX rendering with KaTeX for beautiful math notation
- MathLive keyboard for easy math input
- Worked solutions with visual descriptions

### 📊 Progress Tracking
- Session-based student tracking (no signup required)
- Points and leveling system
- Accuracy statistics
- Recent answer history

## Topics Covered

1. **Fractions - Same Denominator**: Adding and subtracting fractions with same denominator
2. **Fractions - Different Denominators**: Finding common denominators and combining fractions
3. **Fractions - Mixed Numbers**: Operations with mixed numbers
4. **Fractions - Multiplication**: Multiplying fractions
5. **Fractions - Division**: Dividing fractions

## Technology Stack

- **Backend**: Django 5.0
- **AI**: OpenAI GPT-4
- **Math Rendering**: KaTeX 0.16.9
- **Math Input**: MathLive 0.98.5
- **Styling**: Tailwind CSS (CDN)
- **Database**: SQLite (demo) / PostgreSQL (production)

## Quick Start

### Prerequisites

```bash
Python 3.10+
OpenAI API key
```

### Installation

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment** (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:

Create a `.env` file in the project root (one level up from backend/):

```env
# Required
OPENAI_API_KEY=sk-your-openai-api-key-here

# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (optional - defaults to SQLite)
DATABASE_URL=sqlite:///db.sqlite3
```

5. **Run migrations**:
```bash
python manage.py makemigrations fractions_demo
python manage.py migrate
```

6. **Create superuser** (optional, for admin access):
```bash
python manage.py createsuperuser
```

7. **Start development server**:
```bash
python manage.py runserver
```

8. **Open in browser**:
```
http://localhost:8000/demo/
```

## Usage

### For Students

1. **Visit the demo**: Navigate to `http://localhost:8000/demo/`
2. **Choose options**:
   - Select a fractions topic
   - Pick difficulty (Easy, Medium, Hard)
   - Choose number of questions (5, 8, 10, or 15)
3. **Click "Generate Worksheet"**: AI creates unique problems (takes 10-15 seconds)
4. **Solve problems**:
   - Use the MathLive keyboard for fraction input
   - Show your working in the text area
   - Click "Check Answer" to validate
5. **Get help**: Click "Get Help" for AI tutor assistance
6. **View solutions**: If incorrect, view step-by-step solutions
7. **Track progress**: Visit `/demo/progress/` to see your stats

### For Teachers/Admins

1. **Access admin panel**: `http://localhost:8000/admin/`
2. **Monitor student progress**:
   - View demo students
   - See generated worksheets
   - Review student answers and accuracy
3. **Analyze performance**:
   - Track which topics students struggle with
   - Monitor AI usage
   - Export data for reporting

## API Structure

### Views (No Authentication Required)

```python
GET  /demo/                          # Homepage - worksheet generator
POST /demo/generate-worksheet/      # Generate AI worksheet
GET  /demo/worksheet/<id>/           # Solve worksheet
POST /demo/check-answer/             # Validate answer
POST /demo/get-tutor-help/           # AI tutoring
GET  /demo/progress/                 # Student progress page
```

### Models

**DemoStudent**
- Session-based tracking (no signup)
- Points, level, coins
- Streak tracking

**FractionsWorksheet**
- AI-generated questions
- Topic, difficulty, size
- JSON questions storage

**DemoStudentAnswer**
- Answer tracking
- Correctness validation
- Points earned
- Working out

## AI Integration

### Worksheet Generation

The system uses GPT-4 to generate unique fraction problems with:

- **Question text and LaTeX**
- **Correct answer with alternatives**
- **Step-by-step solutions** with visual descriptions
- **Progressive hints** (2-3 per question)
- **Points values** based on difficulty

Example request:
```python
{
    "topic": "fractions_diff_denom",
    "difficulty": "medium",
    "num_questions": 5
}
```

### AI Tutor

Students can request help on any question. The AI provides:

- Simple explanation of the concept
- Visual description (pizza slices)
- Next steps to take
- Encouraging emoji

### Customization

Edit `apps/ai_services/openai_service.py` to modify:
- AI prompts
- Question formats
- Difficulty levels
- Visual descriptions

## Configuration

### Settings

Key settings in `config/settings/base.py`:

```python
INSTALLED_APPS = [
    ...
    'apps.fractions_demo',  # Phase 1 demo
]

# Session configuration for demo students
SESSION_COOKIE_AGE = 86400 * 30  # 30 days
```

### Environment Variables

```env
# Required
OPENAI_API_KEY=sk-...              # OpenAI API key

# Optional
OPENAI_MODEL=gpt-4-turbo-preview   # AI model to use
DEBUG=True                         # Django debug mode
```

## Deployment

### Development

```bash
python manage.py runserver
```

### Production (DigitalOcean App Platform)

1. Set environment variables in App Platform dashboard
2. Set `DEBUG=False`
3. Use PostgreSQL database
4. Configure allowed hosts
5. Collect static files:
```bash
python manage.py collectstatic
```

### Docker (Optional)

```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## Cost Estimation

### OpenAI API Costs

Based on GPT-4 Turbo pricing:

- **Worksheet generation** (5 questions): ~$0.10-0.30
- **Tutor help**: ~$0.05-0.10
- **Monthly estimate** (100 worksheets): ~$10-30

### Optimization Tips

1. Cache commonly requested worksheets
2. Limit worksheet generation to logged-in users (Phase 2)
3. Use GPT-3.5 for simpler questions
4. Implement rate limiting

## Troubleshooting

### Common Issues

**"ModuleNotFoundError: No module named 'rest_framework_simplejwt'"**
```bash
pip install -r requirements.txt
```

**"OpenAI API key not found"**
- Check `.env` file exists in project root
- Verify `OPENAI_API_KEY` is set correctly

**"Database errors"**
```bash
python manage.py makemigrations
python manage.py migrate
```

**"Template not found"**
- Ensure `templates/fractions_demo/` directory exists
- Check `TEMPLATES` settings in `base.py`

**"Static files not loading"**
```bash
python manage.py collectstatic
```

**"AI generation takes too long"**
- Normal for GPT-4 (10-15 seconds)
- Consider using GPT-3.5-turbo for faster responses
- Implement background task queue (Celery)

### Debug Mode

Enable detailed logging:

```python
# settings/development.py
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'apps.fractions_demo': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

## Next Steps (Phase 2)

- [ ] User authentication and registration
- [ ] Subscription tiers (Free, Learning, Premium)
- [ ] Payment integration (CityPay)
- [ ] More topics (Algebra, Quadratics, Calculus)
- [ ] Leaderboards
- [ ] Achievements system
- [ ] Parent/teacher dashboards
- [ ] Mobile app

## File Structure

```
backend/
├── apps/
│   └── fractions_demo/
│       ├── __init__.py
│       ├── admin.py           # Admin configuration
│       ├── apps.py            # App config
│       ├── models.py          # Database models
│       ├── views.py           # View logic
│       └── urls.py            # URL routing
├── templates/
│   └── fractions_demo/
│       ├── base.html          # Base template with arcade theme
│       ├── index.html         # Homepage/worksheet generator
│       ├── worksheet.html     # Worksheet solving interface
│       └── progress.html      # Student progress page
├── config/
│   ├── settings/
│   │   └── base.py           # Settings (includes fractions_demo)
│   └── urls.py               # Main URL config
└── manage.py
```

## Support

For issues or questions:
- Check the main `README.md`
- Review Django admin logs
- Check OpenAI API dashboard for usage
- Enable DEBUG mode for detailed errors

## License

Proprietary - Math Arcade Platform

---

**Happy Learning! 🎮📚🍕**
