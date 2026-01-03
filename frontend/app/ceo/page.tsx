"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";

export default function CEOCommandCenterPage() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get("/ceo/command-center/")
      .then((res) => setData(res.data))
      .catch((err) => {
        console.error(err);
        setError("Not authorized or failed to load CEO data");
      });
  }, []);

  if (error) {
    return (
      <div className="p-6 text-red-600 font-semibold">
        {error}
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-6 text-gray-500">
        Loading CEO Command Center…
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">
        CEO Command Center
      </h1>

      {/* OVERVIEW */}
      <section className="border rounded p-4">
        <h2 className="font-semibold mb-2">Overview</h2>
        <pre className="text-sm bg-gray-50 p-3 rounded">
          {JSON.stringify(data.overview, null, 2)}
        </pre>
      </section>

      {/* RISK FORECAST */}
      <section className="border rounded p-4">
        <h2 className="font-semibold mb-2">Risk Forecast</h2>
        <pre className="text-sm bg-gray-50 p-3 rounded">
          {JSON.stringify(data.risk_forecast, null, 2)}
        </pre>
      </section>

      {/* APPROVAL PRESSURE */}
      <section className="border rounded p-4">
        <h2 className="font-semibold mb-2">Approval Pressure</h2>
        <pre className="text-sm bg-gray-50 p-3 rounded">
          {JSON.stringify(data.approval_pressure, null, 2)}
        </pre>
      </section>
    </div>
  );
}
