import { useEffect, useState } from "react";
import api from "../api/client";
import QuizModal from "../components/QuizModal";

export default function History() {
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let isMounted = true;

    const fetchHistory = async () => {
      try {
        const res = await api.get("/history");

        console.log("HISTORY RESPONSE:", res.data);

        if (isMounted) {
          if (Array.isArray(res.data)) {
            setItems(res.data);
          } else {
            console.warn("Unexpected history response shape:", res.data);
            setItems([]);
          }

          setError(null);
        }
      } catch (err) {
        console.error("HISTORY ERROR:", err);

        if (isMounted) {
          setError("Failed to load history. Backend not responding.");
          setItems([]);
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchHistory();

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <div>
      <h2>Past Quizzes</h2>

      {loading && <p>Loading history…</p>}

      {error && (
        <p style={{ color: "red", marginTop: "10px" }}>
          {error}
        </p>
      )}

      {!loading && !error && items.length === 0 && (
        <p>No quizzes generated yet.</p>
      )}

      {!loading && !error && items.length > 0 && (
        <table
          border="1"
          cellPadding="8"
          width="100%"
          style={{ borderCollapse: "collapse", marginTop: "10px" }}
        >
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>URL</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {items.map((q) => (
              <tr key={q.id}>
                <td>{q.id}</td>

                <td>{q.title || "Untitled"}</td>

                <td
                  style={{
                    maxWidth: 400,
                    wordBreak: "break-all",
                  }}
                >
                  {q.url}
                </td>

                <td>
                  <button
                    onClick={() => setSelected(q.id)}
                    style={{
                      padding: "6px 10px",
                      borderRadius: "4px",
                      border: "none",
                      backgroundColor: "#2563eb",
                      color: "white",
                      cursor: "pointer",
                    }}
                  >
                    Details
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {selected && (
        <QuizModal
          quizId={selected}
          onClose={() => setSelected(null)}
        />
      )}
    </div>
  );
}
