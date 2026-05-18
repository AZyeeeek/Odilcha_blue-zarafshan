# 🌿 Telegram Eco Quiz Bot

A simple Telegram bot for daily eco-themed quiz questions.  
Admin posts questions, users answer once per day, admin marks answers True/False, users earn points.

---

## 📁 Project Structure

```
eco_quiz_bot/
├── bot.py           # All bot logic & handlers
├── database.py      # SQLite access layer
├── config.py        # Loads .env variables
├── requirements.txt
├── .env.example     # Copy → .env and fill in
└── README.md
```

---

## ⚡ Quick Start

### 1 — Create your bot
1. Message **@BotFather** on Telegram → `/newbot`
2. Copy the token you receive.

### 2 — Find your Telegram user_id
Message **@userinfobot** → it replies with your numeric user_id.

### 3 — Configure
```bash
cp .env.example .env
# Edit .env with your BOT_TOKEN and ADMIN_USER_ID
```

### 4 — Install & run
```bash
pip install -r requirements.txt
python bot.py
```

---

## 🎮 How to Use

### Admin workflow
| Action | How |
|--------|-----|
| Start a new day + set question | Button **📅 New Day / New Question** → type question, OR `/newday Your question here` |
| Review pending answers | Button **📋 Pending Answers** → press ✅ TRUE or ❌ FALSE on each |
| See today's stats | Button **📈 Day Stats** |

### User workflow
1. `/start` — opens the bot
2. Tap **📝 Answer Today's Question** — see the question
3. Type your answer and send it
4. Wait for the admin's verdict (you'll get a notification)
5. Check **📊 My Score** or **🏆 Leaderboard** anytime

---

## 🔑 Key Rules

| Rule | Detail |
|------|--------|
| One answer per day | Each user can only submit one answer per day number |
| Admin identity | Verified by `ADMIN_USER_ID` in `.env` — never changes |
| Day system | Manual — admin triggers `/newday` or uses the panel button |
| Scoring | ✅ TRUE = +1 point · ❌ FALSE = 0 points |

---

## 🛠 Commands Reference

| Command | Who | Description |
|---------|-----|-------------|
| `/start` | Everyone | Open/restart the bot |
| `/score` | Everyone | Check your score |
| `/leaderboard` | Everyone | Top 10 users |
| `/newday <question>` | Admin | Start next day with this question |
| `/cancel` | Anyone in a flow | Cancel current action |

---

## 🗄 Database

SQLite file (`eco_quiz.db` by default).  
Three tables: `state`, `users`, `answers`.  
No external database needed — everything is local.

---

## 📦 Dependencies

- `python-telegram-bot` v21 (async, PTB)
- `python-dotenv`
- Python 3.10+
