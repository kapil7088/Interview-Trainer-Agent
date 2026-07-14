# 🎯 AI Interview Trainer Agent

> An AI-powered interview preparation platform built with **Python Flask** and **IBM watsonx.ai** (Granite model).  
> Helps students and professionals ace HR and Technical interviews with real-time AI feedback, personalised questions, resume analysis, and detailed scorecards.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey.svg)](https://flask.palletsprojects.com)
[![IBM watsonx.ai](https://img.shields.io/badge/IBM-watsonx.ai-0f62fe.svg)](https://ibm.com/watsonx)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](https://getbootstrap.com)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤝 **HR Interview** | Behavioural, situational & culture-fit questions tailored to role |
| 💻 **Technical Interview** | Coding, algorithms, system design, and domain-specific questions |
| 📄 **Resume Upload & Analysis** | PDF resume parsed and analysed by IBM Granite AI |
| 🎯 **Personalised Questions** | Questions generated from your actual resume content |
| ⭐ **Answer Evaluation** | Every answer scored 1–10 with strengths/weaknesses |
| ⚡ **Real-time Feedback** | Coaching tips appear as you type your answer |
| 📊 **Interview Scorecard** | Full report: overall score, hire recommendation, competencies |
| 📈 **Strengths & Weaknesses** | Detailed breakdown of your performance |
| 📚 **Learning Recommendations** | Personalised books/courses for your weak areas |
| 🌙 **Dark Mode** | Full dark/light theme toggle |
| 📱 **Mobile Responsive** | Bootstrap 5 responsive design for all screen sizes |

---

## 🏗️ Project Structure

```
interview-trainer/
├── run.py                      # App entry point
├── Procfile                    # Heroku/Railway deployment
├── requirements.txt
├── .env.example
├── .gitignore
├── app/
│   ├── __init__.py             # Flask app factory
│   ├── watsonx_client.py       # IBM watsonx.ai SDK integration
│   ├── prompts.py              # All LLM prompt templates
│   ├── resume_parser.py        # PDF extraction utilities
│   ├── utils.py                # JSON parsing, helpers
│   └── routes/
│       ├── main.py             # Home, Dashboard, Scorecard pages
│       ├── interview.py        # HR & Technical interview API
│       ├── resume.py           # Resume upload & analysis API
│       └── api.py              # Health check & session info
└── app/templates/
    ├── base.html               # Master layout + dark mode
    ├── index.html              # Landing page
    ├── dashboard.html          # User dashboard
    ├── interview_hr.html       # HR interview UI
    ├── interview_technical.html# Technical interview UI
    ├── resume.html             # Resume upload UI
    └── scorecard.html          # Full scorecard page
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10 or higher
- IBM Cloud account with watsonx.ai access
- IBM Cloud API Key + Project ID

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-interview-trainer.git
cd ai-interview-trainer/interview-trainer
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
IBM_API_KEY=your_ibm_cloud_api_key_here
IBM_PROJECT_ID=your_watsonx_project_id_here
IBM_REGIONAL_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL_ID=ibm/granite-3-8b-instruct
FLASK_SECRET_KEY=your_secret_key_here
FLASK_DEBUG=True
```

### 5. Run the application
```bash
python run.py
```

Open your browser at **http://localhost:5000**

---

## 🔑 Getting IBM watsonx.ai Credentials

### Step 1: Create IBM Cloud Account
1. Go to [cloud.ibm.com](https://cloud.ibm.com)
2. Create a free account (Lite tier available)

### Step 2: Get API Key
1. Go to **Manage → Access (IAM) → API keys**
2. Click **Create an IBM Cloud API key**
3. Copy the key immediately (shown once)

### Step 3: Create watsonx.ai Project
1. Go to [dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
2. Create a new **Watson Studio** project
3. Go to **Manage → General** to find your **Project ID**

### Step 4: Choose Your Region
| Region | URL |
|---|---|
| US South (Dallas) | `https://us-south.ml.cloud.ibm.com` |
| EU (Frankfurt) | `https://eu-de.ml.cloud.ibm.com` |
| UK (London) | `https://eu-gb.ml.cloud.ibm.com` |
| AP (Tokyo) | `https://jp-tok.ml.cloud.ibm.com` |
| AU (Sydney) | `https://au-syd.ml.cloud.ibm.com` |

### Step 5: Available Models
```
ibm/granite-3-8b-instruct          # Recommended — fast, efficient
ibm/granite-13b-chat-v2            # Larger HR/chat
ibm/granite-3-2b-instruct          # Lightweight option
meta-llama/llama-3-70b-instruct    # High quality (if available)
mistralai/mixtral-8x7b-instruct-v01
```

---

## ☁️ Deployment

### Option 1: IBM Code Engine (Recommended)
```bash
# Install IBM CLI
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh

# Login
ibmcloud login --apikey YOUR_API_KEY

# Target region
ibmcloud target -r us-south -g Default

# Install Code Engine plugin
ibmcloud plugin install code-engine

# Create project
ibmcloud ce project create --name interview-trainer

# Deploy as container app
ibmcloud ce app create \
  --name interview-trainer \
  --image icr.io/codeengine/hello \
  --min-scale 0 \
  --max-scale 1 \
  --env IBM_API_KEY=YOUR_KEY \
  --env IBM_PROJECT_ID=YOUR_PROJECT_ID \
  --env IBM_REGIONAL_URL=https://us-south.ml.cloud.ibm.com \
  --env WATSONX_MODEL_ID=ibm/granite-3-8b-instruct \
  --env FLASK_SECRET_KEY=your_secret
```

### Option 2: Railway.app (Easiest)
1. Push code to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Add environment variables in Railway dashboard
4. Railway auto-detects Python and uses `Procfile`

### Option 3: Render.com
1. Push to GitHub
2. New Web Service → Connect repo
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn run:app --bind 0.0.0.0:$PORT`
5. Add environment variables in dashboard

### Option 4: Heroku
```bash
heroku create your-interview-trainer
heroku config:set IBM_API_KEY=your_key
heroku config:set IBM_PROJECT_ID=your_project_id
heroku config:set IBM_REGIONAL_URL=https://us-south.ml.cloud.ibm.com
heroku config:set WATSONX_MODEL_ID=ibm/granite-3-8b-instruct
heroku config:set FLASK_SECRET_KEY=your_secret
git push heroku main
```

### Option 5: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "run:app", "--bind", "0.0.0.0:5000", "--workers", "2"]
```

```bash
docker build -t interview-trainer .
docker run -p 5000:5000 \
  -e IBM_API_KEY=your_key \
  -e IBM_PROJECT_ID=your_project_id \
  -e IBM_REGIONAL_URL=https://us-south.ml.cloud.ibm.com \
  -e WATSONX_MODEL_ID=ibm/granite-3-8b-instruct \
  interview-trainer
```

---

## 📡 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Landing page |
| `/dashboard` | GET | User dashboard |
| `/scorecard` | GET | Full scorecard page |
| `/interview/hr` | GET | HR Interview page |
| `/interview/technical` | GET | Technical Interview page |
| `/interview/generate-questions` | POST | Generate AI questions |
| `/interview/evaluate-answer` | POST | Evaluate an answer |
| `/interview/realtime-feedback` | POST | Quick coaching feedback |
| `/interview/generate-scorecard` | POST | Full scorecard report |
| `/resume/` | GET | Resume upload page |
| `/resume/upload` | POST | Upload + analyse PDF resume |
| `/resume/clear` | POST | Clear session resume |
| `/api/health` | GET | Health check + config status |
| `/api/session-info` | GET | Current session state |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **AI** | IBM watsonx.ai — Granite 3 8B Instruct |
| **Backend** | Python 3.11, Flask 3.0, Flask-Session |
| **Frontend** | Bootstrap 5.3, Bootstrap Icons, Vanilla JS |
| **PDF Parsing** | pdfplumber (primary), PyPDF2 (fallback) |
| **Server** | Gunicorn (production), Flask dev server (local) |
| **Sessions** | Server-side filesystem sessions |

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit: `git commit -m 'Add amazing feature'`
4. Push: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [IBM watsonx.ai](https://ibm.com/watsonx) — AI backbone
- [IBM Granite Models](https://ibm.com/granite) — LLM inference
- [Bootstrap](https://getbootstrap.com) — UI framework
- [Flask](https://flask.palletsprojects.com) — Web framework

---

<div align="center">
  <strong>Built for student interview preparation · Powered by IBM watsonx.ai</strong>
</div>
