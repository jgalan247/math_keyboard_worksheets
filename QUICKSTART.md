# Math Arcade Platform - Quick Start Guide

## 🚀 Get Running in 15 Minutes

### Prerequisites
- Python 3.10+ installed
- OpenAI API key (get from https://platform.openai.com/)
- CityPay merchant credentials
- Web browser

### Step 1: Clone & Setup Backend (5 minutes)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment (2 minutes)

Create `../.env` file with your credentials:

```bash
# Copy example
cp backend/.env.example .env

# Edit .env and add your keys
nano .env  # or use any text editor
```

**Required Keys:**
```env
OPENAI_API_KEY=sk-your-key-here
CITYPAY_MERCHANT_ID=your-merchant-id
CITYPAY_LICENSE_KEY=your-license-key
CITYPAY_API_KEY=your-api-key
SECRET_KEY=generate-random-string-here
```

### Step 3: Initialize Database (3 minutes)

```bash
cd backend

# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser
# Username: admin
# Email: admin@matharcade.com
# Password: (choose secure password)

# Load sample data (achievements)
python manage.py shell < load_achievements.py
```

### Step 4: Start Backend Server (1 minute)

```bash
python manage.py runserver
```

Backend running at: `http://localhost:8000`

### Step 5: Test Frontend Integration (4 minutes)

1. Open new terminal
2. Serve frontend:
   ```bash
   cd math-revision-platform
   python3 -m http.server 8080
   ```

3. Open browser: `http://localhost:8080`

4. Test:
   - Click "Login" → Register new account
   - Try a worksheet: `http://localhost:8080/worksheet.html?id=quadratic-equations-compute-demo`
   - Submit an answer → Check points are awarded

## 🎯 Key URLs

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000/api/
- **Admin Panel**: http://localhost:8000/admin/
- **API Docs**: http://localhost:8000/api/docs/

## 🧪 Test the AI Features

### Test Worksheet Generation (Learning Tier)

1. Login to admin: `http://localhost:8000/admin/`
2. Find your user → Edit
3. Change subscription_tier to "learning"
4. Save

5. Test API:
```bash
# Get access token (replace with your credentials)
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"youruser","password":"yourpass"}'

# Generate worksheet
curl -X POST http://localhost:8000/api/ai/generate-worksheet/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Fractions",
    "subtopic": "Adding Fractions",
    "difficulty": "KS3",
    "num_questions": 3,
    "keyboard_type": "fractions"
  }'
```

### Test AI Tutoring

```bash
curl -X POST http://localhost:8000/api/ai/tutoring-help/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is 2/5 + 3/4?",
    "context": "I dont know how to find common denominators"
  }'
```

### Test AI Feedback (Premium Tier)

1. Change user to "premium" tier in admin
2. Test:
```bash
curl -X POST http://localhost:8000/api/ai/answer-feedback/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is 2/5 + 3/4?",
    "correct_answer": "23/20",
    "student_answer": "5/9",
    "question_type": "fractions"
  }'
```

## 💳 Test Payments (CityPay)

### Sandbox Mode

1. Set CityPay sandbox credentials in `.env`
2. Create subscription:
```bash
curl -X POST http://localhost:8000/api/payments/create-subscription/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"tier":"learning"}'
```

3. You'll receive payment_url → Open in browser
4. Use CityPay test card numbers
5. After payment, check user subscription updated

## 📊 Admin Panel Features

Login: `http://localhost:8000/admin/`

**What you can manage:**
- ✅ Users and subscriptions
- ✅ Payment logs
- ✅ AI interaction history
- ✅ Generated worksheets
- ✅ Student attempts
- ✅ Achievements

## 🐛 Troubleshooting

### "ModuleNotFoundError"
```bash
# Ensure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### "OpenAI API Error"
- Check API key is valid
- Verify account has credits
- Check rate limits

### "CORS Error"
```python
# In backend/config/settings/development.py
CORS_ALLOW_ALL_ORIGINS = True  # For development only
```

### "CityPay Webhook Not Working"
- Use ngrok for local testing:
```bash
ngrok http 8000
# Update CITYPAY_POSTBACK_URL in .env with ngrok URL
```

## 📱 Next Steps

1. ✅ Backend running
2. ✅ Frontend integrated
3. ✅ API tested
4. 📖 Read `BACKEND_INTEGRATION.md` for full frontend integration
5. 🚀 Deploy to production (see `backend/README.md`)

## 🆘 Need Help?

- **API Docs**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/
- **Check Logs**: Backend terminal output
- **Test API**: Use Swagger UI or Postman

## 💡 Quick Reference

### Subscription Tiers

| Tier | Price | Features |
|------|-------|----------|
| Free | £0 | 50 questions/month |
| Learning | £9.99 | Unlimited questions, AI Generator, AI Tutoring, 100 AI/month |
| Premium | £19.99 | All Learning + AI Feedback, Unlimited AI |

### API Endpoints

```
# Auth
POST /api/auth/register/
POST /api/auth/login/
GET  /api/auth/profile/

# Payments
POST /api/payments/create-subscription/
POST /api/payments/citypay/webhook/

# AI
POST /api/ai/generate-worksheet/
POST /api/ai/tutoring-help/
POST /api/ai/answer-feedback/

# Questions
POST /api/questions/submit-answer/
GET  /api/questions/stats/
```

### Default Test Accounts

After setup, create test accounts for each tier:
1. Free user: Normal registration
2. Learning user: Register + upgrade via admin
3. Premium user: Register + upgrade via admin

---

**You're ready to start developing! 🎉**

Open `BACKEND_INTEGRATION.md` for detailed frontend integration steps.
