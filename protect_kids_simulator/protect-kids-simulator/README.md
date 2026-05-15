# 🛡️ Protect Kids Simulator
## AI-Powered Cyber Safety Game for Children

**NCAI Internship Project 2026**
**Team:** Uswa Fatima | Hooria | Tuba | Mahnoor
**Supervisor:** Sir Uzair

---

## 📁 Project Structure

```
protect-kids-simulator/
├── index.html                    ← 🏠 Landing Page (MAIN - open this first)
├── frontend/
│   ├── login.html                ← 🔐 Login Page (Student/Parent/Teacher)
│   ├── game.html                 ← 🎮 Student Game Dashboard
│   ├── simulation.html           ← 🎯 Live Simulation (AI-powered)
│   ├── leaderboard.html          ← 🏆 Class Leaderboard
│   ├── parent-dashboard.html     ← 👨‍👩‍👧 Parent Monitoring Dashboard
│   └── teacher-dashboard.html    ← 👩‍🏫 Teacher/Admin Dashboard
├── backend/
│   ├── app.py                    ← 🐍 Flask API (main server)
│   ├── database.py               ← 🗄️ SQLite database logic
│   └── ai_engine.py              ← 🤖 LangChain + Ollama AI engine
├── simulations/
│   ├── easy.json                 ← 📋 Easy phishing scenarios
│   ├── medium.json               ← 📋 Medium scenarios
│   └── hard.json                 ← 📋 Hard/expert scenarios
└── database/
    └── protect_kids.db           ← 🗄️ SQLite DB (auto-created on run)
```

---

## 🚀 How to Run

### Frontend Only (No Server Needed)
Just open `index.html` in any browser. All pages work as static HTML.

### Full Stack (With AI Backend)

**Step 1 – Install Python packages:**
```bash
pip install flask flask-cors langchain langchain-community
```

**Step 2 – Install Ollama (for local AI):**
```bash
# Download from https://ollama.ai
ollama pull llama3.2
```

**Step 3 – Run the server:**
```bash
cd backend
python app.py
```

**Step 4 – Open in browser:**
```
http://localhost:5000
```
Or just open `index.html` directly.

---

## 🔑 Login Credentials (Demo)

| Role | Username | Password |
|------|----------|----------|
| Student | student1 | pass123 |
| Parent | parent1 | pass123 |
| Teacher | teacher1 | pass123 |

*(Any username/password works in frontend demo mode)*

---

## 🎮 Pages Overview

| Page | Description |
|------|-------------|
| `index.html` | Beautiful landing page with features, stats, story |
| `login.html` | Role-based login (Student / Parent / Teacher) |
| `game.html` | Student dashboard with missions, XP, leaderboard |
| `simulation.html` | Interactive phishing scenario with AI explanation |
| `leaderboard.html` | Full class leaderboard with podium |
| `parent-dashboard.html` | Child progress monitoring, risk score, alerts |
| `teacher-dashboard.html` | Class analytics, student table, topic performance |

---

## 🤖 AI Features

- **Scenario Engine:** LangChain + Ollama generates adaptive phishing scenarios
- **AI Coach:** Explains why each answer is right/wrong in kid-friendly language
- **Risk Score:** Calculates child's cybersecurity awareness score
- **Fallback:** Pre-made templates used if AI is offline (works without internet)

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, JavaScript, Nunito + Orbitron fonts |
| Backend | Python Flask |
| Database | SQLite |
| AI Engine | LangChain + Ollama (llama3.2) |
| Deployment | Localhost / School LAN |

---

## 📊 Key Features

- ✅ 5 interactive phishing scenarios (easy → expert)
- ✅ 60-second countdown timer per scenario
- ✅ AI-generated educational explanations
- ✅ XP system with levels (Rookie → Scam Spotter → Cyber Hero)
- ✅ 6 collectible badges
- ✅ Parent dashboard with risk score + alerts
- ✅ Teacher dashboard with class analytics
- ✅ Leaderboard with podium
- ✅ Works offline (no internet needed)
- ✅ Shadow Hacker story mode

---

## 📅 Development Timeline

| Week | Tasks |
|------|-------|
| Week 1 | UI Design ✅, Login System ✅, Database Setup ✅ |
| Week 2 | Game Missions ✅, Simulations ✅, XP System ✅ |
| Week 3 | AI Integration ✅, Parent Dashboard ✅ |
| Week 4 | Testing, Bug Fixing, Final Documentation |

---

*© 2026 Protect Kids Simulator – NCAI Internship Project*
*Making Kids Safe Online, One Mission at a Time 🛡️*
