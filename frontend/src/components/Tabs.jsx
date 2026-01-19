import { useState } from "react";
import Generate from "../pages/Generate";
import History from "../pages/History";

export default function Tabs() {
  const [activeTab, setActiveTab] = useState("generate");

  return (
    <div>
      {/* TAB HEADER */}
      <div style={{ display: "flex", gap: "10px", marginBottom: "20px" }}>
        <button
          onClick={() => setActiveTab("generate")}
          style={{
            padding: "10px 16px",
            backgroundColor: activeTab === "generate" ? "#2563eb" : "#e5e7eb",
            color: activeTab === "generate" ? "white" : "black",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
          }}
        >
          Generate Quiz
        </button>

        <button
          onClick={() => setActiveTab("history")}
          style={{
            padding: "10px 16px",
            backgroundColor: activeTab === "history" ? "#2563eb" : "#e5e7eb",
            color: activeTab === "history" ? "white" : "black",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
          }}
        >
          Past Quizzes
        </button>
      </div>

      {/* TAB BODY */}
      <div>
        {activeTab === "generate" && <Generate />}
        {activeTab === "history" && <History />}
      </div>
    </div>
  );
}
