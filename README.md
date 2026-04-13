# AI-Based Intelligent Career Guidance System

An advanced, production-oriented web application built to provide students with personalized, AI-driven career recommendations and guidance. Specifically developed as an MCA academic project.

The system utilizes custom aptitude testing, skill gap analysis, real-world market data, and Large Language Models (LLMs) to construct step-by-step career roadmaps and answer student queries via a context-aware AI chatbot.

---

## 🚀 Key Features

- **Role-Based Access Control (RBAC):** Secure ecosystem with distinct interfaces for `Admin` and `Student` users.
- **Dynamic Aptitude Engine:** A robust, paginated assessment system using weighted category scoring across technical, logical, and verbal domains.
- **Smart AI Recommendations:** versioned, confidence-backed career path suggestions synthesized from aptitude scores and user profiles.
- **Market Data Enrichment:** Recommender metrics are cross-referenced with hardcoded market trends (demand score, average salary, growth rate).
- **AI Career Counselor (Chatbot):** Personalized chatbot using strict session management and prompt injection safeguards.
- **Comprehensive Admin Panel:** A holistic analytics dashboard tracking AI system health (token latency, failures/retries), system metrics, and supporting CSV/PDF data exports.

---

## 💻 Technology Stack

### Backend & Core
- **Python 3.14+**
- **Django 5.2** — Core web framework and ORM
- **PostgreSQL** — Relational database providing robust JSONField support for AI logic
- **Django REST Framework** — API and authentication views

### AI Integration
- **OpenAI Python SDK** — Interfaces with LLM providers (supports both OpenAI and Groq architectures)
- **JSON Schema / jsonschema** — Strict validation of structured LLM outputs

### Frontend
- **HTML5 / CSS3**
- **Bootstrap 5.3** — Responsive UI framework utilizing a custom glass-morphism aesthetic
- **Chart.js** — (Optional integration) Admin panel analytics visualization
- **Bootstrap Icons**

---

## 📂 Project Structure

The monolithic architecture is divided into decoupled, highly cohesive Django apps:

```text
MCA/
├── accounts/          # CustomUser models, authentication, and RBAC routing
├── admin_panel/       # Analytics dashboard, system telemetry, and export mechanisms
├── ai_engine/         # AI integration: prompt building, sanitization, JSON parsing, API retry logic
├── aptitude/          # Aptitude schemas, dynamic paginated test flows, weighted scoring
├── config/            # Core settings, URL routing, WSGI/ASGI configurations
├── fixtures/          # JSON seeds for initial database population
├── market_data/       # Career trend data structures and enrichment models
├── student/           # User profiles, UI dashboard, skill progress tracking
├── static/            # Distributed CSS, JS assets, and imagery
└── templates/         # Modular HTML templates using Django template inheritance
```

---

## ⚙️ Installation & Local Setup

### 1. Prerequisites
- Python 3.10+ (Recommended)
- PostgreSQL running locally

### 2. Configure Database
Open your local `psql` or pgAdmin environment and create the required database:
```sql
CREATE DATABASE career_guidance;
```

### 3. Environment Variables
Create a `.env` file in the root project directory (`MCA/`) based on the `.env.example` structure.
```ini
# Core Configuration
SECRET_KEY=your_secure_django_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# PostgreSQL Database Configuration
DB_NAME=career_guidance
DB_USER=postgres
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432

# AI LLM Provider Configuration
OPENAI_API_KEY=gsk_your_groq_or_openai_api_key
OPENAI_BASE_URL=https://api.groq.com/openai/v1   # Only necessary if using Groq
LLM_MODEL_NAME=llama-3.3-70b-versatile           # e.g., gpt-4o-mini or llama-3.3-70b-versatile
```

### 4. Install Dependencies
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate # macOS/Linux

pip install -r requirements.txt
```

### 5. Run Migrations & Load Seed Data
Initialize the database schemas and load the base knowledge data:
```bash
python manage.py makemigrations
python manage.py migrate

# Seed 32 aptitude default questions
python manage.py loaddata fixtures/aptitude_data.json

# Seed baseline career market trends
python manage.py load_market_data

# Create your backend Admin user
python manage.py createsuperuser
```

### 6. Boot the Server
```bash
python manage.py runserver
```
Navigate to `http://127.0.0.1:8000/`. The Root URL will automatically evaluate your authentication intent and securely route you.

---

## 🛡️ Responsible AI Disclosure

The project employs a comprehensive `InputSanitizer` middleware to rigorously drop known prompt injection vectors before reaching the LLM layer. Furthermore, the architecture enforces a strict system abstraction barrier forbidding AI access from altering root schemas. 

*Disclaimer: Automated career metrics and insights produced by the system probabilistically assess user input and are designed for academic demonstration. The insights must not substitute certified professional vocational counseling.*

> Built with Django & OpenAI / Groq by Sarbas
