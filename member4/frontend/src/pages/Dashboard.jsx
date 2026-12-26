/**
 * Dashboard.jsx
 * -------------
 * Main overview page. Shows stat cards and a line chart.
 */
import { useEffect, useState } from "react";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Title, Tooltip, Legend,
} from "chart.js";
import { Line } from "react-chartjs-2";
import StatCard from "../components/StatCard";
import CallsTable from "../components/CallsTable";
import { getDashboardStats, getDailyChart, getRecentCalls, getTranscript } from "../api/client";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

export default function Dashboard() {
  const [stats,         setStats]         = useState(null);
  const [chartData,     setChartData]     = useState(null);
  const [recentCalls,   setRecentCalls]   = useState([]);
  const [transcript,    setTranscript]    = useState(null);
  const [loading,       setLoading]       = useState(true);
  const [error,         setError]         = useState(null);

  useEffect(() => {
    async function load() {
      try {
        const [statsRes, chartRes, callsRes] = await Promise.all([
          getDashboardStats(),
          getDailyChart(),
          getRecentCalls(),
        ]);
        setStats(statsRes.data);
        buildChartData(chartRes.data);
        setRecentCalls(callsRes.data);
      } catch (err) {
        // Backend not running — load demo data
        setStats({
          grand_total_calls: 12, grand_total_completed: 9,
          admission_total: 7, admission_completed: 5, admission_failed: 1,
          admission_unanswered: 1, admission_in_progress: 0, admission_needs_followup: 2,
          admission_avg_duration: 210,
          alumni_total: 5, alumni_completed: 4, alumni_failed: 0,
          alumni_unanswered: 1, alumni_in_progress: 0, alumni_needs_followup: 1,
          alumni_avg_duration: 185,
        });
        buildChartData({
          admission: [
            { date: "2026-12-09", total: 2, completed: 2, failed: 0 },
            { date: "2026-12-10", total: 1, completed: 1, failed: 0 },
            { date: "2026-12-11", total: 3, completed: 2, failed: 1 },
            { date: "2026-12-12", total: 1, completed: 1, failed: 0 },
            { date: "2026-12-13", total: 2, completed: 1, failed: 0 },
            { date: "2026-12-14", total: 4, completed: 3, failed: 1 },
            { date: "2026-12-15", total: 2, completed: 2, failed: 0 },
          ],
          alumni: [
            { date: "2026-12-09", total: 1, completed: 1, failed: 0 },
            { date: "2026-12-10", total: 2, completed: 2, failed: 0 },
            { date: "2026-12-11", total: 1, completed: 1, failed: 0 },
            { date: "2026-12-12", total: 2, completed: 1, failed: 0 },
            { date: "2026-12-13", total: 1, completed: 1, failed: 0 },
            { date: "2026-12-14", total: 3, completed: 2, failed: 0 },
            { date: "2026-12-15", total: 2, completed: 2, failed: 0 },
          ],
        });
        setRecentCalls([
          { call_id: "adm_001", category: "admission", caller_name: "Arjun Sharma",   phone_number: "+919876543201", status: "completed",  attempt_number: 1, started_at: "2026-12-15T10:00:00Z", duration_seconds: 240, follow_up_required: false },
          { call_id: "adm_002", category: "admission", caller_name: "Priya Nair",     phone_number: "+919876543202", status: "completed",  attempt_number: 1, started_at: "2026-12-15T10:30:00Z", duration_seconds: 180, follow_up_required: true  },
          { call_id: "adm_003", category: "admission", caller_name: "Rahul Verma",    phone_number: "+919876543203", status: "unanswered", attempt_number: 1, started_at: "2026-12-14T09:00:00Z", duration_seconds: null, follow_up_required: true  },
          { call_id: "alm_001", category: "alumni",    caller_name: "Kavya Reddy",    phone_number: "+919988776601", status: "completed",  attempt_number: 1, started_at: "2026-12-13T11:00:00Z", duration_seconds: 300, follow_up_required: false },
          { call_id: "alm_002", category: "alumni",    caller_name: "Aditya Kumar",   phone_number: "+919988776602", status: "completed",  attempt_number: 1, started_at: "2026-12-12T14:00:00Z", duration_seconds: 240, follow_up_required: false },
          { call_id: "adm_004", category: "admission", caller_name: "Sneha Patel",    phone_number: "+919876543204", status: "completed",  attempt_number: 1, started_at: "2026-12-12T10:00:00Z", duration_seconds: 320, follow_up_required: false },
          { call_id: "alm_003", category: "alumni",    caller_name: "Meera Joshi",    phone_number: "+919988776603", status: "failed",     attempt_number: 2, started_at: "2026-12-11T09:00:00Z", duration_seconds: null, follow_up_required: true  },
        ]);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  function buildChartData(data) {
    const admDates = data.admission.map((d) => d.date).reverse();
    const admTotal = data.admission.map((d) => d.total).reverse();
    const almTotal = data.alumni.map((d) => d.total).reverse();

    setChartData({
      labels: admDates,
      datasets: [
        {
          label: "Admission Calls",
          data: admTotal,
          borderColor: "#7c3aed",
          backgroundColor: "rgba(124,58,237,0.1)",
          tension: 0.3,
        },
        {
          label: "Alumni Calls",
          data: almTotal,
          borderColor: "#f97316",
          backgroundColor: "rgba(249,115,22,0.1)",
          tension: 0.3,
        },
      ],
    });
  }

  async function handleViewTranscript(callId) {
    try {
      const res = await getTranscript(callId);
      setTranscript(res.data);
    } catch {
      alert("Transcript not available for this call.");
    }
  }

  if (loading) return <div className="p-8 text-gray-500">Loading dashboard…</div>;
  if (error)   return <div className="p-8 text-red-600">{error}</div>;

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Dashboard Overview</h1>

      {/* Stat Cards Row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard title="Total Calls"       value={stats.grand_total_calls}      color="text-gray-800" bg="bg-white" />
        <StatCard title="Completed"         value={stats.grand_total_completed}  color="text-green-600" bg="bg-green-50" />
        <StatCard title="Admission Calls"   value={stats.admission_total}        color="text-purple-600" bg="bg-purple-50" />
        <StatCard title="Alumni Calls"      value={stats.alumni_total}           color="text-orange-600" bg="bg-orange-50" />
        <StatCard title="Need Follow-up"    value={stats.admission_needs_followup + stats.alumni_needs_followup} color="text-yellow-600" bg="bg-yellow-50" />
        <StatCard title="In Progress"       value={stats.admission_in_progress + stats.alumni_in_progress} color="text-blue-600" bg="bg-blue-50" />
        <StatCard title="Failed / Unanswered" value={stats.admission_failed + stats.admission_unanswered + stats.alumni_failed + stats.alumni_unanswered} color="text-red-600" bg="bg-red-50" />
        <StatCard title="Avg Duration (Adm)" value={stats.admission_avg_duration ? `${stats.admission_avg_duration}s` : "—"} color="text-gray-600" bg="bg-gray-50" />
      </div>

      {/* Line Chart */}
      {chartData && (
        <div className="bg-white rounded-xl shadow p-6">
          <h2 className="text-lg font-semibold text-gray-700 mb-4">Daily Call Volume (Last 30 Days)</h2>
          <Line
            data={chartData}
            options={{
              responsive: true,
              plugins: { legend: { position: "top" } },
              scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } },
            }}
          />
        </div>
      )}

      {/* Recent Calls */}
      <div className="bg-white rounded-xl shadow p-6">
        <h2 className="text-lg font-semibold text-gray-700 mb-4">Recent Calls</h2>
        <CallsTable calls={recentCalls} onViewTranscript={handleViewTranscript} />
      </div>

      {/* Transcript Modal */}
      {transcript && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full mx-4 p-6 max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-gray-800">Call Transcript</h3>
              <button onClick={() => setTranscript(null)} className="text-gray-500 hover:text-gray-800 text-xl">✕</button>
            </div>
            <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono bg-gray-50 rounded p-4">
              {transcript.full_transcript || JSON.stringify(transcript.conversation, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
