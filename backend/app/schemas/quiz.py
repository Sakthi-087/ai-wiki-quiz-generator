from pydantic import BaseModel
from typing import List


class QuizItem(BaseModel):
    question: str
    options: List[str]
    answer: str
    difficulty: str
    explanation: str


class QuizResponse(BaseModel):
    quiz: List[QuizItem]
