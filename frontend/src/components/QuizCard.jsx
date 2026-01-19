import { useState } from "react";

export default function QuizCard({ data, index, onAnswered }) {
  const [selected, setSelected] = useState(null);
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = () => {
    if (selected === null || submitted) return;

    setSubmitted(true);
    const isCorrect = selected === data.answer;

    if (typeof onAnswered === "function") {
      onAnswered(isCorrect);
    }
  };

  return (
    <div
      style={{
        border: "1px solid #e5e7eb",
        borderRadius: "8px",
        padding: "14px",
        marginTop: "12px",
        background: "#fafafa",
      }}
    >
      <h4>
        {index + 1}. {data.question}
      </h4>

      <ul style={{ listStyle: "none", padding: 0 }}>
        {data.options.map((opt, idx) => {
          const isCorrect = submitted && opt === data.answer;
          const isWrong =
            submitted && opt === selected && opt !== data.answer;

          return (
            <li
              key={idx}
              onClick={() => !submitted && setSelected(opt)}
              style={{
                padding: "8px",
                marginBottom: "6px",
                borderRadius: "6px",
                border: "1px solid #ddd",
                cursor: submitted ? "default" : "pointer",
                backgroundColor: isCorrect
                  ? "#bbf7d0"
                  : isWrong
                  ? "#fecaca"
                  : selected === opt
                  ? "#dbeafe"
                  : "#fff",
              }}
            >
              {opt}
            </li>
          );
        })}
      </ul>

      {!submitted && (
        <button
          onClick={handleSubmit}
          disabled={selected === null}
          style={{
            padding: "6px 10px",
            borderRadius: "6px",
            border: "none",
            backgroundColor: "#2563eb",
            color: "white",
            cursor: selected === null ? "not-allowed" : "pointer",
          }}
        >
          Submit Answer
        </button>
      )}

      {submitted && (
        <div style={{ marginTop: "10px" }}>
          <p>
            <b>Correct Answer:</b> {data.answer}
          </p>
          <p>
            <i>{data.explanation}</i>
          </p>
        </div>
      )}
    </div>
  );
}
