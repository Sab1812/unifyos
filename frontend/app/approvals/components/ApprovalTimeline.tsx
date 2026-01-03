"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";

export default function ApprovalTimeline({ approvalId }: { approvalId: string }) {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    api
      .get(`/approvals/${approvalId}/timeline/`)
      .then((res) => setData(res.data));
  }, [approvalId]);

  if (!data) {
    return (
      <div className="text-sm text-gray-400">
        Loading audit trail…
      </div>
    );
  }

  return (
    <div className="mt-3 border-t pt-3 space-y-2 text-sm">
      <div className="font-semibold">Audit Trail</div>

      {data.timeline.map((item: any, idx: number) => (
        <div
          key={idx}
          className="flex justify-between gap-4 border-b pb-1 last:border-b-0"
        >
          <div>
            <span className="font-medium">{item.action}</span>

            {item.remarks && (
              <span className="text-gray-600"> — {item.remarks}</span>
            )}

            {/* ✅ DELEGATION CONTEXT (THIS IS CORRECT HERE) */}
            {item.metadata?.delegated_from && (
              <div className="text-xs text-gray-500 mt-1">
                Acting on behalf of user ID:{" "}
                <span className="font-medium">
                  {item.metadata.delegated_from}
                </span>
              </div>
            )}
          </div>

          <div className="text-gray-400 whitespace-nowrap">
            {new Date(item.created_at).toLocaleString()}
          </div>
        </div>
      ))}
    </div>
  );
}
