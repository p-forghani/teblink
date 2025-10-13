# Teblink

Teblink is a lightweight web application built with **FastAPI** (backend) and **React.js** (frontend).  
It’s designed as a small-scale, maintainable project that two developers can collaborate on efficiently.

---

## 🚀 Tech Stack
- **Backend:** FastAPI, SQLAlchemy, PostgreSQL  
- **Frontend:** React.js, Tailwind CSS  
- **Database:** PostgreSQL  
- **Auth:** JWT-based authentication  
- **Deployment:** Render (backend) + Vercel (frontend)

---

## 🗂 Project Structure
```
teblink/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── database.py
│   │   └── utils.py
│   └── requirements.txt
└── frontend/
    └── (React.js app)
```

---

## ⚙️ Setup (Backend)
1. Navigate to the backend folder  
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment  
   ```bash
   python -m venv venv  # (only first time)
   source venv/bin/activate # (every time)
   ```
3. Install dependencies  
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app  
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 🧪 Running Tests
```bash
pytest
```

---

## 👥 Collaboration Workflow
- Work on a **feature branch** (e.g., `feature/backend-auth`)  
- Push your branch and open a **Pull Request** into `develop`  
- Don’t commit directly to `main`
