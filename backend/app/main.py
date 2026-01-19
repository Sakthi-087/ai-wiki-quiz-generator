import logging
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.services.scraper import scrape_wikipedia, WikipediaScraperError
from app.services.llm import generate_quiz
from app.db.session import get_db
from app.db.models import Quiz, Question

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="AI Wiki Quiz Generator",
    version="1.0.0"
)

# -------------------------------------------------
# CORS (CRITICAL FOR FRONTEND)
# -------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------
# Health Check
# -------------------------------------------------
@app.get("/")
def health_check():
    return {"status": "ok"}


# -------------------------------------------------
# Middleware
# -------------------------------------------------
@app.middleware("http")
async def basic_middleware(request: Request, call_next):
    return await call_next(request)


# -------------------------------------------------
# Scrape Only (Debug)
# -------------------------------------------------
@app.post("/scrape")
def scrape_endpoint(url: str):
    try:
        return scrape_wikipedia(url)
    except WikipediaScraperError as e:
        raise HTTPException(status_code=400, detail=str(e))


# -------------------------------------------------
# Generate Quiz (CACHE + DB)
# -------------------------------------------------
@app.post("/generate-quiz")
def generate_quiz_api(url: str, db: Session = Depends(get_db)):
    logging.info(f"Generate quiz for: {url}")

    # 1. Cache check
    existing = db.query(Quiz).filter(Quiz.url == url).first()
    if existing:
        return {
            "id": existing.id,
            "url": existing.url,
            "title": existing.title,
            "summary": existing.summary,
            "sections": [],
            "key_entities": {},
            "related_topics": [],
            "quiz": [
                {
                    "question": q.question,
                    "options": q.options,
                    "answer": q.answer,
                    "difficulty": q.difficulty,
                    "explanation": q.explanation,
                }
                for q in sorted(existing.questions, key=lambda x: x.id)
            ],
        }

    # 2. Scrape Wikipedia
    try:
        scraped = scrape_wikipedia(url)
    except WikipediaScraperError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 3. Generate quiz via LLM
    quiz_data = generate_quiz(scraped["content"])
    if "quiz" not in quiz_data or not quiz_data["quiz"]:
        raise HTTPException(status_code=500, detail="LLM returned empty quiz")

    # 4. Persist Quiz (ONLY DB FIELDS)
    quiz_record = Quiz(
        url=url,
        title=scraped["title"],
        summary=scraped["summary"],
    )

    db.add(quiz_record)
    db.flush()  # ensures quiz_record.id exists

    # 5. Persist Questions
    for q in quiz_data["quiz"]:
        db.add(
            Question(
                quiz_id=quiz_record.id,
                question=q["question"],
                options=q["options"],
                answer=q["answer"],
                difficulty=q["difficulty"],
                explanation=q.get("explanation"),
            )
        )

    db.commit()
    db.refresh(quiz_record)

    return {
        "id": quiz_record.id,
        "url": quiz_record.url,
        "title": quiz_record.title,
        "summary": quiz_record.summary,
        "sections": scraped.get("sections", []),
        "key_entities": scraped.get("key_entities", {}),
        "related_topics": scraped.get("related_topics", []),
        "quiz": quiz_data["quiz"],
    }


# -------------------------------------------------
# History (TAB 2)
# -------------------------------------------------
@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    quizzes = db.query(Quiz).order_by(Quiz.created_at.desc()).all()

    return [
        {
            "id": q.id,
            "url": q.url,
            "title": q.title,
            "created_at": q.created_at,
        }
        for q in quizzes
    ]


# -------------------------------------------------
# Quiz Details (Modal)
# -------------------------------------------------
@app.get("/quiz/{quiz_id}")
def get_quiz_details(quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    return {
        "id": quiz.id,
        "url": quiz.url,
        "title": quiz.title,
        "summary": quiz.summary,
        "sections": [],
        "key_entities": {},
        "related_topics": [],
        "quiz": [
            {
                "question": q.question,
                "options": q.options,
                "answer": q.answer,
                "difficulty": q.difficulty,
                "explanation": q.explanation,
            }
            for q in sorted(quiz.questions, key=lambda x: x.id)
        ],
    }
