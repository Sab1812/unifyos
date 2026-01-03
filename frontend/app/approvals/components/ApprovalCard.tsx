"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";
import ApprovalTimeline from "./ApprovalTimeline";

type ApprovalCardProps = {
  approval: any;
  onAction: () => void;
};

export default function ApprovalCard({
  approval,
  onAction,
}: ApprovalCardProps) {
  const [remarks, setRemarks] = useState("");
  const [loading, setLoading] = useState(false);
  const [showTimeline, setShowTimeline] = useState(false);
  const [advice, setAdvice] = useState<any>(null);
  const [adviceError, setAdviceError] = useState(false);

  /* ---------------------------
     Fetch AI advice (read-only)
     --------------------------- */
  useEffect(() => {
    api
      .get(`/approvals/${approval.id}/ai-advice/`)
      .then((res) => setAdvice(res.data))
      .catch(() => setAdviceError(true));
  }, [approval.id]);

  /* ---------------------------
     Approve / Reject action
     --------------------------- */
  const act = async (action: "approve" | "reject") => {
    try {
      setLoading(true);
      await api.post(`/approvals/${approval.id}/${action}/`, {
        remarks,
      });
      onAction(); // remove card from inbox
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="border rounded p-4 space-y-3 bg-white shadow-sm">
      {/* Header */}
      <div className="font-semibold text-lg">
        {approval.entity_type} #{approval.entity_id}
      </div>

      <div className="text-sm text-gray-500">
        Status: {approval.status}
      </div>

      {/* 🧠 AI ADVICE PANEL */}
      {advice && (
        <div className="p-3 bg-yellow-50 border rounded text-sm space-y-1">
          <div className="font-semibold">
            AI Risk: {advice.risk_level} (
            {Math.round(advice.confidence * 100)}%)
          </div>

          <ul className="list-disc ml-5">
            {advice.signals.map((signal: string, idx: number) => (
              <li key={idx}>{signal}</li>
            ))}
          </ul>

          <div className="text-xs text-gray-600">
            Recommended action:{" "}
            <span className="font-medium">
              {advice.recommended_action}
            </span>
          </div>
        </div>
      )}

      {adviceError && (
        <div className="text-xs text-gray-400">
          AI advice unavailable
        </div>
      )}

      {/* Remarks */}
      <textarea
        placeholder="Remarks (optional)"
        className="w-full border p-2 rounded"
        value={remarks}
        onChange={(e) => setRemarks(e.target.value)}
      />

      {/* Actions */}
      <div className="flex flex-wrap gap-2 items-center">
        <button
          disabled={loading}
          onClick={() => act("approve")}
          className="px-4 py-2 bg-green-600 text-white rounded disabled:opacity-50"
        >
          Approve
        </button>

        <button
          disabled={loading}
          onClick={() => act("reject")}
          className="px-4 py-2 bg-red-600 text-white rounded disabled:opacity-50"
        >
          Reject
        </button>

        <button
          onClick={() => setShowTimeline((v) => !v)}
          className="text-sm text-blue-600 underline"
        >
          {showTimeline ? "Hide Audit Trail" : "View Audit Trail"}
        </button>
      </div>

      {/* 📜 AUDIT TRAIL */}
      {showTimeline && (
        <ApprovalTimeline approvalId={approval.id} />
      )}
    </div>
  );
}
