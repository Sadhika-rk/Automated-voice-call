/**
 * Calls.jsx
 * ---------
 * Full call history with filtering by category, status, and date range.
 */
import { useEffect, useState } from "react";
import CallsTable from "../components/CallsTable";
import { getCallHistory, getTranscript } from "../api/client";

export default function Calls() {
  const [calls,       setCalls]       = useState([]);
  const [loading,     setLoading]     = useState(true);
  const [transcript,  setTranscript]  = useState(null);
  const [filters,     setFilters]     = useState({ category: "", status: "", page: 1, limit: 20 });
  const [pagination,  setPagination]  = useState({ total: 0, pages: 1 });

  useEffect(() => {
    fetchCalls();
  }, [filters]);

  async function fetchCalls() {
    setLoading(true);
    try {
      const params = {};
      if (filters.category) params.category = filters.category;
      if (filters.status)   params.status   = filters.status;
      params.page  = filters.page;
      params.limit = filters.limit;

      const res = await getCallHistory(params);
      setCalls(res.data.calls);
      setPagination({ total: res.data.total, pages: res.data.pages });
    } catch {
      setCalls([]);
    } finally {
      setLoading(false);
    }
  }

  async function handleViewTranscript(callId) {
    try {
      const res = await getTranscript(callId);
      setTranscript(res.data);
    } catch {
      alert("Transcript not available.");
    }
  }

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-bold text-gray-800">Call History</h1>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 bg-white rounded-xl shadow p-4">
        <select
          className="border rounded-lg px-3 py-2 text-sm text-gray-700"
          value={filters.category}
          onChange={(e) => setFilters({ ...filters, category: e.target.value, page: 1 })}
        >
          <option value="">All Categories</option>
          <option value="admission">Admission</option>
          <option value="alumni">Alumni</option>
        </select>

        <select
          className="border rounded-lg px-3 py-2 text-sm text-gray-700"
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value, page: 1 })}
        >
          <option value="">All Statuses</option>
          <option value="completed">Completed</option>
          <option value="failed">Failed</option>
          <option value="unanswered">Unanswered</option>
          <option value="in_progress">In Progress</option>
        </select>

        <span className="ml-auto text-sm text-gray-500 self-center">
          {pagination.total} total calls
        </span>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl shadow p-4">
        {loading ? (
          <p className="text-gray-500 py-8 text-center">Loading…</p>
        ) : (
          <CallsTable calls={calls} onViewTranscript={handleViewTranscript} />
        )}
      </div>

      {/* Pagination */}
      {pagination.pages > 1 && (
        <div className="flex gap-2 justify-center">
          {Array.from({ length: pagination.pages }, (_, i) => i + 1).map((p) => (
            <button
              key={p}
              onClick={() => setFilters({ ...filters, page: p })}
              className={`px-3 py-1 rounded-lg text-sm ${
                filters.page === p
                  ? "bg-purple-600 text-white"
                  : "bg-white border text-gray-600 hover:bg-gray-50"
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      )}

      {/* Transcript Modal */}
      {transcript && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full mx-4 p-6 max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-gray-800">Conversation Transcript</h3>
              <button onClick={() => setTranscript(null)} className="text-gray-500 hover:text-gray-800 text-xl">✕</button>
            </div>
            <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono bg-gray-50 rounded p-4">
              {transcript.full_transcript || "No transcript text available."}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
