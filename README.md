# Translance Agents

AI agents for finding and completing translation jobs on platforms like Upwork and Fiverr.

## Architecture

```
┌─────────────────────────────────────────┐
│           TRANSLANCE AGENTS               │
├─────────────────────────────────────────┤
│                                          │
│  ┌──────────┐    ┌──────────┐          │
│  │ CRAWLER │───▶│  JOB DB  │          │
│  │  AGENT  │    │          │          │
│  └──────────┘    └────┬─────┘          │
│                        │                │
│                        ▼                │
│  ┌──────────┐    ┌──────────┐          │
│  │TRANSLATOR│◀───│   AI     │          │
│  │  AGENT   │    │  ENGINE  │          │
│  └────┬─────┘    └──────────┘          │
│       │                                  │
│       ▼                                  │
│  ┌─────────────────────────────────┐    │
│  │      PAYMENT & DELIVERY         │    │
│  └─────────────────────────────────┘    │
│                                          │
└─────────────────────────────────────────┘
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run the System
```bash
python main.py
```

## Components

### 1. Crawler Agent
Finds translation jobs on:
- Upwork
- Fiverr
- Freelancer
- Direct client websites

### 2. Translator Agent
Uses AI to translate content between languages.

### 3. Payment Agent
Handles billing via Stripe.

## Environment Variables

```
GROQ_API_KEY=your_groq_api_key
STRIPE_SECRET_KEY=your_stripe_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

## License

MIT
