# 🚀 Getting Started with Math Arcade Phase 1

## Welcome!

You now have a **complete fractions learning demo** built with AI and arcade theming. Here's how to get it running in **3 simple steps**.

---

## Quick Start (30 seconds)

### Step 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Setup Database
```bash
python manage.py migrate
```

### Step 3: Start Server
```bash
python manage.py runserver
```

**Done!** Visit: **http://localhost:8000/demo/**

---

## What You'll See

### Homepage (`/demo/`)
- 🎯 Choose fractions topic
- ⚡ Select difficulty level
- 📝 Pick number of questions
- 🚀 Generate AI worksheet button

### Worksheet Solver (`/demo/worksheet/1/`)
- ❓ Questions displayed one at a time
- ⌨️ MathLive keyboard for fraction input
- ✅ Check answer button
- 🎓 AI tutor help button
- 📖 Step-by-step solutions
- 🎮 Real-time HUD with points/level/coins

### Progress Page (`/demo/progress/`)
- ⭐ Total points earned
- 🏆 Current level
- 🪙 Coins collected
- 📊 Accuracy statistics
- 📝 Recent answer history

---

## First Test Run

### 1. Generate Your First Worksheet

1. Open http://localhost:8000/demo/
2. Select:
   - **Topic:** "Fractions - Same Denominator"
   - **Difficulty:** "Easy"
   - **Questions:** "5 Questions"
3. Click **"🚀 GENERATE WORKSHEET"**
4. Wait 10-15 seconds (AI is thinking!)

### 2. Solve a Question

1. See the question displayed in math notation
2. Click **"⌨️ Keyboard"** to show MathLive keyboard
3. Click the fraction button: `a/b`
4. Enter numerator (top number)
5. Press Tab to move to denominator
6. Enter denominator (bottom number)
7. Click **"✅ CHECK ANSWER"**

### 3. Get Help if Stuck

1. Click **"🎓 GET HELP"** button
2. See AI tutor explanation
3. Read the pizza slice visual
4. Get hints for next steps

### 4. View Your Progress

1. Complete the worksheet
2. Click **"📊 PROGRESS"** in navigation
3. See your:
   - Total points
   - Current level
   - Accuracy percentage
   - Recent answers

---

## Environment Setup (Optional but Recommended)

Create `.env` file in project root:

```env
# Required for AI features
OPENAI_API_KEY=sk-your-openai-api-key-here

# Django configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

**Get OpenAI API Key:**
1. Visit https://platform.openai.com/
2. Sign up or log in
3. Click "API Keys" in sidebar
4. Click "Create new secret key"
5. Copy the key (starts with `sk-`)
6. Paste into `.env` file

**Without API key:** The demo won't work as it needs GPT-4 to generate questions.

---

## Admin Panel (Optional)

View all demo data:

### 1. Create Admin Account
```bash
python manage.py createsuperuser
```

### 2. Login
Visit: http://localhost:8000/admin/

### 3. Explore
- **Demo students** - See all students and their progress
- **Fractions worksheets** - View generated worksheets
- **Demo student answers** - Track all answers

---

## Understanding the Files

### Where is everything?

```
backend/
├── apps/fractions_demo/          ← The demo app
│   ├── models.py                 ← Database (Students, Worksheets, Answers)
│   ├── views.py                  ← Logic (Generate, Check, Help)
│   └── admin.py                  ← Admin panel
│
├── templates/fractions_demo/     ← What you see
│   ├── base.html                 ← Arcade theme & CSS
│   ├── index.html                ← Homepage
│   ├── worksheet.html            ← Solver
│   └── progress.html             ← Stats
│
├── config/
│   ├── settings/base.py          ← Django config
│   └── urls.py                   ← Routes (/demo/)
│
└── apps/ai_services/             ← Existing AI (reused)
    └── openai_service.py         ← GPT-4 calls
```

### Key Files to Know

| File | What You Can Change |
|------|---------------------|
| `models.py` | Topics, difficulty levels, question counts |
| `views.py` | Points values, validation logic |
| `base.html` | Colors, fonts, animations |
| `worksheet.html` | Keyboard layout, UI elements |

---

## How It Works

### The Flow

```
👤 Student visits /demo/
    ↓
📝 Selects topic, difficulty, # of questions
    ↓
🚀 Clicks "Generate Worksheet"
    ↓
🤖 Backend calls OpenAI GPT-4
    ↓
💭 AI generates 5 unique fraction problems with:
    • Question text & LaTeX
    • Correct answer
    • Step-by-step solution
    • Visual descriptions (pizza slices!)
    • 2-3 progressive hints
    ↓
💾 Saves to database (FractionsWorksheet)
    ↓
🔀 Redirects to /demo/worksheet/1/
    ↓
❓ Shows first question
    ↓
✏️ Student enters answer using MathLive
    ↓
✅ Clicks "Check Answer"
    ↓
🎯 Backend validates answer
    ↓
⭐ Correct? +points, update level
❌ Wrong? Show solution
    ↓
➡️ Next question...
    ↓
🏁 Finish → See progress stats
```

### Session Tracking

- Each browser gets a unique session ID
- DemoStudent record created automatically
- Progress saved to session
- No signup required!
- Same browser = same student
- New browser = new student

---

## Customization Quick Tips

### Change Colors

Edit `templates/fractions_demo/base.html`:

```css
:root {
    --arcade-blue: #3B82F6;      ← Change to your blue
    --arcade-purple: #8B5CF6;    ← Change to your purple
    --arcade-yellow: #FBBF24;    ← Change to your yellow
}
```

### Add More Topics

Edit `apps/fractions_demo/models.py`:

```python
TOPIC_CHOICES = [
    ('fractions_same_denom', 'Fractions - Same Denominator'),
    ('my_new_topic', 'My New Topic'),  ← Add here
]
```

### Adjust Points

Edit `apps/fractions_demo/views.py`:

```python
# In check_answer() function
points = question.get('points_value', 15)  ← Change default
```

### Change Level Formula

Edit `apps/fractions_demo/models.py`:

```python
# In DemoStudent.add_points()
new_level = (self.total_points // 50) + 1  ← Level up every 50 points
```

---

## Troubleshooting

### "ModuleNotFoundError"
```bash
cd backend
pip install -r requirements.txt
```

### "OpenAI API Error"
1. Check `.env` file exists in project root
2. Verify `OPENAI_API_KEY=sk-...` is correct
3. Test at https://platform.openai.com/

### "Template Not Found"
```bash
ls templates/fractions_demo/
# Should show: base.html, index.html, worksheet.html, progress.html
```

### "Database Error"
```bash
python manage.py makemigrations fractions_demo
python manage.py migrate
```

### Worksheet Generation Slow
- Normal! GPT-4 takes 10-15 seconds
- Consider GPT-3.5 for faster (but lower quality) results

---

## Next Steps

### Learn More
- 📖 Read `backend/PHASE1_SETUP.md` for detailed setup
- 📖 Read `backend/FRACTIONS_DEMO_README.md` for full docs
- 📖 Read `backend/QUICK_REFERENCE.md` for developer tips

### Try Different Things
- [ ] Generate worksheets with different topics
- [ ] Try all difficulty levels
- [ ] Use the AI tutor
- [ ] View worked solutions
- [ ] Track progress over multiple worksheets
- [ ] Check admin panel

### Customize
- [ ] Change colors to match your brand
- [ ] Modify points values
- [ ] Add new topics
- [ ] Adjust difficulty levels

### Deploy
- [ ] Set up production environment
- [ ] Get domain name
- [ ] Configure PostgreSQL
- [ ] Deploy to DigitalOcean/Heroku
- [ ] Share with users!

---

## Documentation Map

| File | Purpose | When to Read |
|------|---------|--------------|
| **GETTING_STARTED.md** (this) | Quick start guide | First time setup |
| **PHASE1_COMPLETE.md** | Overview & summary | Understand what was built |
| **PHASE1_SETUP.md** | Detailed setup | Installation issues |
| **FRACTIONS_DEMO_README.md** | Full technical docs | Development & customization |
| **QUICK_REFERENCE.md** | Cheat sheet | Quick lookups |
| **IMPLEMENTATION_SUMMARY.md** | Technical details | Architecture questions |

---

## Need Help?

### Check Logs
- **Django errors:** Terminal where `runserver` is running
- **JavaScript errors:** Browser console (F12)
- **AI errors:** OpenAI dashboard

### Common Questions

**Q: How long should worksheet generation take?**
A: 10-15 seconds is normal for GPT-4. It's thinking hard!

**Q: Can I use this without OpenAI?**
A: No, the AI features require GPT-4 API access.

**Q: How much does it cost?**
A: ~$0.15 per worksheet, ~$0.08 per tutor call. About $15/month for 100 worksheets.

**Q: Can students save their progress?**
A: Yes, via browser session. For permanent accounts, you'll need Phase 2 (user auth).

**Q: Does this work on mobile?**
A: Yes! Responsive design works on all devices.

**Q: Can I add more math topics?**
A: Yes! Edit the models and AI prompts. Phase 2 adds algebra, quadratics, etc.

---

## Success!

If you can:
- ✅ Visit http://localhost:8000/demo/
- ✅ Generate a worksheet
- ✅ Submit an answer
- ✅ See points update
- ✅ Use AI tutor
- ✅ View progress

**You're all set! 🎉**

---

## What's Next?

### Phase 2 Features
- User authentication (signup/login)
- Subscription tiers (Free/Learning/Premium)
- Payment processing
- More topics (Algebra, Calculus, etc.)
- Achievements system
- Leaderboards
- Parent/teacher dashboards

### Your Feedback
- Test with real students
- Gather feedback
- Iterate on UI/UX
- Monitor costs
- Plan next features

---

**Happy teaching! 🎮📚🍕**

Built with ❤️ using Django, OpenAI GPT-4, MathLive, and KaTeX
