# ✈️ TravelMate AI

**AI-Powered Smart Travel Planner**

TravelMate AI is a full-stack travel planning application that helps users create personalized trips with AI-generated itineraries, budget estimates, weather forecasts, interactive maps, and travel recommendations.

## ✨ Features

- AI-generated day-wise travel itineraries
- AI chat assistant for itinerary modifications
- Travel budget estimation with currency support
- Current weather and daily forecasts
- Interactive destination maps and route planning
- Personalized travel recommendations
- PDF itinerary and budget export
- Secure user authentication and trip management

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI, Python |
| Database | PostgreSQL, SQLAlchemy |
| Migrations | Alembic |
| AI | Google Gemini |
| Weather | Open-Meteo |
| Maps & Routing | OpenStreetMap, Folium, OSRM |
| PDF | ReportLab |
| Authentication | JWT, Argon2 |
| Deployment | Render, Docker |

## 🏗️ Architecture

```text
User
 |
 v
Streamlit Frontend
 |
 v
FastAPI Backend
 |
 +---- PostgreSQL
 |
 +---- Google Gemini
 |
 +---- Weather & Maps APIs
```

## 📁 Project Structure

```text
TravelMate/
├── backend/
│   ├── models/
│   ├── schemas/
│   ├── routes/
│   ├── services/
│   └── main.py
│
├── frontend/
│   ├── components/
│   ├── pages/
│   ├── services/
│   └── app.py
│
├── alembic/
├── tests/
├── requirements.txt
├── Dockerfile.backend
├── .env.example
└── README.md
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone YOUR-GITHUB-REPOSITORY-URL
cd TravelMate
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` and configure your API key, PostgreSQL connection, JWT secret, and API URL.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the backend

```bash
uvicorn backend.main:app --reload
```

### 7. Start the frontend

```bash
streamlit run frontend/app.py
```

## 🌐 Live Demo

- **Frontend:** https://travelmate-ai-frontend-oq87.onrender.com
- **Backend API:** https://travelmate-ai-backend-b80l.onrender.com
- **API Documentation:** https://travelmate-ai-backend-b80l.onrender.com/docs

👩‍💻 Author

Brinda Rathod

Full-Stack Developer | Flutter | Python | FastAPI | AI/ML

TravelMate AI – Plan Smarter. Travel Better.❤️