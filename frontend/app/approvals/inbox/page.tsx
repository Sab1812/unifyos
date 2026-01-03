"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";
import ApprovalCard from "../components/ApprovalCard";

export default function ApprovalInboxPage() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/approvals/inbox/")
      .then(res => setItems(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-6">Loading approvals…</div>;

  if (!items.length)
    return <div className="p-6">No pending approvals 🎉</div>;

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-bold">Approval Inbox</h1>

      {items.map(item => (
        <ApprovalCard
          key={item.id}
          approval={item}
          onAction={() => {
            setItems(prev => prev.filter(i => i.id !== item.id));
          }}
        />
      ))}
    </div>
  );
}
