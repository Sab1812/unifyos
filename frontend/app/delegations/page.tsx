"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";

export default function DelegationsPage() {
  const [items, setItems] = useState<any[]>([]);

  useEffect(() => {
    api.get("/delegations/")
      .then(res => setItems(res.data));
  }, []);

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-bold">My Delegations</h1>

      {items.map(d => (
        <div key={d.id} className="border p-3 rounded">
          <div>
            Delegated to <strong>{d.to_user}</strong>
          </div>
          <div className="text-sm text-gray-500">
            {new Date(d.start_at).toLocaleString()} →{" "}
            {new Date(d.end_at).toLocaleString()}
          </div>
          <div className="text-xs">
            {d.is_active ? "Active" : "Inactive"}
          </div>
        </div>
      ))}
    </div>
  );
}
