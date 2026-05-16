from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, engine
import models, schemas, auth
from models import User, Note
import datetime

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Notes API",
    description="Multi-user Notes API — Fi Money Engineering Internship",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

YOUR_NAME  = "Moinuddin Hassan"
YOUR_EMAIL = "moinuddinhassan07@gmail.com"   # <-- CHANGE THIS TO YOUR REAL EMAIL

# ---------- helpers ----------

def get_note_or_404(note_id: str, db: Session) -> Note:
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

def assert_owner(note: Note, user_id: str):
    if note.owner_id != user_id:
        raise HTTPException(status_code=403,
            detail="You don't have permission to modify this note")

def can_read(note: Note, user: User) -> bool:
    return note.owner_id == user.id or user in note.shared_with

# ---------- 1. Register ----------

@app.post("/register", status_code=201, tags=["Auth"])
def register(body: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409,
            detail="Email is already registered")
    user = User(
        email=body.email,
        hashed_password=auth.hash_password(body.password)
    )
    db.add(user)
    db.commit()
    return {"message": "User registered successfully"}

# ---------- 2. Login ----------

@app.post("/login", tags=["Auth"])
def login(body: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not auth.verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401,
            detail="Invalid email or password")
    return {"access_token": auth.create_token(user.id)}

# ---------- 3. Get all notes (paginated, pinned first) ----------

@app.get("/notes", response_model=list[schemas.NoteResponse], tags=["Notes"])
def get_notes(
    page: int  = Query(default=1,  ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    user = db.query(User).filter(User.id == user_id).first()
    all_notes = list(user.notes) + [
        n for n in user.shared_notes if n not in user.notes
    ]
    all_notes.sort(key=lambda n: (not n.is_pinned, n.updated_at))
    offset = (page - 1) * limit
    return all_notes[offset: offset + limit]

# ---------- 4. Get note by ID ----------

@app.get("/notes/{note_id}", response_model=schemas.NoteResponse, tags=["Notes"])
def get_note(
    note_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = get_note_or_404(note_id, db)
    user = db.query(User).filter(User.id == user_id).first()
    if not can_read(note, user):
        raise HTTPException(status_code=403,
            detail="You don't have access to this note")
    return note

# ---------- 5. Create note ----------

@app.post("/notes", response_model=schemas.NoteResponse,
          status_code=201, tags=["Notes"])
def create_note(
    body: schemas.NoteCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = Note(title=body.title, content=body.content, owner_id=user_id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

# ---------- 6. Update note ----------

@app.put("/notes/{note_id}", response_model=schemas.NoteResponse, tags=["Notes"])
def update_note(
    note_id: str,
    body: schemas.NoteUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = get_note_or_404(note_id, db)
    assert_owner(note, user_id)
    if body.title is not None:
        if not body.title.strip():
            raise HTTPException(status_code=422, detail="Title cannot be empty")
        note.title = body.title.strip()
    if body.content is not None:
        if not body.content.strip():
            raise HTTPException(status_code=422, detail="Content cannot be empty")
        note.content = body.content.strip()
    note.updated_at = datetime.datetime.utcnow()
    db.commit()
    db.refresh(note)
    return note

# ---------- 7. Delete note ----------

@app.delete("/notes/{note_id}", status_code=204, tags=["Notes"])
def delete_note(
    note_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = get_note_or_404(note_id, db)
    assert_owner(note, user_id)
    db.delete(note)
    db.commit()

# ---------- 8. Share note ----------

@app.post("/notes/{note_id}/share", tags=["Notes"])
def share_note(
    note_id: str,
    body: schemas.ShareRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = get_note_or_404(note_id, db)
    assert_owner(note, user_id)
    target = db.query(User).filter(User.email == body.share_with_email).first()
    if not target:
        raise HTTPException(status_code=404,
            detail="User with that email does not exist")
    if target.id == user_id:
        raise HTTPException(status_code=400,
            detail="You cannot share a note with yourself")
    if target in note.shared_with:
        return {"message": "Note is already shared with this user"}
    note.shared_with.append(target)
    db.commit()
    return {"message": f"Note shared with {body.share_with_email}"}

# ---------- 9. OpenAPI JSON ----------

@app.get("/openapi.json", include_in_schema=False)
def get_openapi():
    return app.openapi()

# ---------- 10. About ----------

@app.get("/about", tags=["Meta"])
def about():
    return {
        "name": YOUR_NAME,
        "email": YOUR_EMAIL,
        "my features": {
            "Note Pinning": (
                "POST /notes/{id}/pin — Toggles pin on a note. "
                "Pinned notes appear first in GET /notes. "
                "Chosen because it mirrors Google Keep's core UX and "
                "helps users prioritise important notes instantly."
            ),
            "Full-text Search": (
                "GET /search?q=keyword — Searches title and content "
                "across owned and shared notes. Chosen for productivity "
                "when a user has many notes."
            ),
            "Pagination": (
                "GET /notes?page=1&limit=10 — Paginated note listing "
                "with configurable page size. Chosen for scalability."
            )
        }
    }

# ---------- Custom: Pin / Unpin ----------

@app.post("/notes/{note_id}/pin", tags=["Notes"])
def pin_note(
    note_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    note = get_note_or_404(note_id, db)
    assert_owner(note, user_id)
    note.is_pinned = not note.is_pinned
    note.updated_at = datetime.datetime.utcnow()
    db.commit()
    return {
        "message": f"Note {'pinned' if note.is_pinned else 'unpinned'}",
        "is_pinned": note.is_pinned
    }

# ---------- Stretch: Search ----------

@app.get("/search", response_model=list[schemas.NoteResponse], tags=["Notes"])
def search_notes(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    user_id: str = Depends(auth.get_current_user_id)
):
    user = db.query(User).filter(User.id == user_id).first()
    all_notes = list(user.notes) + [
        n for n in user.shared_notes if n not in user.notes
    ]
    kw = q.lower().strip()
    return [
        n for n in all_notes
        if kw in n.title.lower() or kw in n.content.lower()
    ]