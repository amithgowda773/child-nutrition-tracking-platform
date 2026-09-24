# Child Nutrition Tracking Platform

A web-based pediatric nutrition and health monitoring application designed to assist parents, guardians, and healthcare providers in managing child health profiles, tracking growth metrics, and monitoring Body Mass Index (BMI) trajectories over time.

---

## 🌟 Current Milestone: Review 2 (50% Implementation)

This repository contains the completed, tested **50% implementation** for the Review 2 academic milestone.

### Key Implemented Features
- **User Authentication**: Secure parent registration, login, and session management using Werkzeug password hashing.
- **Access Control & Data Isolation**: Strictly isolated profiles so parents can only access and manage their own children's records.
- **Child Profile Registry**: CRUD management of child personal records, demographics, and dynamic age computation.
- **Growth & BMI Logging**: Height (cm) and weight (kg) recording with automated BMI calculation and clinical status categorisation (*Underweight*, *Normal weight*, *Overweight*, *Obese*).
- **Interactive Growth Curves**: Dual-axis Chart.js line charts illustrating height and weight progress, alongside dedicated BMI trend graphs.
- **Dual Database Architecture**: Fully configured MySQL production schema ([database/schema.sql](database/schema.sql)) with a zero-setup local SQLite fallback for instant offline testing.

---

## 🛠️ Technology Stack

- **Backend**: Python 3, Flask 3.0.3
- **ORM & Database**: Flask-SQLAlchemy 3.1.1, MySQL (PyMySQL) / SQLite fallback
- **Frontend**: HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons
- **Data Visualization**: Chart.js
- **Testing**: Python `unittest` framework

---

## 📁 Repository Structure

```text
child-nutrition-tracking-platform/
├── app.py                     # Main Flask application and route handlers
├── config.py                  # Database & session configuration
├── requirements.txt           # Python package dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Excluded directories (venv, .env, *.db)
├── test_app.py                # Automated unit and integration test suite
├── database/
│   └── schema.sql             # MySQL schema definitions, foreign keys, and indexes
├── models/
│   ├── __init__.py            # SQLAlchemy initialization
│   ├── user.py                # User (Parent) authentication model
│   ├── child.py               # Child profile model & age calculation
│   └── growth.py              # Growth log & BMI calculation model
├── static/
│   ├── css/
│   │   └── style.css          # Healthcare & pediatric wellness custom theme
│   └── js/
│       └── script.js          # Client-side dynamic BMI calculator preview
└── templates/
    ├── base.html              # Core navigation layout, flash messages & footer
    ├── index.html             # Landing page with project overview
    ├── register.html          # Parent account registration
    ├── login.html             # Parent login
    ├── dashboard.html         # Parent dashboard with metrics & quick actions
    ├── children.html          # Registered children list
    ├── add_child.html         # Child registration form
    ├── edit_child.html        # Profile edit form
    ├── add_growth.html        # Growth measurement logging
    ├── edit_growth.html       # Growth log modification
    └── growth_history.html    # Interactive Chart.js growth charts & history table
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- Optional: MySQL / XAMPP (if using MySQL instead of SQLite)

### 2. Setup Virtual Environment
```bash
# Clone the repository
git clone https://github.com/amithgowda773/child-nutrition-tracking-platform.git
cd child-nutrition-tracking-platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file based on `.env.example`:
```env
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=child-nutrition-secret-key-2026

# MySQL Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=child_nutrition_db

# Set to True for zero-config offline testing using SQLite
USE_SQLITE_FALLBACK=True
```

### 4. Running the Application
```bash
python app.py
```
Open your browser and navigate to:
```text
http://127.0.0.1:5000
```

### 5. Running Automated Tests
```bash
python test_app.py
```

---

## 🔮 Scope for Future Development (Remaining 50%)

- Daily meal and diet logging (Breakfast, Lunch, Dinner, Snacks)
- Nutrition database with caloric, carbohydrate, protein, and fat breakdown
- Recommended Dietary Allowance (RDA) intake comparison
- Malnutrition and pediatric deficiency risk alerts
- Downloadable/Printable PDF health reports
- Healthcare professional / Pediatrician review portal
>>>>>>> 0e27872 (Initial commit: Child Nutrition Tracking System (Review 2 - 50% Milestone))
