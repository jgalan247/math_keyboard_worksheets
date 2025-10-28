# Backend Integration Guide

This guide explains how to integrate your existing Math Arcade frontend with the new Django REST API backend.

## Overview

You now have:
- ✅ **Django REST API** backend with authentication, subscriptions, AI features
- ✅ **Your existing static frontend** (worksheet player, MathLive, KaTeX)
- ✅ **API Client** (`js/api-client.js`) to connect them

## Quick Start (1-Week Timeline)

### Day 1-2: Backend Setup
```bash
cd backend
./setup.sh
# Follow prompts to configure .env
python manage.py runserver
```

Visit `http://localhost:8000/api/docs/` to test API

### Day 3-4: Frontend Integration
1. Add API client to your HTML files
2. Implement login/register
3. Connect worksheet submission to API
4. Add subscription UI

### Day 5-6: AI Features
1. Add "Generate Worksheet" button
2. Add "Get Help" tutoring feature
3. Add AI feedback for Premium users

### Day 7: Testing & Deployment
1. Test all subscription tiers
2. Test payment flow
3. Deploy to DigitalOcean

## Step-by-Step Integration

### 1. Add API Client to Your HTML Files

Update `index.html`, `arcade.html`, `worksheet.html`:

```html
<!-- Add before closing </body> tag -->
<script src="js/api-client.js"></script>
```

### 2. Create Login/Register Modal

Add to your HTML (e.g., `index.html`):

```html
<!-- Login Modal -->
<div id="auth-modal" class="modal hidden">
    <div class="modal-content">
        <h2 id="auth-title">Login to Math Arcade</h2>

        <!-- Login Form -->
        <form id="login-form">
            <input type="text" id="login-username" placeholder="Username" required>
            <input type="password" id="login-password" placeholder="Password" required>
            <button type="submit" class="arcade-button">Login</button>
            <p>Don't have an account? <a href="#" id="show-register">Register</a></p>
        </form>

        <!-- Register Form -->
        <form id="register-form" class="hidden">
            <input type="text" id="reg-username" placeholder="Username" required>
            <input type="email" id="reg-email" placeholder="Email" required>
            <input type="text" id="reg-firstname" placeholder="First Name" required>
            <input type="text" id="reg-lastname" placeholder="Last Name" required>
            <input type="password" id="reg-password" placeholder="Password" required>
            <input type="password" id="reg-password-confirm" placeholder="Confirm Password" required>
            <button type="submit" class="arcade-button">Register</button>
            <p>Already have an account? <a href="#" id="show-login">Login</a></p>
        </form>
    </div>
</div>

<!-- User Info (shown when logged in) -->
<div id="user-info" class="auth-required hidden">
    <div class="user-stats">
        <span class="stat">⭐ Level: <span id="user-level">1</span></span>
        <span class="stat">🎯 Points: <span id="user-points">0</span></span>
        <span class="stat">💰 Coins: <span id="user-coins">0</span></span>
        <span class="stat">🔥 Streak: <span id="user-streak">0</span></span>
        <span id="subscription-tier" class="tier-badge">FREE</span>
    </div>
    <button id="logout-btn" class="arcade-button">Logout</button>
</div>

<!-- Login Button (shown when not logged in) -->
<button id="login-btn" class="arcade-button auth-hidden">Login</button>
```

### 3. Add Authentication JavaScript

Create `js/auth.js`:

```javascript
// Handle login
document.getElementById('login-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;

    try {
        const user = await mathArcadeAPI.login(username, password);
        console.log('Logged in:', user);

        // Hide modal
        document.getElementById('auth-modal').classList.add('hidden');

        // Reload page to update UI
        window.location.reload();
    } catch (error) {
        alert('Login failed: ' + error.message);
    }
});

// Handle register
document.getElementById('register-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const userData = {
        username: document.getElementById('reg-username').value,
        email: document.getElementById('reg-email').value,
        first_name: document.getElementById('reg-firstname').value,
        last_name: document.getElementById('reg-lastname').value,
        password: document.getElementById('reg-password').value,
        password_confirm: document.getElementById('reg-password-confirm').value
    };

    try {
        const user = await mathArcadeAPI.register(userData);
        console.log('Registered:', user);

        document.getElementById('auth-modal').classList.add('hidden');
        window.location.reload();
    } catch (error) {
        alert('Registration failed: ' + error.message);
    }
});

// Show/hide auth modal
document.getElementById('login-btn')?.addEventListener('click', () => {
    document.getElementById('auth-modal').classList.remove('hidden');
});

document.getElementById('logout-btn')?.addEventListener('click', () => {
    mathArcadeAPI.logout();
});

// Toggle between login/register forms
document.getElementById('show-register')?.addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('login-form').classList.add('hidden');
    document.getElementById('register-form').classList.remove('hidden');
    document.getElementById('auth-title').textContent = 'Register for Math Arcade';
});

document.getElementById('show-login')?.addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('register-form').classList.add('hidden');
    document.getElementById('login-form').classList.remove('hidden');
    document.getElementById('auth-title').textContent = 'Login to Math Arcade';
});
```

### 4. Update Worksheet Submission

In `worksheet-loader.js`, update the `checkAnswer()` function:

```javascript
async function checkAnswer(questionIndex) {
    // ... existing answer checking code ...

    // After determining if answer is correct, submit to backend
    if (mathArcadeAPI.isAuthenticated()) {
        try {
            const result = await mathArcadeAPI.submitAnswer({
                worksheet_id: currentWorksheet.id,
                question_index: questionIndex,
                student_answer: studentAnswer,
                student_answer_latex: latexAnswer,
                is_correct: isCorrect,
                time_spent: timeSpentSeconds
            });

            // Show points earned
            if (result.points_earned > 0) {
                showPointsEarned(result.points_earned);
            }

            // Check if leveled up
            if (result.leveled_up) {
                showLevelUpAnimation(result.level);
            }

            // Update user stats in UI
            document.getElementById('user-points').textContent = result.total_points;
            document.getElementById('user-level').textContent = result.level;

        } catch (error) {
            console.error('Failed to submit answer:', error);

            // Check if free tier limit reached
            if (error.message.includes('limit reached')) {
                showUpgradePrompt();
            }
        }
    }
}
```

### 5. Add AI Features

#### AI Tutoring Help Button

In `worksheet.html`, add help button to each question:

```html
<button class="help-btn auth-required tier-learning-required" onclick="getAIHelp(questionIndex)">
    🤖 Get Help
</button>
```

JavaScript:

```javascript
async function getAIHelp(questionIndex) {
    const question = currentWorksheet.questions[questionIndex];

    // Show loading
    showLoading('Getting AI help...');

    try {
        const response = await mathArcadeAPI.getTutoringHelp(
            question.prompt_latex,
            'Student needs help understanding this question'
        );

        // Display help in modal
        showHelpModal(response.help_text);

    } catch (error) {
        if (error.message.includes('requires Learning')) {
            showUpgradePrompt('learning');
        } else {
            alert('Failed to get help: ' + error.message);
        }
    } finally {
        hideLoading();
    }
}
```

#### AI Worksheet Generator

Add to arcade.html:

```html
<button class="arcade-button auth-required tier-learning-required" onclick="showWorksheetGenerator()">
    ✨ Generate Custom Worksheet (AI)
</button>

<!-- Worksheet Generator Modal -->
<div id="generator-modal" class="modal hidden">
    <div class="modal-content">
        <h2>Generate Custom Worksheet</h2>
        <form id="generator-form">
            <select id="gen-topic" required>
                <option value="Fractions">Fractions</option>
                <option value="Algebra">Algebra</option>
                <option value="Quadratics">Quadratics</option>
                <option value="Calculus">Calculus</option>
            </select>
            <input type="text" id="gen-subtopic" placeholder="Subtopic (e.g., Adding Fractions)" required>
            <select id="gen-difficulty">
                <option value="KS3">KS3</option>
                <option value="KS4 Foundation">KS4 Foundation</option>
                <option value="KS4 Higher">KS4 Higher</option>
            </select>
            <input type="number" id="gen-num-questions" min="1" max="20" value="5" required>
            <button type="submit" class="arcade-button">Generate Questions</button>
        </form>
    </div>
</div>
```

JavaScript:

```javascript
document.getElementById('generator-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    showLoading('Generating questions with AI...');

    try {
        const result = await mathArcadeAPI.generateWorksheet({
            topic: document.getElementById('gen-topic').value,
            subtopic: document.getElementById('gen-subtopic').value,
            difficulty: document.getElementById('gen-difficulty').value,
            num_questions: parseInt(document.getElementById('gen-num-questions').value),
            keyboard_type: 'fractions'
        });

        // Hide modal
        document.getElementById('generator-modal').classList.add('hidden');

        // Load generated worksheet
        loadGeneratedWorksheet(result.questions);

        alert(`Generated ${result.questions.length} questions!`);

    } catch (error) {
        alert('Failed to generate worksheet: ' + error.message);
    } finally {
        hideLoading();
    }
});
```

### 6. Add Subscription/Payment UI

Create `subscription.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Upgrade Your Math Arcade Experience</title>
    <link rel="stylesheet" href="css/styles.css">
    <link rel="stylesheet" href="css/arcade-theme.css">
</head>
<body>
    <div class="container">
        <h1 class="arcade-title">Upgrade to Premium</h1>

        <div id="subscription-plans" class="plans-grid">
            <!-- Plans loaded via JavaScript -->
        </div>
    </div>

    <script src="js/api-client.js"></script>
    <script>
        async function loadPlans() {
            const plans = await mathArcadeAPI.getSubscriptionPlans();
            const container = document.getElementById('subscription-plans');

            for (const [tier, plan] of Object.entries(plans)) {
                if (tier === 'free') continue;

                const card = document.createElement('div');
                card.className = 'plan-card';
                card.innerHTML = `
                    <h2>${plan.name}</h2>
                    <div class="price">£${plan.price}/month</div>
                    <ul>
                        ${plan.features.map(f => `<li>${f}</li>`).join('')}
                    </ul>
                    <button class="arcade-button" onclick="subscribe('${tier}')">
                        Subscribe Now
                    </button>
                `;
                container.appendChild(card);
            }
        }

        async function subscribe(tier) {
            try {
                const result = await mathArcadeAPI.createSubscription(tier);

                // Create form and submit to CityPay
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = result.payment_url;

                for (const [key, value] of Object.entries(result.payment_data)) {
                    const input = document.createElement('input');
                    input.type = 'hidden';
                    input.name = key;
                    input.value = value;
                    form.appendChild(input);
                }

                document.body.appendChild(form);
                form.submit();

            } catch (error) {
                alert('Failed to create subscription: ' + error.message);
            }
        }

        loadPlans();
    </script>
</body>
</html>
```

### 7. CSS for Auth UI

Add to `css/styles.css`:

```css
/* Modal Styles */
.modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
}

.modal.hidden {
    display: none;
}

.modal-content {
    background: white;
    padding: 30px;
    border-radius: 15px;
    max-width: 500px;
    width: 90%;
}

.modal-content form {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.modal-content input {
    padding: 12px;
    border: 2px solid #E5E7EB;
    border-radius: 8px;
    font-size: 1rem;
}

/* User Stats */
.user-stats {
    display: flex;
    gap: 20px;
    align-items: center;
    flex-wrap: wrap;
}

.stat {
    padding: 8px 16px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 20px;
    font-weight: bold;
}

.tier-badge {
    padding: 8px 16px;
    border-radius: 20px;
    font-weight: bold;
    font-size: 0.8rem;
}

.tier-free {
    background: #9CA3AF;
    color: white;
}

.tier-learning {
    background: #3B82F6;
    color: white;
}

.tier-premium {
    background: linear-gradient(135deg, #FFD700, #FFA500);
    color: white;
}
```

## Testing Checklist

### Authentication
- [ ] Register new user
- [ ] Login with credentials
- [ ] Token refresh works
- [ ] Logout clears session

### Free Tier
- [ ] 50 question limit enforced
- [ ] No AI features available
- [ ] Upgrade prompts shown

### Learning Tier (£9.99/month)
- [ ] Unlimited questions
- [ ] AI worksheet generator works
- [ ] AI tutoring help works
- [ ] 100 AI interaction limit enforced

### Premium Tier (£19.99/month)
- [ ] All Learning features
- [ ] AI feedback on incorrect answers
- [ ] Unlimited AI interactions
- [ ] Leaderboard access

### Payments
- [ ] CityPay hosted payment page loads
- [ ] Payment success redirects correctly
- [ ] Webhook activates subscription
- [ ] Subscription status updates

### Arcade Features
- [ ] Points awarded correctly
- [ ] Level up animations
- [ ] Coins added
- [ ] Streak tracking works
- [ ] Achievements unlock

## Production Deployment

### Backend (DigitalOcean)
```bash
# Push to GitHub
git add backend/
git commit -m "Add Django backend"
git push

# Create App on DigitalOcean
# - Connect GitHub repo
# - Set environment variables
# - Add PostgreSQL database
# - Deploy
```

### Environment Variables
Set in DigitalOcean:
```
DEBUG=False
SECRET_KEY=(generate strong key)
DATABASE_URL=(auto-configured)
OPENAI_API_KEY=sk-...
CITYPAY_MERCHANT_ID=...
CITYPAY_LICENSE_KEY=...
CITYPAY_API_KEY=...
CITYPAY_POSTBACK_URL=https://yourdomain.com/api/payments/citypay/webhook/
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com
```

### Frontend
1. Update `api-client.js` baseURL to production
2. Deploy static files to DigitalOcean Apps or CDN
3. Configure CORS on backend

## Troubleshooting

**"CORS error"**
- Add your frontend URL to `CORS_ALLOWED_ORIGINS` in settings

**"Unauthorized"**
- Check JWT token is being sent
- Verify token hasn't expired
- Try logout and login again

**"AI features not working"**
- Verify OpenAI API key
- Check API credits
- Review rate limits

**"Payment webhook not received"**
- Verify webhook URL is publicly accessible
- Check CityPay dashboard for webhook logs
- Review payment logs in Django admin

## Support

- Backend API Docs: `http://localhost:8000/api/docs/`
- Admin Panel: `http://localhost:8000/admin/`
- Logs: Check Django console output

## Next Steps

1. Complete frontend integration (auth, subscriptions)
2. Test all user flows
3. Set up production environment variables
4. Deploy backend to DigitalOcean
5. Deploy frontend
6. Configure CityPay webhook URL
7. Test end-to-end with real payments (in test mode)
8. Go live!
