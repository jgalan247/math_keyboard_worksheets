# Phase 1 Fractions Demo - Quick Setup Guide

## What Was Created

A **simplified fractions learning platform** with:
- ✅ AI-generated worksheets using GPT-4
- ✅ Arcade theme with points/levels/coins
- ✅ MathLive keyboard for math input
- ✅ AI tutor with pizza slice visual explanations
- ✅ Session-based tracking (no signup required)
- ✅ Progress tracking and statistics
- ✅ Step-by-step worked solutions

## Files Created

### 1. Django App (`apps/fractions_demo/`)
- `models.py` - DemoStudent, FractionsWorksheet, DemoStudentAnswer
- `views.py` - Homepage, worksheet generation, answer checking, AI tutor
- `urls.py` - URL routing for demo
- `admin.py` - Admin panel configuration

### 2. Templates (`templates/fractions_demo/`)
- `base.html` - Base template with arcade theme, CSS, animations
- `index.html` - Homepage with worksheet generator
- `worksheet.html` - Interactive worksheet solver with MathLive
- `progress.html` - Student progress and statistics

### 3. Configuration Updates
- `config/urls.py` - Added `/demo/` route
- `config/settings/base.py` - Added `apps.fractions_demo` to INSTALLED_APPS

### 4. Documentation
- `FRACTIONS_DEMO_README.md` - Complete documentation
- `PHASE1_SETUP.md` - This quick setup guide

## Quick Start (5 Steps)

### Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Required packages already in requirements.txt:**
- Django 5.0.1
- openai 1.54.3
- djangorestframework
- All other dependencies

### Step 2: Set Environment Variables

Create `.env` file in project root (one level up from backend/):

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

**Get OpenAI API Key:**
1. Visit https://platform.openai.com/
2. Sign up or log in
3. Go to API Keys section
4. Create new secret key
5. Copy and paste into `.env`

### Step 3: Run Migrations

```bash
python manage.py makemigrations fractions_demo
python manage.py migrate
```

This creates the database tables:
- `fractions_demo_demostudent`
- `fractions_demo_fractionsworksheet`
- `fractions_demo_demostudentanswer`

### Step 4: Create Admin User (Optional)

```bash
python manage.py createsuperuser
```

Follow prompts to create admin account.

### Step 5: Start Server

```bash
python manage.py runserver
```

Visit:
- **Demo**: http://localhost:8000/demo/
- **Admin**: http://localhost:8000/admin/
- **API Docs**: http://localhost:8000/api/docs/

## Testing the Demo

### 1. Generate Worksheet

1. Open http://localhost:8000/demo/
2. Select:
   - Topic: "Fractions - Same Denominator"
   - Difficulty: "Easy"
   - Questions: "5 Questions"
3. Click "GENERATE WORKSHEET"
4. Wait 10-15 seconds for AI generation

### 2. Solve Questions

1. Use MathLive keyboard to enter fractions
2. Click ⌨️ Keyboard button to show/hide virtual keyboard
3. Enter answer (e.g., `3/4`)
4. Click "CHECK ANSWER"
5. See instant feedback and points earned

### 3. Use AI Tutor

1. Click "GET HELP" button
2. Wait for AI response
3. See visual explanation with pizza slices
4. Get hints and next steps

### 4. View Progress

1. Click "PROGRESS" in navigation
2. See total points, level, coins
3. View recent answers and accuracy

## Expected Behavior

### Worksheet Generation
- Takes 10-15 seconds (normal for GPT-4)
- Generates unique questions each time
- Includes worked solutions with visual descriptions

### Answer Checking
- Instant validation
- Points awarded for correct answers:
  - Easy: 5 points
  - Medium: 10 points
  - Hard: 15 points
- Level up every 100 points
- Coins = points / 10

### AI Tutor
- Takes 3-5 seconds to respond
- Provides friendly, encouraging help
- Includes pizza slice analogies
- Doesn't give away the answer

## Admin Panel Features

Access at http://localhost:8000/admin/

### Demo Students
- View all session-based students
- See points, levels, coins
- Track activity

### Fractions Worksheets
- All generated worksheets
- Topic, difficulty, questions
- Creation timestamp

### Demo Student Answers
- Answer history
- Correct/incorrect status
- Points earned
- Student working out

## Integration with Existing Backend

The fractions demo integrates seamlessly:

### Uses Existing AI Service
```python
from apps.ai_services.openai_service import OpenAIService
```
- Calls `generate_worksheet_questions()`
- Calls `get_tutoring_help()`

### Separate from Main API
- No authentication required
- No subscription checks
- Session-based student tracking
- Located at `/demo/` route

### Can Be Used Alongside Full Platform
- Full platform: `/api/...` (with auth)
- Demo: `/demo/` (no auth)
- Shared AI service
- Separate database tables

## Customization Options

### Change AI Model

Edit `apps/ai_services/openai_service.py`:

```python
self.model = "gpt-3.5-turbo"  # Faster, cheaper
# or
self.model = "gpt-4-turbo-preview"  # Current default
```

### Modify Question Count Options

Edit `apps/fractions_demo/models.py`:

```python
SIZE_CHOICES = [
    (3, '3 Questions'),  # Add more options
    (5, '5 Questions'),
    (10, '10 Questions'),
    (20, '20 Questions'),  # Add more options
]
```

### Change Points Values

Edit `apps/fractions_demo/views.py` in `check_answer()`:

```python
points = question.get('points_value', 10)  # Change default
```

### Adjust Level Requirements

Edit `apps/fractions_demo/models.py` in `add_points()`:

```python
new_level = (self.total_points // 50) + 1  # Level up every 50 points
```

## Cost Management

### OpenAI API Costs

Current usage:
- ~$0.10-0.30 per worksheet (5-10 questions)
- ~$0.05-0.10 per tutor help request

### Optimization Tips

1. **Set Monthly Budget** in OpenAI dashboard
2. **Implement Rate Limiting**:
```python
# In views.py
from django.core.cache import cache

def generate_worksheet(request):
    key = f"worksheet_gen_{request.session.session_key}"
    if cache.get(key):
        return JsonResponse({'error': 'Please wait before generating another worksheet'})
    cache.set(key, True, 60)  # 1 minute cooldown
```

3. **Use GPT-3.5 for Simpler Topics**:
```python
# In openai_service.py
if difficulty == 'easy':
    self.model = "gpt-3.5-turbo"
```

## Troubleshooting

### Issue: "No module named apps.fractions_demo"

**Solution:**
```bash
# Make sure you're in backend/ directory
pwd  # Should show .../backend
python manage.py runserver
```

### Issue: "OpenAI API Error"

**Solution:**
```bash
# Check .env file
cat ../.env  # Should show OPENAI_API_KEY
# Verify key is valid at platform.openai.com
```

### Issue: "Template not found"

**Solution:**
```bash
# Check templates directory exists
ls templates/fractions_demo/
# Should show: base.html index.html worksheet.html progress.html
```

### Issue: "Database errors"

**Solution:**
```bash
# Delete database and start fresh
rm db.sqlite3
python manage.py migrate
```

### Issue: "Static files not loading (CSS/JS)"

**Solution:**
- Templates use CDN for Tailwind, KaTeX, MathLive
- No local static files needed for demo
- CSS is inline in base.html

## Next Steps

### For Testing
1. Generate worksheets with different topics
2. Try all difficulty levels
3. Test AI tutor on various questions
4. Check progress tracking
5. Monitor admin panel

### For Development
1. Review the code in `apps/fractions_demo/`
2. Customize templates in `templates/fractions_demo/`
3. Modify AI prompts in `apps/ai_services/openai_service.py`
4. Add more topics to `TOPIC_CHOICES`

### For Production
1. Set up PostgreSQL database
2. Configure environment variables
3. Set `DEBUG=False`
4. Deploy to DigitalOcean/Heroku
5. Monitor OpenAI API usage

## Support

Questions? Check:
1. `FRACTIONS_DEMO_README.md` - Full documentation
2. `README.md` - Main backend documentation
3. Django admin logs at `/admin/`
4. Browser console for JavaScript errors
5. Terminal for Django errors

## Success Checklist

- [ ] Dependencies installed
- [ ] `.env` file configured with OpenAI key
- [ ] Migrations run successfully
- [ ] Server starts without errors
- [ ] Can access http://localhost:8000/demo/
- [ ] Worksheet generates successfully
- [ ] Can submit and check answers
- [ ] AI tutor responds
- [ ] Progress page works
- [ ] Admin panel accessible

If all checked, you're ready to go! 🎉

---

**Created:** Django fractions demo app
**Location:** `/demo/`
**No auth required:** Yes
**AI-powered:** Yes (GPT-4)
**Arcade theme:** Yes
**Ready to use:** Yes! 🚀
