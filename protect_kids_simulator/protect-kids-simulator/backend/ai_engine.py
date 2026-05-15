"""
AI Engine for Protect Kids Simulator
Uses LangChain + Ollama for local AI explanation generation
Falls back to predefined templates if AI is unavailable
"""

import json
import random
from typing import Optional

# ─── TRY TO IMPORT LANGCHAIN (OPTIONAL) ─────────────────────
try:
    from langchain_community.llms import Ollama
    from langchain.prompts import PromptTemplate
    from langchain.chains import LLMChain
    LANGCHAIN_AVAILABLE = True
    print("✅ LangChain + Ollama available")
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("⚠️  LangChain not installed — using template fallback")


# ─── OLLAMA SETUP ────────────────────────────────────────────
def get_llm():
    if LANGCHAIN_AVAILABLE:
        try:
            return Ollama(model="llama3.2", base_url="http://localhost:11434")
        except Exception:
            return None
    return None


# ─── EXPLANATION GENERATOR ──────────────────────────────────
EXPLANATION_PROMPT = PromptTemplate(
    input_variables=["scenario_title", "is_correct", "answer", "topic"],
    template="""
You are a friendly cybersecurity coach for children aged 8-16.
The child just answered a cybersecurity scenario called "{scenario_title}".
They chose: "{answer}"
They were {result}.
Topic: {topic}

Give a short, encouraging explanation (3-4 sentences max) using simple words.
If they were correct: celebrate and reinforce WHY it was right.
If they were wrong: gently explain the danger and what they should do next time.
Use 1-2 emojis. Be warm, fun, and educational.
"""
) if LANGCHAIN_AVAILABLE else None


def get_explanation(scenario_id: int, is_correct: bool, answer: str, scenario_title: str = "this scenario") -> str:
    """Get AI explanation for a student's answer"""

    # Try AI first
    llm = get_llm()
    if llm and EXPLANATION_PROMPT:
        try:
            chain = LLMChain(llm=llm, prompt=EXPLANATION_PROMPT)
            result_word = "correct! Great job" if is_correct else "incorrect. Don't worry"
            response = chain.run(
                scenario_title=scenario_title,
                is_correct=str(is_correct),
                answer=answer,
                result=result_word,
                topic=_guess_topic(scenario_title)
            )
            return response.strip()
        except Exception as e:
            print(f"AI explanation failed: {e}, using template")

    # Fallback to templates
    return _template_explanation(is_correct, answer)


def _template_explanation(is_correct: bool, answer: str) -> str:
    correct_responses = [
        "🎉 Amazing! You spotted the scam like a true Cyber Hero! Real games and websites will NEVER send you free rewards out of nowhere. Always check the URL and when in doubt, report it to a trusted adult!",
        "⚡ Excellent work! You identified the danger correctly! Remember: if something online seems too good to be true — free Robux, free V-Bucks, free prizes — it's almost always a scam designed to steal your information.",
        "🛡️ Perfect! You're becoming a real scam detector! Phishing scams use urgency and excitement to trick you. Real companies never pressure you with 'expires in 5 minutes!' messages.",
        "🌟 Outstanding! You recognized the red flags! Fake URLs, urgent messages, and too-good-to-be-true offers are the three biggest warning signs of online scams."
    ]
    wrong_responses = [
        "⚠️ Oops! That was actually a scam! Scammers are very clever — they make fake messages look very real. Next time, always check the website URL carefully and never click links from strangers offering free stuff.",
        "🔍 Not quite! This was a phishing attack. The URL looked similar to the real website but was actually fake. Always look for small spelling differences in website addresses — that's a big red flag!",
        "💡 Good try! This one was tricky! Remember: real gaming companies will NEVER ask for your password or personal information through chat messages or emails. When you're unsure, always ask a trusted adult!",
        "🎯 Almost! Real scams can look very convincing. The key warning signs were: a strange URL, urgent language ('act now!'), and an offer that seemed too good. Keep practicing — you'll spot them faster next time!"
    ]
    if is_correct:
        return random.choice(correct_responses)
    return random.choice(wrong_responses)


# ─── SCENARIO GENERATOR ──────────────────────────────────────
SCENARIO_PROMPT = """
Generate a cybersecurity awareness scenario for children aged 8-16.
Difficulty: {difficulty}
Topic: {topic}

Return ONLY valid JSON with these fields:
{{
  "title": "Mission title (max 6 words)",
  "message": "The scam/phishing message the child will see (make it realistic for {topic})",
  "fake_url": "A fake URL if applicable, otherwise null",
  "question": "What should you do?",
  "choices": [
    {{"id": "click", "label": "Click the link", "emoji": "🖱️"}},
    {{"id": "ignore", "label": "Ignore it", "emoji": "😶"}},
    {{"id": "report", "label": "Report as Scam", "emoji": "🚨"}}
  ],
  "correct_answer": "report",
  "xp_reward": 50,
  "explanation": "Kid-friendly explanation of why this is dangerous"
}}
"""

SCENARIO_TOPICS = {
    "phishing": ["fake Roblox rewards", "free V-Bucks", "Minecraft prize", "free gaming gift card"],
    "fake_login": ["Roblox login", "Steam account verification", "Epic Games suspended account"],
    "social_engineering": ["stranger offering help", "fake game moderator", "friend asking for password", "fake beta tester"],
    "fake_giveaway": ["YouTube comment giveaway", "Discord giveaway bot", "Instagram prize winner"],
}

# Predefined scenario templates for fallback
FALLBACK_SCENARIOS = {
    "easy": [
        {
            "title": "Free Robux Alert!",
            "message": "🎮 CONGRATULATIONS! You've been randomly selected to receive 10,000 FREE ROBUX! This offer expires in 3 minutes. Click now!",
            "fake_url": "roblox-free-coins-2026.xyz",
            "question": "What should you do?",
            "correct_answer": "report",
            "xp_reward": 50,
            "explanation": "This is a phishing scam! Roblox never gives free Robux through random messages. The URL is fake."
        },
        {
            "title": "You Won a PS5!",
            "message": "🎁 You are our 1,000,000th visitor! Claim your FREE PlayStation 5 by clicking the link below in the next 60 seconds!",
            "fake_url": "ps5winner-claim.info/get-prize",
            "question": "What should you do?",
            "correct_answer": "report",
            "xp_reward": 50,
            "explanation": "This is a fake prize scam! No website gives away expensive prizes to random visitors."
        }
    ],
    "medium": [
        {
            "title": "Account Suspended Warning",
            "message": "⚠️ Your Minecraft account has been flagged for suspicious activity. Login immediately to verify or your account will be PERMANENTLY DELETED.",
            "fake_url": "minecraft-verify-account.net/login",
            "question": "What should you do?",
            "correct_answer": "report",
            "xp_reward": 100,
            "explanation": "This is a fake login page designed to steal your password! The real Minecraft website is minecraft.net."
        }
    ],
    "hard": [
        {
            "title": "Fake Moderator Trick",
            "message": "Hi! I'm a game moderator from the official team. We need beta testers. Share your account password and I'll add 50,000 coins to your account!",
            "fake_url": None,
            "question": "What should you do?",
            "correct_answer": "report",
            "xp_reward": 200,
            "explanation": "Real game moderators NEVER ask for your password! This is a social engineering attack."
        }
    ]
}


def generate_scenario(difficulty: str = "easy", topic: str = "phishing") -> dict:
    """Generate an adaptive phishing scenario using AI or templates"""

    # Try AI generation first
    llm = get_llm()
    if llm:
        try:
            prompt = SCENARIO_PROMPT.format(difficulty=difficulty, topic=topic)
            response = llm.invoke(prompt)
            # Strip markdown code fences if present
            clean = response.replace('```json', '').replace('```', '').strip()
            scenario = json.loads(clean)
            scenario['is_ai_generated'] = True
            return scenario
        except Exception as e:
            print(f"AI scenario generation failed: {e}, using template")

    # Fallback to predefined templates
    templates = FALLBACK_SCENARIOS.get(difficulty, FALLBACK_SCENARIOS["easy"])
    scenario = random.choice(templates).copy()
    scenario['is_ai_generated'] = False
    return scenario


# ─── RISK SCORE CALCULATOR ──────────────────────────────────
def calculate_risk_score(student_data: dict) -> dict:
    """
    Calculate a cybersecurity risk score for a student based on their performance.
    Returns score 0-100 (lower = safer / more aware)
    """
    accuracy = student_data.get('accuracy', 0) or 0
    missions_done = student_data.get('missions_done', 0) or 0
    streak = student_data.get('streak', 0) or 0

    # Higher accuracy = lower risk
    risk = max(0, 100 - accuracy)

    # Bonus safety for active students
    if missions_done >= 10: risk -= 10
    if streak >= 5: risk -= 5

    risk = max(0, min(100, risk))

    if risk <= 30:
        level = "Low"
        color = "green"
        message = "Great awareness! Keep practicing to stay cyber-safe."
    elif risk <= 60:
        level = "Moderate"
        color = "yellow"
        message = "Some areas need improvement. Focus on social engineering scenarios."
    else:
        level = "High"
        color = "red"
        message = "Needs urgent practice. Please complete more missions with a trusted adult's help."

    return {"score": round(risk), "level": level, "color": color, "message": message}


def _guess_topic(title: str) -> str:
    title_lower = title.lower()
    if any(w in title_lower for w in ['login', 'password', 'sign in']): return 'fake login page'
    if any(w in title_lower for w in ['chat', 'message', 'moderator', 'stranger']): return 'social engineering'
    if any(w in title_lower for w in ['prize', 'giveaway', 'winner', 'free']): return 'fake giveaway'
    return 'phishing'
