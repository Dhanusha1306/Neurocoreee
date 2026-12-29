# 👨‍⚕️ Caregiver Dashboard - Complete Setup Guide

## What's New?

Your app now has a **Caregiver Portal** where caregivers can:
- ✅ Login with email & password
- ✅ See all individuals registered under them
- ✅ Track each person's activities in real-time:
  - Quiz scores
  - Videos watched (duration)
  - AI chat interactions
  - Any other tracked activity
- ✅ View registration dates for each individual

---

## Database Schema

### 1. **Caregiver Table**
```
- id (Primary Key)
- name (unique)
- email (unique) 
- password
- phone
- created_at
```

### 2. **Individual Table**
```
- id (Primary Key)
- name
- caregiver_id (Foreign Key → Caregiver)
- disorder_type (Dyslexia, ADHD, etc.)
- registered_at
```

### 3. **ActivityLog Table**
```
- id (Primary Key)
- individual_id (Foreign Key → Individual)
- activity_type (Quiz, Video, AI Chat, etc.)
- details (What they did)
- score (Quiz scores, optional)
- duration_minutes (For videos, optional)
- timestamp
```

---

## How to Use

### Step 1: Initialize Demo Data
```bash
python init_demo_data.py
```

This creates:
- **Caregiver**: John Doe (caregiver@neurocore.com / password123)
- **Individuals**: Rithika (Dyslexia), Arjun (ADHD)
- **Sample Activities**: Quiz scores, videos watched, etc.

### Step 2: Access Caregiver Portal
1. Go to `http://localhost:5000/caregiver_login`
2. Login with:
   - Email: `caregiver@neurocore.com`
   - Password: `password123`
3. See dashboard with all registered individuals and their activities

---

## New Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/caregiver_login` | GET/POST | Caregiver login page |
| `/caregiver_dashboard` | GET | Dashboard showing all individuals & activities |
| `/log_activity` | POST | Log new activity (from frontend) |

---

## How to Log Activities from Frontend

From any page where a student completes an activity, call:

```javascript
// Example: After quiz completion
fetch('/log_activity', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        individual_id: 1,  // Get from session or database
        activity_type: 'Quiz',
        details: 'Dyslexia Quiz - Score: 85%',
        score: 85
    })
});

// Example: After watching video
fetch('/log_activity', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        individual_id: 1,
        activity_type: 'Video',
        details: 'Watched: Learning Techniques Video',
        duration_minutes: 15
    })
});
```

---

## File Changes

### Modified Files:
- `app.py` - Added Caregiver, Individual, updated ActivityLog models + new routes

### New Files:
- `templates/caregiver_login.html` - Login page
- `templates/caregiver_dashboard.html` - Dashboard with activity tracking
- `init_demo_data.py` - Demo data initialization script

---

## Features

✅ **Real-time Activity Tracking**: Every quiz score, video watched, and AI chat is logged
✅ **Individual Progress**: See what each person is learning and how much time they spend
✅ **Type Categorization**: Activities are categorized (Quiz, Video, AI Chat, etc.)
✅ **Timestamps**: Know exactly when each activity happened
✅ **Score Tracking**: Quiz scores are recorded and visible
✅ **Duration Tracking**: Video watch times are tracked

---

## Next Steps

1. Run `python init_demo_data.py` to set up demo data
2. Test the caregiver login
3. Update your individual registration to use the caregiver system
4. Add activity logging calls to your quiz/video pages
5. Track individual progress in real-time!

---

**Need Help?** Contact dev team for API integration details.
