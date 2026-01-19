import { useState } from "react";
import api from "../api/client";
import QuizCard from "../components/QuizCard";

export default function Generate() {
  const [url, setUrl] = useState("");
  const [quiz, setQuiz] = useState([]);
  const [meta, setMeta] = useState(null);
  const [score, setScore] = useState(0);
  const [answered, setAnswered] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const generateQuiz = async () => {
    if (!url.trim()) {
      setError("Please enter a Wikipedia URL");
      return;
    }

    setLoading(true);
    setError("");
    setQuiz([]);
    setMeta(null);
    setScore(0);
    setAnswered(0);

    try {
      const res = await api.post(
        `/generate-quiz?url=${encodeURIComponent(url)}`
      );

      setQuiz(res.data.quiz || []);
      setMeta({
        title: res.data.title,
        summary: res.data.summary,
        sections: res.data.sections || [],
        related_topics: res.data.related_topics || [],
      });
    } catch (err) {
      console.error("GENERATE ERROR:", err);
      setError(
        err.response?.data?.detail ||
          "Quiz generation failed. Try another article."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleAnswered = (isCorrect) => {
    setAnswered((prev) => prev + 1);
    if (isCorrect) {
      setScore((prev) => prev + 1);
    }
  };

  return (
    <div>
      {/* INPUT BAR */}
      <div style={{ marginBottom: "14px" }}>
        <input
          style={{
            width: "70%",
            padding: "8px",
            borderRadius: "6px",
            border: "1px solid #ccc",
          }}
          placeholder="Enter Wikipedia URL"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />

        <button
          onClick={generateQuiz}
          disabled={loading}
          style={{
            marginLeft: "10px",
            padding: "8px 14px",
            borderRadius: "6px",
            border: "none",
            backgroundColor: "#2563eb",
            color: "white",
            cursor: loading ? "not-allowed" : "pointer",
          }}
        >
          {loading ? "Generating..." : "Generate Quiz"}
        </button>
      </div>

      {/* ERROR */}
      {error && (
        <p style={{ color: "red", marginBottom: "10px" }}>
          {error}
        </p>
      )}

      {/* META CARD */}
      {meta && (
        <div
          style={{
            marginTop: "20px",
            padding: "14px",
            border: "1px solid #e5e7eb",
            borderRadius: "8px",
            background: "#f9fafb",
          }}
        >
          <h3>{meta.title}</h3>
          <p>{meta.summary}</p>

          {meta.sections.length > 0 && (
            <div>
              <b>Sections:</b> {meta.sections.join(", ")}
            </div>
          )}

          {meta.related_topics.length > 0 && (
            <div style={{ marginTop: "6px" }}>
              <b>Related Topics:</b>{" "}
              {meta.related_topics.join(", ")}
            </div>
          )}
        </div>
      )}

      {/* SCORE + PROGRESS */}
      {quiz.length > 0 && (
        <div
          style={{
            marginTop: "14px",
            padding: "10px",
            border: "1px solid #e5e7eb",
            borderRadius: "8px",
            background: "#f3f4f6",
          }}
        >
          <b>Progress:</b> {answered} / {quiz.length}
          <br />
          <b>Score:</b> {score}
        </div>
      )}

      {/* QUIZ */}
      {quiz.map((q, i) => (
        <QuizCard
          key={i}
          data={q}
          index={i}
          onAnswered={handleAnswered}
        />
      ))}

      {/* FINAL RESULT */}
      {quiz.length > 0 && answered === quiz.length && (
        <div
          style={{
            marginTop: "20px",
            padding: "14px",
            border: "2px solid #22c55e",
            borderRadius: "10px",
            background: "#ecfdf5",
          }}
        >
          <h3>Quiz Completed</h3>
          <p>
            Final Score: <b>{score}</b> / {quiz.length}
          </p>
        </div>
      )}
    </div>
  );
}
