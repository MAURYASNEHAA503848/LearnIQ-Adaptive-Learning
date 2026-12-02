LEARNIQ - AI-BASED ADAPTIVE LEARNING & SMART EXAMINATION WEBSITE
================================================================

WHAT IS INCLUDED
- Flask-based responsive website
- Student registration and login
- SQLite database (created automatically)
- Python, Computer Networks and DBMS question bank
- Adaptive MCQ test (8 questions per attempt)
- Difficulty adjustment based on the previous answer
- Result, learner level and weak difficulty detection
- Personalized five-day study plan
- Test history
- Admin panel to add/delete questions
- Fuzzy-style rule-based learner-level evaluation

REQUIREMENTS
- Windows 10/11
- Python 3.9 or newer
- Internet connection is optional for the app itself. Google Fonts are loaded online;
  the website still works with system fonts if offline.

HOW TO RUN ON WINDOWS
1. Extract the ZIP file.
2. Open the extracted folder.
3. Click the address bar in File Explorer, type cmd and press Enter.
4. Run these commands:

   py -m venv venv
   venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py

5. Open this address in Chrome:
   http://127.0.0.1:5000

If the "py" command does not work, try "python" instead.

DEMO ADMIN LOGIN
Email: admin@demo.com
Password: admin123

STUDENT LOGIN
Create a new account using Register.

HOW TO DEMONSTRATE
1. Register a student account.
2. Login and open "Take Test".
3. Select Python / Computer Networks / Database Management.
4. Answer 8 MCQs. Correct answers move difficulty upward; incorrect answers move it downward.
5. Show the result page, learner level and weak area.
6. Open the personalized study plan.
7. Open History to show saved results.
8. Logout and login as admin to add or delete questions.

COMPUTATIONAL INTELLIGENCE CONCEPTS FOR VIVA
1. Adaptive algorithm:
   - Starts with Easy difficulty.
   - Correct answer: Easy -> Medium -> Hard.
   - Incorrect answer: Hard -> Medium -> Easy.
   - This personalizes the question path for each learner.

2. Fuzzy-style inference:
   - Score percentage is interpreted through performance bands.
   - Below 55% = Beginner.
   - 55% to below 80% = Intermediate.
   - 80% or above = Advanced.
   - The result is used to provide learning advice.

3. Personalized optimization:
   - The study-plan module prioritizes the weak area detected in the latest test.
   - This demo uses a rule-based planner, not a trained genetic algorithm.

IMPORTANT
This is a working academic prototype with a seeded question bank. It does not call a paid AI API.
The adaptive assessment and rule-based intelligence run locally in Python.
Change app.secret_key before any real deployment. For public deployment, use a production
server, stronger security settings, CSRF protection, and a managed database.


PUBLIC DEPLOYMENT (PHONE + LAPTOP FROM ANY NETWORK)
==================================================
This project includes Render deployment files: Procfile and render.yaml.

1. Create/sign in to GitHub and create a NEW repository.
2. Upload the CONTENTS of this project folder (app.py, templates/, static/, requirements.txt, Procfile, render.yaml).
   Do not upload the local venv folder or learning.db.
3. Sign in to https://render.com using GitHub.
4. In Render choose New -> Blueprint, select your GitHub repository, and apply the blueprint.
   Alternatively choose New -> Web Service and set:
   Build command: pip install -r requirements.txt
   Start command: gunicorn app:app
5. Wait for deployment. Render provides a public https://...onrender.com URL.
6. Open that same URL on laptop and phone. No same-Wi-Fi requirement.

IMPORTANT: The free Render service may sleep after 15 minutes idle and take about a minute to wake.
The included SQLite database is suitable for a short classroom demo but may reset when the service restarts/redeploys.
For long-term use, use a persistent database. Never publish real student personal data in this demo.
