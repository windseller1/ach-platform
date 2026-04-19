# ACH Platform - Full Stack Application

Complete ACH (Automated Clearing House) file processing platform built with:

- **Backend**: FastAPI (Python)
- **Frontend**: Next.js + React + MUI (TypeScript)
- **Database**: PostgreSQL
- **Infrastructure**: Docker & Docker Compose

## Quick Start

```bash
# Start all services
docker-compose up --build -d

# Access points:
# - API: http://localhost:8000/docs
# - Frontend: http://localhost:3000
# - Login: admin / achadmin2024
```

## Features

- ACH file upload and parsing (94-char records)
- Dashboard with file summaries
- Exceptions management
- Company limits and expected files
- OFAC sanctions screening (fuzzy matching)
- Audit logging
- Search and filtering

## Project Structure

```
├── backend/           # FastAPI application
├── frontend/         # Next.js application  
├── sql/              # Database initialization
└── docker-compose.yml
```