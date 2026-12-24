# Freelance AI Agent

**An Automated Freelance Project Discovery, Analysis, and Monitoring System**

Freelance AI Agent is a Python-based automation system designed to discover freelance opportunities on Karlancer, evaluate projects based on predefined criteria, and deliver personalized recommendations through a Telegram bot.

The system automates the repetitive process of searching for freelance projects, collecting project information, analyzing opportunities, and monitoring system activity — helping freelancers focus on projects that better match their skills and capabilities.

---

## Overview

Finding suitable freelance projects can be time-consuming. Freelancers often need to manually browse listings, review requirements, evaluate budgets, and determine whether a project is worth pursuing.

Freelance AI Agent aims to simplify this workflow through browser automation, structured data processing, rule-based analysis, and Telegram notifications.

The application collects project information from Karlancer, stores it in a PostgreSQL database, evaluates each project using a weighted scoring algorithm, and makes the results accessible through a Telegram bot.

## Key Features

- **Automated Project Discovery** — Collects freelance project listings from Karlancer using Playwright.
- **Project Data Extraction** — Extracts project titles, descriptions, budgets, estimated deadlines, publication information, and URLs.
- **Intelligent Project Evaluation** — Evaluates opportunities using a weighted scoring system based on skill compatibility, complexity, budget, deadline, and portfolio value.
- **Project Recommendations** — Classifies projects into recommendation categories to help prioritize opportunities.
- **Telegram Bot Interface** — Provides an interactive interface for browsing projects and viewing recommendations.
- **Automated Scheduling** — Periodically executes the project collection and analysis workflow.
- **Execution Monitoring** — Tracks worker execution status, including successful, failed, and cancelled executions.
- **Persistent Storage** — Stores projects, analysis results, proposals, employer messages, and execution records in PostgreSQL.

## How It Works

The application follows an automated workflow:

1. **Collection:** Playwright connects to Karlancer through an authenticated browser session and collects available project listings.
2. **Extraction:** The collected information is parsed and normalized into structured data.
3. **Storage:** Project records are stored in PostgreSQL using SQLAlchemy.
4. **Analysis:** Each unanalyzed project is evaluated using a weighted scoring algorithm.
5. **Recommendation:** Projects are classified according to their final scores.
6. **Interaction:** The Telegram bot provides access to collected projects, recommendations, and system status.
7. **Scheduling:** The worker periodically repeats the collection and analysis process.

## Project Evaluation System

The evaluation engine uses a weighted scoring model to estimate how suitable a project is.

| Evaluation Criteria | Weight |
|---|---:|
| Skill Compatibility | 35% |
| Complexity & Capability | 25% |
| Budget Compatibility | 15% |
| Deadline Compatibility | 15% |
| Portfolio Value | 10% |
| **Total** | **100%** |

Each project receives a score between 0 and 100.

### Recommendation Categories

| Score | Recommendation |
|---|---|
| 75–100 | Recommended |
| 50–74 | Needs Review |
| 0–49 | Rejected |

The scoring engine currently uses a configurable keyword-based heuristic approach. It is designed to provide an initial assessment rather than guarantee project suitability.

## Architecture

The project follows a **Modular Monolith** architecture with asynchronous processing.

Business logic is separated from external integrations, database operations, background workers, and Telegram bot handlers.

```text
Freelance-AI-Agent/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── exceptions.py
│   │
│   ├── database/
│   │   ├── models/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── integrations/
│   │   ├── karlancer/
│   │   └── llm/
│   │
│   ├── modules/
│   │   ├── projects/
│   │   ├── analysis/
│   │   ├── proposals/
│   │   ├── messages/
│   │   ├── monitoring/
│   │   └── notifications/
│   │
│   ├── bot/
│   │   ├── handlers/
│   │   ├── keyboards/
│   │   └── filters/
│   │
│   └── workers/
│       ├── project_worker.py
│       └── scheduler.py
│
├── migrations/
├── tests/
├── main.py
├── requirements.txt
├── alembic.ini
└── .env.example
```

*The directory tree represents the main architectural components; minor files may differ between versions.*

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Playwright | Browser automation and project collection |
| PostgreSQL | Relational data storage |
| SQLAlchemy 2.0 | Asynchronous ORM and database operations |
| Alembic | Database schema migrations |
| aiogram 3 | Telegram bot development |
| asyncio | Asynchronous execution |
| HTTPX | Asynchronous HTTP communication |
| Pydantic Settings | Application configuration |
| pytest | Testing |

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.10+
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Freelance-AI-Agent.git

cd Freelance-AI-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Install the Playwright browser:

```bash
playwright install chromium
```

### 4. Configure Environment Variables

Create a `.env` file based on `.env.example`.

```env
APP_NAME=Freelance AI Agent
APP_ENV=development
DEBUG=true

BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
ADMIN_ID=YOUR_TELEGRAM_USER_ID

DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/freelance_ai_agent

KARLANCER_BASE_URL=https://karlancer.com

LOG_LEVEL=INFO
```

Configure your PostgreSQL database and replace the placeholder values with your own credentials.

### 5. Apply Database Migrations

```bash
alembic upgrade head
```

### 6. Authenticate with Karlancer

The browser automation component uses a locally stored Playwright authentication state.

Create and configure the authentication state according to the browser client setup. The resulting `auth_state.json` file should remain local and must never be committed to Git.

### 7. Run the Application

```bash
python main.py
```

The application starts its scheduled workflow and executes the project collection and analysis process.

## Database Management

Database schema changes are managed through Alembic.

To create a migration:

```bash
alembic revision --autogenerate -m "describe your changes"
```

To apply migrations:

```bash
alembic upgrade head
```

## Security Considerations

Security and credential protection are important parts of this project.

- Sensitive configuration is loaded through environment variables.
- Authentication state files are kept outside version control.
- Database access uses asynchronous SQLAlchemy sessions.
- Telegram bot access is restricted to the configured administrator.
- Logs are configured with rotating file handlers.
- Credentials and authentication data should never be committed to the repository.

**Important:** This project uses browser automation to interact with Karlancer. Its functionality depends on the website's current interface and page structure. Users are responsible for complying with Karlancer's applicable terms and policies.

## Current Limitations

- Project collection currently focuses on the first page of available listings.
- The collector depends on Karlancer's current page structure and may require maintenance when the website changes.
- Project evaluation is heuristic-based and does not guarantee that a project is suitable.
- The application requires a valid authenticated browser session.
- The current implementation is primarily intended for local execution.

## Future Improvements

Potential directions for future development include:

- More advanced project matching and evaluation.
- Improved project discovery and filtering.
- Enhanced proposal generation and management.
- Better employer communication workflows.
- Additional monitoring and reporting capabilities.
- More flexible deployment options.

## Project Status

**MVP — Completed**

The initial MVP implements the core project discovery, data collection, analysis, persistence, scheduling, and Telegram interaction workflows.

Further development may extend the system with additional automation and analysis capabilities.

## License

This project is currently published for portfolio and educational purposes. Licensing terms will be specified separately.

---

**Built with Python, AsyncIO, Playwright, PostgreSQL, SQLAlchemy, and aiogram.**