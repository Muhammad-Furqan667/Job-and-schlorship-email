# 📬 Weather & News Daily Digest

An automated Python pipeline that fetches live weather and news data, renders a beautiful HTML email, and delivers it to your inbox daily via [Resend](https://resend.com).

## Features

- 🌤 Live weather data (temperature, humidity, wind, sunrise/sunset)
- 📰 Top news headlines by topic
- 💌 Beautiful HTML email via Resend API
- ⏰ Daily scheduler or send-on-demand
- 🔐 Secure API key management via `.env`

## Setup

### 1. Clone & install dependencies
```bash
git clone https://github.com/Muhammad-Furqan667/weather-news-digest.git
cd weather-news-digest
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

### 2. Get API Keys
- **OpenWeatherMap** → [openweathermap.org/api](https://openweathermap.org/api) (free)
- **NewsAPI** → [newsapi.org](https://newsapi.org) (free)
- **Resend** → [resend.com](https://resend.com) (free, 3000 emails/month)

### 3. Configure environment
```bash
cp .env.example .env
# Fill in your keys inside .env
```

### 4. Customize
Edit `config.py` to set your city, news topics, and schedule time.

## Usage

```bash
# Send digest immediately
python main.py --now

# Run scheduler (sends daily at configured time)
python main.py --schedule
```

## Project Structure

```
weather-news-digest/
├── src/
│   ├── weather.py      # OpenWeatherMap API
│   ├── news.py         # NewsAPI
│   ├── digest.py       # Combines data, renders HTML
│   └── emailer.py      # Sends via Resend
├── templates/
│   └── digest.html     # Jinja2 email template
├── main.py             # Entry point + scheduler
├── config.py           # Non-secret configuration
└── .env.example        # Environment variable template
```

## Tech Stack

Python · Requests · Jinja2 · Resend API · Schedule · python-dotenv
