# Ikigai Career Discovery Platform — UI/UX Plan

## 1. Visual Identity & Color Palette
- **Primary (Deep Indigo):** `#3730A3` (Main buttons, brand header, active states)
- **Primary Hover:** `#312E81`
- **Secondary (Teal):** `#0D9488` (Progress indicators, secondary actions)
- **Accent (Warm Amber):** `#D97706` (Highlights, badges, callouts)
- **Background:** `#F8FAFC` (Soft off-white page background)
- **Surface / Cards:** `#FFFFFF` (Clean white cards with subtle border `#E2E8F0`)
- **Text Primary:** `#0F172A` (High-contrast dark slate)
- **Text Muted:** `#475569` (Descriptions, helper text)

### Ikigai Dimension Colors (For Charts & Badges)
1. **Interests (What you love):** `#EC4899` (Rose)
2. **Strengths (What you're good at):** `#3B82F6` (Blue)
3. **Values (What matters to you):** `#8B5CF6` (Violet)
4. **Opportunities (What the world needs / rewards):** `#10B981` (Emerald)
5. **Suggested Directions (Alignment):** `#F59E0B` (Amber)

## 2. Typography
- **Font Family:** `Inter`, system-ui, -apple-system, sans-serif
- **Headings:** Bold (700), tight line-height
- **Body:** Regular (400), 16px base size, comfortable line-height (1.6)

## 3. Core Pages (Sitemap)
1. `index.html` — Landing page (Hero, 5 Ikigai dimensions overview, How it works, CTA)
2. `register.html` & `login.html` — User registration and login forms
3. `assessment.html` — Interactive 5-dimension questionnaire (MCQs + descriptive inputs + progress bar)
4. `dashboard.html` — Personalized Ikigai profile, Chart.js visualizations, AI career recommendations, skills gap analysis, Download PDF button
5. `history.html` — Past assessment list and side-by-side comparison
6. `profile.html` — User profile details and account settings
7. `admin.html` — Admin management view for questions and career paths

## 4. UX Principles
- **Mobile-first responsive layout** (works cleanly on laptops, tablets, and phones).
- **One clear action per screen** to keep the assessment calm and focused.
- **Grounded transparency:** Always show *why* a career was recommended based on user answers.