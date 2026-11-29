# Student Information System - CMPE341 Group 11

A web application and PostgreSQL database for managing students, instructors, courses,
sections, enrollments and grades. Built with Flask (Python) and PostgreSQL, started with Docker Compose.

## Run it

Requirements: Docker and Docker Compose.

```bash
git clone <this repository>
cd student-information-system-group-11
docker compose up
```

The database container creates all tables and loads the sample data on its first start;
the web app starts after the database is healthy.

Open: **http://localhost:5000**

To start again from a clean database: `docker compose down -v && docker compose up`

## Test accounts

| Role       | Username     | Password     | What it can do |
|------------|--------------|--------------|----------------|
| admin      | `admin`      | `admin123`   | Insert / update / delete every table, see the reports page |
| instructor | `instructor` | `teacher123` | See own sections, enter and change grades of own students |
| student    | `student`    | `student123` | See own record and GPA, enroll in / drop sections, update own e-mail |

Passwords are stored hashed. Every page checks the user's role on the server.

## Project structure

```
docker-compose.yml     db (PostgreSQL 16) + web (Flask / gunicorn)
db/init/01_schema.sql  CREATE TABLE statements with constraints
db/init/02_seed.sql    sample data (3+ rows per table)
db/queries.sql         the 3 report queries (join, group by/order by, subquery)
app/                   Flask application (app.py, templates/, static/)
```

## Database (9 tables)

department, instructor, student, course, semester, classroom, section, enrollment, user_account.
