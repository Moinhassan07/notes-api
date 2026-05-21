# Notes API

A FastAPI-based backend Notes API built for the **Fi Engineering Internship assignment**.

## Live Links

- Live App: [https://notes-api-5mp1.onrender.com](https://notes-api-5mp1.onrender.com)
- API Docs: [https://notes-api-5mp1.onrender.com/docs](https://notes-api-5mp1.onrender.com/docs)
- GitHub Repo: [https://github.com/Moinhassan07/notes-api](https://github.com/Moinhassan07/notes-api)

## Demo Video

- [Watch the demo video on Google Drive](https://drive.google.com/file/d/1KvHL0I2sXShex8CzYmGhc0z_8i9G8Y7F/view?usp=sharing)

## Features

- User registration and login
- JWT authentication
- Create, read, update, and delete notes
- Pin and unpin notes
- Share notes with other users
- Search notes
- Pagination support
- Swagger API documentation

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- JWT
- SQLite
- Uvicorn
- Render

## Project Structure

```bash
notes-api/
├── main.py
├── auth.py
├── database.py
├── models.py
├── schemas.py
├── requirements.txt
├── notes.db
└── README.md
```

## API Endpoints

### Auth
- `POST /register`
- `POST /login`

### Notes
- `GET /notes`
- `POST /notes`
- `GET /notes/{note_id}`
- `PUT /notes/{note_id}`
- `DELETE /notes/{note_id}`

### Extra Features
- `POST /notes/{note_id}/pin`
- `POST /notes/{note_id}/share`
- `GET /search?q=keyword`

## Sample cURL

### Register

```bash
curl -X POST "https://notes-api-5mp1.onrender.com/register" \
-H "Content-Type: application/json" \
-d '{
  "name": "Test User",
  "email": "test@example.com",
  "password": "test123"
}'
```

### Login

```bash
curl -X POST "https://notes-api-5mp1.onrender.com/login" \
-H "Content-Type: application/json" \
-d '{
  "email": "test@example.com",
  "password": "test123"
}'
```

### Create Note

```bash
curl -X POST "https://notes-api-5mp1.onrender.com/notes" \
-H "Authorization: Bearer YOUR_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "title": "First Note",
  "content": "This is my first note"
}'
```

## Run Locally

```bash
git clone https://github.com/Moinhassan07/notes-api.git
cd notes-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Environment Variables

Create a `.env` file and add:

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./notes.db
```

## Deployment

This project is deployed on Render and can be tested using the live API docs.

## Assignment Context

This project was built as part of the Fi Engineering Internship assignment and submitted through the application form.

## Author

Moinuddin Hassan  
GitHub: [https://github.com/Moinhassan07](https://github.com/Moinhassan07)
