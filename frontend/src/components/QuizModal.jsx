import { useEffect, useState } from "react";
import api from "../api/client";
import QuizCard from "./QuizCard";

export default function QuizModal({ quizId, onClose }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .get(`/quiz/${quizId}`)
      .then((res) => setData(res.data))
      .catch(() => setError("Failed to load quiz details"));
  }, [quizId]);

  if (error) return null;
  if (!data) return null;

  return (
    <div
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: "rgba(0,0,0,0.5)",
        zIndex: 999,
      }}
    >
      <div
        style={{
          background: "#fff",
          margin: "4% auto",
          padding: "20px",
          width: "80%",
          maxHeight: "85vh",
          overflowY: "auto",
          borderRadius: "10px",
        }}
      >
        <h2>{data.title}</h2>

        <button
          onClick={onClose}
          style={{
            padding: "6px 10px",
            borderRadius: "6px",
            border: "none",
            backgroundColor: "#ef4444",
            color: "white",
            cursor: "pointer",
            marginBottom: "12px",
          }}
        >
          Close
        </button>

        {data.quiz.map((q, i) => (
          <QuizCard key={i} data={q} index={i} />
        ))}
      </div>
    </div>
  );
}
