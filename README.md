# CodeCraftHub — Backend API

A REST API for managing course listings in the CodeCraftHub personalized learning platform.
Built with **Python + Flask**, storing data in a local JSON file (no database required).

---

## Prerequisites

- Python 3.8+
- pip
- curl (for testing)

---

## Setup & Run

```bash
# 1. Clone or download the project
cd codecrafthub

# 2. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python app.py
```

The server runs at **http://localhost:5000**

---

## Endpoints

| Method | Endpoint                  | Description            |
|--------|---------------------------|------------------------|
| GET    | /api/courses              | List all courses       |
| GET    | /api/courses?search=flask | Search courses         |
| GET    | /api/courses/:id          | Get a single course    |
| POST   | /api/courses              | Create a course        |
| PUT    | /api/courses/:id          | Update a course        |
| DELETE | /api/courses/:id          | Delete a course        |
| GET    | /api/stats                | Get status statistics  |

### Course object

```json
{
  "id": "uuid",
  "title": "string (required, max 200 chars)",
  "description": "string (required)",
  "instructor": "string (required)",
  "status": "draft | published | archived",
  "createdAt": "ISO 8601 timestamp",
  "updatedAt": "ISO 8601 timestamp"
}
```

---

## curl Examples

### GET all courses
```bash
curl http://localhost:5000/api/courses
```

### GET a single course
```bash
curl http://localhost:5000/api/courses/<id>
```

### POST — create a course
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Intro to AI",
    "description": "Learn the fundamentals of artificial intelligence.",
    "instructor": "Dr. Chen",
    "status": "published"
  }'
```

### PUT — update a course
```bash
curl -X PUT http://localhost:5000/api/courses/<id> \
  -H "Content-Type: application/json" \
  -d '{"status": "archived"}'
```

### DELETE — delete a course
```bash
curl -X DELETE http://localhost:5000/api/courses/<id>
```

### GET stats
```bash
curl http://localhost:5000/api/stats
```

---

## HTTP Status Codes

| Code | Meaning                        |
|------|--------------------------------|
| 200  | OK                             |
| 201  | Created                        |
| 400  | Bad Request (validation error) |
| 404  | Not Found                      |
| 405  | Method Not Allowed             |

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt` |
| `Address already in use` | Another process is on port 5000. Kill it or change port in `app.py` |
| `CORS error in browser` | Ensure `flask-cors` is installed and the server is running |
| Changes not saving | Make sure `courses.json` is writable in the project directory |

---

## Project Structure

```
codecrafthub/
├── app.py           # Main Flask application
├── courses.json     # JSON data store (auto-created if missing)
├── requirements.txt # Python dependencies
└── README.md        # This file
```
