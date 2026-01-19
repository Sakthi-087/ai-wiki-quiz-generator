from sqlalchemy.orm import Session
from app.db.models import Quiz, Question

def get_quiz_by_url(db: Session, url: str):
    return db.query(Quiz).filter(Quiz.url == url).first()

def create_quiz(db: Session, url: str, title: str, summary: str, quiz_payload: dict):
    quiz = Quiz(url=url, title=title, summary=summary)
    db.add(quiz)
    db.flush()  # get quiz.id

    for q in quiz_payload["quiz"]:
        db.add(Question(
            quiz_id=quiz.id,
            question=q["question"],
            options=q["options"],
            answer=q["answer"],
            difficulty=q["difficulty"],
            explanation=q["explanation"],
        ))

    db.commit()
    db.refresh(quiz)
    return quiz

def get_all_quizzes(db: Session):
    return db.query(Quiz).order_by(Quiz.created_at.desc()).all()

def get_quiz_details(db: Session, quiz_id: int):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        return None
    questions = db.query(Question).filter(Question.quiz_id == quiz_id).all()
    return quiz, questions
