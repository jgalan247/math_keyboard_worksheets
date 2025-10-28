/**
 * Math Arcade API Client
 * Handles communication with Django REST API backend
 */

class MathArcadeAPI {
    constructor() {
        this.baseURL = 'http://localhost:8000/api';  // Change for production
        this.accessToken = localStorage.getItem('access_token');
        this.refreshToken = localStorage.getItem('refresh_token');
    }

    /**
     * Get authorization headers
     */
    getHeaders(includeAuth = true) {
        const headers = {
            'Content-Type': 'application/json'
        };

        if (includeAuth && this.accessToken) {
            headers['Authorization'] = `Bearer ${this.accessToken}`;
        }

        return headers;
    }

    /**
     * Make API request with automatic token refresh
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            ...options,
            headers: this.getHeaders(options.auth !== false)
        };

        try {
            let response = await fetch(url, config);

            // If token expired, try to refresh
            if (response.status === 401 && this.refreshToken) {
                const refreshed = await this.refreshAccessToken();
                if (refreshed) {
                    config.headers = this.getHeaders();
                    response = await fetch(url, config);
                }
            }

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || error.detail || 'API request failed');
            }

            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    /**
     * Refresh access token
     */
    async refreshAccessToken() {
        try {
            const response = await fetch(`${this.baseURL}/auth/token/refresh/`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({refresh: this.refreshToken})
            });

            if (response.ok) {
                const data = await response.json();
                this.accessToken = data.access;
                localStorage.setItem('access_token', data.access);
                return true;
            }

            // Refresh failed, logout user
            this.logout();
            return false;
        } catch (error) {
            console.error('Token refresh failed:', error);
            this.logout();
            return false;
        }
    }

    // ===== AUTHENTICATION =====

    async register(userData) {
        const data = await this.request('/auth/register/', {
            method: 'POST',
            auth: false,
            body: JSON.stringify(userData)
        });

        this.accessToken = data.tokens.access;
        this.refreshToken = data.tokens.refresh;
        localStorage.setItem('access_token', data.tokens.access);
        localStorage.setItem('refresh_token', data.tokens.refresh);

        return data.user;
    }

    async login(username, password) {
        const data = await this.request('/auth/login/', {
            method: 'POST',
            auth: false,
            body: JSON.stringify({username, password})
        });

        this.accessToken = data.tokens.access;
        this.refreshToken = data.tokens.refresh;
        localStorage.setItem('access_token', data.tokens.access);
        localStorage.setItem('refresh_token', data.tokens.refresh);

        return data.user;
    }

    logout() {
        this.accessToken = null;
        this.refreshToken = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/index.html';
    }

    isAuthenticated() {
        return !!this.accessToken;
    }

    async getProfile() {
        return await this.request('/auth/profile/');
    }

    async getProgress() {
        return await this.request('/auth/progress/');
    }

    async getSubscriptionPlans() {
        return await this.request('/auth/subscription-plans/', {auth: false});
    }

    // ===== PAYMENTS =====

    async createSubscription(tier) {
        return await this.request('/payments/create-subscription/', {
            method: 'POST',
            body: JSON.stringify({tier})
        });
    }

    async cancelSubscription() {
        return await this.request('/payments/cancel-subscription/', {
            method: 'POST'
        });
    }

    async getSubscriptionStatus() {
        return await this.request('/payments/subscription-status/');
    }

    // ===== QUESTIONS =====

    async submitAnswer(answerData) {
        return await this.request('/questions/submit-answer/', {
            method: 'POST',
            body: JSON.stringify(answerData)
        });
    }

    async getUserStats() {
        return await this.request('/questions/stats/');
    }

    // ===== AI SERVICES =====

    async generateWorksheet(worksheetData) {
        return await this.request('/ai/generate-worksheet/', {
            method: 'POST',
            body: JSON.stringify(worksheetData)
        });
    }

    async getTutoringHelp(question, context = '') {
        return await this.request('/ai/tutoring-help/', {
            method: 'POST',
            body: JSON.stringify({question, context})
        });
    }

    async getAnswerFeedback(feedbackData) {
        return await this.request('/ai/answer-feedback/', {
            method: 'POST',
            body: JSON.stringify(feedbackData)
        });
    }

    async getMyWorksheets() {
        return await this.request('/ai/my-worksheets/');
    }

    async getWorksheetDetail(worksheetId) {
        return await this.request(`/ai/worksheet/${worksheetId}/`);
    }

    // ===== ACHIEVEMENTS =====

    async getAchievements() {
        return await this.request('/auth/achievements/');
    }

    async getMyAchievements() {
        return await this.request('/auth/my-achievements/');
    }

    async checkAchievements() {
        return await this.request('/auth/check-achievements/', {
            method: 'POST'
        });
    }
}

// Create global API client instance
window.mathArcadeAPI = new MathArcadeAPI();

// Show/hide UI elements based on auth status
function updateAuthUI() {
    const isLoggedIn = mathArcadeAPI.isAuthenticated();

    document.querySelectorAll('.auth-required').forEach(el => {
        el.style.display = isLoggedIn ? 'block' : 'none';
    });

    document.querySelectorAll('.auth-hidden').forEach(el => {
        el.style.display = isLoggedIn ? 'none' : 'block';
    });

    if (isLoggedIn) {
        loadUserProgress();
    }
}

// Load and display user progress
async function loadUserProgress() {
    try {
        const progress = await mathArcadeAPI.getProgress();

        // Update UI elements
        document.getElementById('user-points')?.textContent = progress.total_points;
        document.getElementById('user-level')?.textContent = progress.level;
        document.getElementById('user-coins')?.textContent = progress.coins;
        document.getElementById('user-streak')?.textContent = progress.streak_days;

        // Update subscription badge
        const tierBadge = document.getElementById('subscription-tier');
        if (tierBadge) {
            tierBadge.textContent = progress.subscription_tier.toUpperCase();
            tierBadge.className = `tier-badge tier-${progress.subscription_tier}`;
        }
    } catch (error) {
        console.error('Failed to load user progress:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    updateAuthUI();
});
