# Modular Ecommerce API

A robust, modular, and scalable Ecommerce REST API built with **FastAPI**, SQLAlchemy, and Alembic. This project demonstrates best practices in modern Python backend development, featuring modular architecture, authentication, role-based access control, and more.

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Database Migrations](#database-migrations)
- [API Documentation](#api-documentation)
- [Modules Overview](#modules-overview)
- [Contributing](#contributing)
- [License](#license)

---

## Features

- Modular app structure for scalability and maintainability
- JWT-based authentication and authorization
- Role-based access control (RBAC)
- User, Product, Order, and Admin modules
- Pagination and standardized API responses
- Alembic-powered database migrations and seeders
- Environment-based configuration management
- Exception handling and custom error responses
- Ready for Docker and production deployment

---

## Project Structure

```
Modular_Ecommerce/
  app/
	 main.py                # FastAPI entrypoint
	 config.py              # App configuration
	 database.py            # Database setup
	 modules/               # Modularized business logic
		users/
		products/
		orders/
		admin/
		auth/
	 shared/                # Shared utilities (pagination, exceptions, etc.)
	 alembic/               # Database migrations
	 .env                   # Environment variables
	 alembic.ini            # Alembic config
	 README.md              # Project documentation
```

---

## Getting Started

### Prerequisites

- Python 3.9+
- PostgreSQL (or your preferred DB, update config accordingly)
- [Poetry](https://python-poetry.org/) or `pip`

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd Modular_Ecommerce/app
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   # or with poetry
   poetry install
   ```
4. **Configure environment variables:**
   - Copy `.env.example` to `.env` and update values as needed.

---

## Environment Variables

Create a `.env` file in the `app/` directory. Example:

```
DATABASE_URL=postgresql://user:password@localhost:5432/ecommerce_db
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## Database Migrations

1. **Initialize Alembic (if not already):**
   ```bash
   alembic init alembic
   ```
2. **Run migrations:**
   ```bash
   alembic upgrade head
   ```
3. **(Optional) Seed the database:**
   ```bash
   # If a seed script is provided
   python -m shared.seed
   ```

---

## Running the Application

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## API Documentation

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Modules Overview

- **users**: User registration, profile, and management
- **auth**: JWT authentication, login, and security
- **products**: Product catalog CRUD
- **orders**: Order placement and management
- **admin**: Admin-specific endpoints and permissions
- **shared**: Common utilities (pagination, exceptions, responses, seeding)

---

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/YourFeature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/YourFeature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License.

---

## Acknowledgements

- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Alembic](https://alembic.sqlalchemy.org/)
- [Pydantic](https://pydantic-docs.helpmanual.io/)
- [Uvicorn](https://www.uvicorn.org/)
