# Phase 1 Fractions Demo - Quick Reference

## 🚀 Start Server (1 command)

```bash
cd backend && python manage.py runserver
```

Visit: **http://localhost:8000/demo/**

## 📁 Key Files

| File | What It Does |
|------|--------------|
| `apps/fractions_demo/models.py` | Database models (Student, Worksheet, Answer) |
| `apps/fractions_demo/views.py` | All the logic (generate, check, tutor) |
| `templates/fractions_demo/base.html` | Arcade theme CSS & animations |
| `templates/fractions_demo/worksheet.html` | Main solving interface |

## 🔧 Common Tasks

### Generate Migration
```bash
python manage.py makemigrations fractions_demo
python manage.py migrate
```

### Create Admin User
```bash
python manage.py createsuperuser
```

### Access Admin Panel
```
http://localhost:8000/admin/
```

### Run Tests (Future)
```bash
python manage.py test apps.fractions_demo
```

### Check AI Usage
```bash
# Visit OpenAI dashboard
https://platform.openai.com/usage
```

## 🎯 URL Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/demo/` | GET | Homepage |
| `/demo/generate-worksheet/` | POST | Generate AI worksheet |
| `/demo/worksheet/<id>/` | GET | Solve worksheet |
| `/demo/check-answer/` | POST | Check answer |
| `/demo/get-tutor-help/` | POST | AI tutor |
| `/demo/progress/` | GET | View stats |

## 🔑 Environment Variables

Required in `.env`:
```env
OPENAI_API_KEY=sk-...
SECRET_KEY=...
DEBUG=True
```

## 🐛 Quick Debug

### Check server is running
```bash
curl http://localhost:8000/demo/
```

### Check AI key is loaded
```bash
python manage.py shell
>>> from django.conf import settings
>>> settings.OPENAI_API_KEY
```

### Check migrations applied
```bash
python manage.py showmigrations fractions_demo
```

### View logs
```bash
# Terminal where runserver is running
# Errors show in red
```

## 📊 Database Schema

```
DemoStudent
├── session_id (unique)
├── total_points
├── level
└── coins

FractionsWorksheet
├── topic (choice)
├── difficulty (choice)
├── num_questions (choice)
└── questions_json (JSONField)

DemoStudentAnswer
├── demo_student (FK)
├── worksheet (FK)
├── question_number
├── student_answer
└── is_correct
```

## 🎨 Customize

### Change Colors
Edit `templates/fractions_demo/base.html`:
```css
:root {
    --arcade-blue: #3B82F6;
    --arcade-purple: #8B5CF6;
}
```

### Add Topics
Edit `apps/fractions_demo/models.py`:
```python
TOPIC_CHOICES = [
    ('new_topic', 'New Topic Name'),
]
```

### Modify Points
Edit `apps/fractions_demo/views.py`:
```python
# In check_answer function
points = question.get('points_value', 10)
```

## 💰 Cost Tracking

| Item | Cost |
|------|------|
| Worksheet (5Q) | ~$0.15 |
| Tutor help | ~$0.08 |
| 100 worksheets/month | ~$15 |

Monitor at: https://platform.openai.com/usage

## ⚡ Performance Tips

1. **Cache worksheets** (future):
```python
from django.core.cache import cache
cache.set(f'worksheet_{topic}_{difficulty}', worksheet, 3600)
```

2. **Use GPT-3.5** for easy questions:
```python
# In openai_service.py
if difficulty == 'easy':
    self.model = "gpt-3.5-turbo"
```

3. **Rate limit** generation:
```python
# In views.py
if cache.get(f'rate_{session_id}'):
    return JsonResponse({'error': 'Too many requests'})
cache.set(f'rate_{session_id}', True, 60)
```

## 🔍 Troubleshooting

| Error | Fix |
|-------|-----|
| ModuleNotFoundError | `pip install -r requirements.txt` |
| Template not found | Check `templates/fractions_demo/` exists |
| AI key error | Check `.env` has `OPENAI_API_KEY` |
| Database error | `python manage.py migrate` |
| No module 'apps' | Run from `backend/` directory |

## 📱 Frontend JavaScript

### Check Answer
```javascript
await fetch('/demo/check-answer/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        worksheet_id: 1,
        question_number: 0,
        answer: "3/4"
    })
});
```

### Get Tutor Help
```javascript
await fetch('/demo/get-tutor-help/', {
    method: 'POST',
    body: JSON.stringify({
        question_latex: "\\frac{1}{4} + \\frac{2}{4}",
        question_text: "What is 1/4 + 2/4?"
    })
});
```

## 🧪 Manual Testing

1. Generate worksheet
2. Enter correct answer → see green ✅
3. Enter wrong answer → see red ❌
4. Click "Get Help" → see AI response
5. Click "Show Solution" → see steps
6. Complete worksheet → see progress
7. Visit /progress/ → see stats
8. Check admin panel → see data

## 📚 Documentation

- `PHASE1_SETUP.md` - Setup guide
- `FRACTIONS_DEMO_README.md` - Full docs
- `PHASE1_COMPLETE.md` - Summary
- `QUICK_REFERENCE.md` - This file

## 🎮 Demo Flow

```
User → /demo/ → Select options → Generate (10s)
  → /demo/worksheet/1/ → Solve Q1 → Check answer
  → Get feedback → Next question → ... → Finish
  → /demo/progress/ → See stats
```

## ✅ Success Checklist

- [ ] Server starts: `python manage.py runserver`
- [ ] Can access: http://localhost:8000/demo/
- [ ] Can generate worksheet (wait 10-15s)
- [ ] Can submit answer
- [ ] Points update in HUD
- [ ] AI tutor works
- [ ] Progress page shows stats
- [ ] Admin panel accessible

## 🚢 Deploy to Production

1. Set environment:
```env
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
DATABASE_URL=postgresql://...
```

2. Collect static:
```bash
python manage.py collectstatic
```

3. Use Gunicorn:
```bash
gunicorn config.wsgi:application
```

4. Set up PostgreSQL
5. Configure reverse proxy (Nginx)
6. Enable HTTPS

---

**Need help?** Check the full documentation files!
