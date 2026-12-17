# Task Organizer API

An API where users can create accounts and manage only their own tasks.

## Features

- User registration and login
- JWT authentication for protected endpoints
- Users can manage only their own tasks
- Full CRUD operations for tasks
- Persistent data storage with SQLite
- Request data validation with Pydantic
- Automated API tests with pytest

## Technologies

- Python
- FastAPI
- SQLite
- Pydantic
- pwdlib with Argon2
- PyJWT
- pytest

## Installation

### 1. Create a virtual environment

```bash
python3 -m venv .venv
```

### 2. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 3. Install the dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Then replace the example `SECRET_KEY` in `.env` with your own long random secret.
The `.env` file is ignored by Git and must not be committed.


### 5. Run the development server

```bash
python -m fastapi dev app/main.py
```

Open the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

## Running the tests

```bash
python -m pytest -v
```

The test suite uses a separate SQLite database and does not modify the development data.

## API endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | / | Show basic API information | No |
| POST | /regjistrohu | Register a new user | No |
| POST | /hyr | Log in and receive an access token | No |
| GET | /profili | Show the authenticated user | Yes |
| POST | /detyrat | Create a task | Yes |
| GET | /detyrat | List the user's tasks | Yes |
| GET | /detyrat/{detyra_id} | Show one task | Yes |
| PATCH | /detyrat/{detyra_id} | Update a task | Yes |
| DELETE | /detyrat/{detyra_id} | Delete a task | Yes |

## Project structure

```text
app/
├── __init__.py
├── main.py
├── auth.py
├── database.py
└── models.py
test_main.py
requirements.txt
.env.example
README.md
```