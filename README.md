# Budget Management System - Gestion de Budget

A comprehensive web application for project budget management, featuring a Flask Python backend and a Vue.js frontend.

## Features

- **Project Management**: Create, update, and track project budgets and statuses.
- **Activity Tracking**: Breakdown projects into activities with individual forecast and real budgets.
- **Financial Actions**: Record income (ENTREE) and expenditure (SORTIE) with automatic budget recalculation.
- **Dashboard & Analytics**:
  - Real-time KPI cards (Total Budget, Spent, Remaining).
  - Project comparison bar charts.
  - Budget distribution pie charts.
  - Monthly budget evolution line charts.
- **Alerts Watchdog**: Automated monitoring for budget overruns (>90% and >100%) and late activities.
- **Resource Requests**: Full workflow for resource management including approval atomic transactions.
- **Reporting**: Detailed project reports with date filtering and justification document tracking.
- **RBAC**: Role-Based Access Control (Admin, IT Manager, Operator).

## Project Structure

### Backend (Flask)
- `app.py`: Application entry point and configuration.
- `models.py`: Database schema definitions using SQLAlchemy.
- `routes/`: Modularized API endpoints for projects, activities, actions, etc.
- `rbac.py`: Security and access control logic.

### Frontend (Vue.js)
- `src/views/`: Main pages (Dashboard, Projects, Actions, etc.).
- `src/components/`: Reusable UI components and Chart.js integrations.
- `src/api/`: Axios-based API client modules.
- `src/stores/`: Pinia state management for auth and notifications.

## How to Run

### Prerequisites
- Python 3.12+
- Node.js 18+
- MySQL Database

### Backend Setup
1. Navigate to the `BACKEND` directory.
2. Create a virtual environment: `python -m venv .venv`
3. Activate the environment: `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env` with database credentials.
6. Initialize database: `flask db upgrade`
7. Run the server: `python app.py`

### Frontend Setup
1. Navigate to the `FRONTEND` directory.
2. Install dependencies: `npm install`
3. Configure API base URL in `.env` if necessary.
4. Run in development mode: `npm run dev`
5. Build for production: `npm run build`

## License
CEDII Association - All Rights Reserved.
