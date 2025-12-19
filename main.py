from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, SessionLocal
from models import Base, Book
from schemas import BookCreate

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------
# Add a new book
# ----------------------------
@app.post("/books")
def add_book(book: BookCreate, db: Session = Depends(get_db)):
    new_book = Book(title=book.title, stock=book.stock)
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

# ----------------------------
# Buy a book (SAFE TRANSACTION)
# ----------------------------
@app.post("/buy/{book_id}")
def buy_book(book_id: int, db: Session = Depends(get_db)):
    try:
        db.begin()  # START TRANSACTION

        # 🔒 Lock row to avoid race condition
        book = (
            db.query(Book)
            .filter(Book.id == book_id)
            .with_for_update()
            .first()
        )

        if not book:
            db.rollback()
            raise HTTPException(status_code=404, detail="Book not found")

        if book.stock <= 0:
            db.rollback()
            raise HTTPException(status_code=400, detail="Out of stock")

        # Reduce stock
        book.stock -= 1

        db.commit()  # COMMIT TRANSACTION

        return {"message": "Purchase successful", "remaining_stock": book.stock}

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Transaction failed")

# ----------------------------
# View all books
# ----------------------------
@app.get("/books")
def get_books(db: Session = Depends(get_db)):
    return db.query(Book).all()
