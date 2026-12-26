/**
 * CallsTable.jsx
 * --------------
 * Reusable table for displaying call history.
 * Shows: caller name, phone, category, status, duration, date.
 */

const STATUS_COLORS = {
  completed:   "bg-green-100 text-green-800",
  failed:      "bg-red-100 text-red-800",
  unanswered:  "bg-yellow-100 text-yellow-800",
  in_progress: "bg-blue-100 text-blue-800",
  initiated:   "bg-gray-100 text-gray-700",
  cancelled:   "bg-gray-100 text-gray-500",
};

function formatDuration(seconds) {
  if (!seconds) return "—";
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}m ${s}s`;
}

function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit",
  });
}

export default function CallsTable({ calls = [], onViewTranscript }) {
  if (calls.length === 0) {
    return <p className="text-gray-500 text-center py-8">No calls to display.</p>;
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-200">
      <table className="min-w-full text-sm">
        <thead className="bg-gray-50 text-gray-600 uppercase text-xs">
          <tr>
            <th className="px-4 py-3 text-left">Name / Phone</th>
            <th className="px-4 py-3 text-left">Category</th>
            <th className="px-4 py-3 text-left">Status</th>
            <th className="px-4 py-3 text-left">Duration</th>
            <th className="px-4 py-3 text-left">Date</th>
            <th className="px-4 py-3 text-left">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100 bg-white">
          {calls.map((call) => (
            <tr key={call.call_id} className="hover:bg-gray-50 transition-colors">
              <td className="px-4 py-3">
                <p className="font-medium text-gray-800">{call.caller_name || "Unknown"}</p>
                <p className="text-gray-400 text-xs">{call.phone_number}</p>
              </td>
              <td className="px-4 py-3">
                <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                  call.category === "admission"
                    ? "bg-purple-100 text-purple-700"
                    : "bg-orange-100 text-orange-700"
                }`}>
                  {call.category}
                </span>
              </td>
              <td className="px-4 py-3">
                <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                  STATUS_COLORS[call.status] || "bg-gray-100 text-gray-600"
                }`}>
                  {call.status}
                </span>
                {call.follow_up_required && (
                  <span className="ml-1 text-xs text-orange-500">⚑ Follow-up</span>
                )}
              </td>
              <td className="px-4 py-3 text-gray-600">{formatDuration(call.duration_seconds)}</td>
              <td className="px-4 py-3 text-gray-500">{formatDate(call.started_at)}</td>
              <td className="px-4 py-3">
                {call.status === "completed" && (
                  <button
                    onClick={() => onViewTranscript && onViewTranscript(call.call_id)}
                    className="text-blue-600 hover:underline text-xs font-medium"
                  >
                    View Transcript
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
