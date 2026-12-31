import { useEffect, useState } from "react";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, BarElement,
  ArcElement, Title, Tooltip, Legend,
} from "chart.js";
import { Line, Bar, Doughnut } from "react-chartjs-2";
import StatCard from "../components/StatCard";
import CallsTable from "../components/CallsTable";

ChartJS.register(
  CategoryScale, LinearScale, PointElement,
  LineElement, BarElement, ArcElement,
  Title, Tooltip, Legend
);

// ── Demo data (used when backend is offline) ──────────────────────
const DEMO_STATS = {
  grand_total_calls: 24, grand_total_completed: 18,
  admission_total: 14, admission_completed: 10, admission_failed: 2,
  admission_unanswered: 2, admission_in_progress: 0, admission_needs_followup: 4,
  admission_avg_duration: 215,
  alumni_total: 10, alumni_completed: 8, alumni_failed: 1,
  alumni_unanswered: 1, alumni_in_progress: 0, alumni_needs_followup: 2,
  alumni_avg_duration: 190,
};

const DEMO_DAILY = {
  admission: [
    { date:"2026-12-09", total:2, completed:2, failed:0 },
    { date:"2026-12-10", total:1, completed:1, failed:0 },
    { date:"2026-12-11", total:3, completed:2, failed:1 },
    { date:"2026-12-12", total:2, completed:2, failed:0 },
    { date:"2026-12-13", total:4, completed:3, failed:1 },
    { date:"2026-12-14", total:5, completed:4, failed:1 },
    { date:"2026-12-15", total:3, completed:2, failed:1 },
  ],
  alumni: [
    { date:"2026-12-09", total:1, completed:1, failed:0 },
    { date:"2026-12-10", total:2, completed:2, failed:0 },
    { date:"2026-12-11", total:1, completed:1, failed:0 },
    { date:"2026-12-12", total:2, completed:2, failed:0 },
    { date:"2026-12-13", total:1, completed:1, failed:0 },
    { date:"2026-12-14", total:3, completed:2, failed:1 },
    { date:"2026-12-15", total:2, completed:2, failed:0 },
  ],
};

const DEMO_CALLS = [
  { call_id:"adm_001", category:"admission", caller_name:"Arjun Sharma",   phone_number:"+919876543201", status:"completed",  attempt_number:1, started_at:"2026-12-15T10:00:00Z", duration_seconds:240, follow_up_required:false },
  { call_id:"adm_002", category:"admission", caller_name:"Priya Nair",     phone_number:"+919876543202", status:"completed",  attempt_number:1, started_at:"2026-12-15T10:30:00Z", duration_seconds:180, follow_up_required:true  },
  { call_id:"adm_003", category:"admission", caller_name:"Rahul Verma",    phone_number:"+919876543203", status:"unanswered", attempt_number:1, started_at:"2026-12-14T09:00:00Z", duration_seconds:null,follow_up_required:true  },
  { call_id:"alm_001", category:"alumni",    caller_name:"Kavya Reddy",    phone_number:"+919988776601", status:"completed",  attempt_number:1, started_at:"2026-12-13T11:00:00Z", duration_seconds:300, follow_up_required:false },
  { call_id:"alm_002", category:"alumni",    caller_name:"Aditya Kumar",   phone_number:"+919988776602", status:"completed",  attempt_number:1, started_at:"2026-12-12T14:00:00Z", duration_seconds:240, follow_up_required:false },
  { call_id:"adm_004", category:"admission", caller_name:"Sneha Patel",    phone_number:"+919876543204", status:"completed",  attempt_number:1, started_at:"2026-12-12T10:00:00Z", duration_seconds:320, follow_up_required:false },
  { call_id:"alm_003", category:"alumni",    caller_name:"Meera Joshi",    phone_number:"+919988776603", status:"failed",     attempt_number:2, started_at:"2026-12-11T09:00:00Z", duration_seconds:null,follow_up_required:true  },
  { call_id:"adm_005", category:"admission", caller_name:"Mohammed Khan",  phone_number:"+919876543205", status:"completed",  attempt_number:1, started_at:"2026-12-11T14:00:00Z", duration_seconds:200, follow_up_required:false },
  { call_id:"alm_004", category:"alumni",    caller_name:"Ravi Shankar",   phone_number:"+919988776604", status:"completed",  attempt_number:1, started_at:"2026-12-10T10:00:00Z", duration_seconds:280, follow_up_required:false },
  { call_id:"adm_006", category:"admission", caller_name:"Anjali Singh",   phone_number:"+919876543206", status:"failed",     attempt_number:1, started_at:"2026-12-10T09:00:00Z", duration_seconds:null,follow_up_required:true  },
];

export default function Dashboard() {
  const [stats,       setStats]       = useState(null);
  const [lineData,    setLineData]    = useState(null);
  const [barData,     setBarData]     = useState(null);
  const [donutData,   setDonutData]   = useState(null);
  const [recentCalls, setRecentCalls] = useState([]);
  const [transcript,  setTranscript]  = useState(null);
  const [loading,     setLoading]     = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const { getDashboardStats, getDailyChart, getRecentCalls } = await import("../api/client");
        const [sRes, cRes, rRes] = await Promise.all([
          getDashboardStats(), getDailyChart(), getRecentCalls(),
        ]);
        setStats(sRes.data);
        buildCharts(cRes.data, sRes.data);
        setRecentCalls(rRes.data);
      } catch {
        setStats(DEMO_STATS);
        buildCharts(DEMO_DAILY, DEMO_STATS);
        setRecentCalls(DEMO_CALLS);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  function buildCharts(daily, s) {
    // Line chart — daily volume
    const labels = daily.admission.map(d => d.date.slice(5)).reverse();
    setLineData({
      labels,
      datasets: [
        { label:"Admission", data: daily.admission.map(d=>d.total).reverse(),   borderColor:"#7c3aed", backgroundColor:"rgba(124,58,237,.12)", tension:.4, fill:true },
        { label:"Alumni",    data: daily.alumni.map(d=>d.total).reverse(),      borderColor:"#f97316", backgroundColor:"rgba(249,115,22,.12)",  tension:.4, fill:true },
      ],
    });

    // Bar chart — admission breakdown
    setBarData({
      labels: ["Completed","Failed","Unanswered","Follow-up"],
      datasets: [
        { label:"Admission", data:[s.admission_completed, s.admission_failed, s.admission_unanswered, s.admission_needs_followup], backgroundColor:"rgba(124,58,237,.8)", borderRadius:6 },
        { label:"Alumni",    data:[s.alumni_completed,    s.alumni_failed,    s.alumni_unanswered,    s.alumni_needs_followup],    backgroundColor:"rgba(249,115,22,.8)",  borderRadius:6 },
      ],
    });

    // Donut chart — overall status
    const total = s.grand_total_calls || 1;
    setDonutData({
      labels: ["Completed","Failed","Unanswered","In Progress"],
      datasets: [{
        data: [s.grand_total_completed, (s.admission_failed+s.alumni_failed), (s.admission_unanswered+s.alumni_unanswered), (s.admission_in_progress+s.alumni_in_progress)],
        backgroundColor: ["#22c55e","#ef4444","#f59e0b","#3b82f6"],
        borderWidth: 2,
        borderColor: "#fff",
      }],
    });
  }

  async function handleViewTranscript(callId) {
    try {
      const { getTranscript } = await import("../api/client");
      const res = await getTranscript(callId);
      setTranscript(res.data);
    } catch {
      setTranscript({ full_transcript: "Sample transcript:\n\nSystem: Hello! This is ABC College.\nStudent: Yes, I am interested in admission.\nSystem: What is your entrance rank?\nStudent: My rank is 1200.\nSystem: You are eligible for Computer Science. Thank you!" });
    }
  }

  if (loading) return (
    <div className="p-8 flex items-center gap-3 text-gray-500">
      <div className="w-5 h-5 border-2 border-purple-500 border-t-transparent rounded-full animate-spin"/>
      Loading dashboard…
    </div>
  );

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">Dashboard Overview</h1>
          <p className="text-sm text-gray-400 mt-0.5">Voice Call Automation — Admission & Alumni</p>
        </div>
        <span className="text-xs bg-green-100 text-green-700 px-3 py-1 rounded-full font-medium">● Live</span>
      </div>

      {/* ── Stat cards ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard title="Total Calls"          value={stats.grand_total_calls}      color="text-gray-800"   bg="bg-white" />
        <StatCard title="Completed"            value={stats.grand_total_completed}  color="text-green-600"  bg="bg-green-50" />
        <StatCard title="Admission Calls"      value={stats.admission_total}        color="text-purple-600" bg="bg-purple-50" />
        <StatCard title="Alumni Calls"         value={stats.alumni_total}           color="text-orange-600" bg="bg-orange-50" />
        <StatCard title="Need Follow-up"       value={stats.admission_needs_followup + stats.alumni_needs_followup} color="text-yellow-600" bg="bg-yellow-50" />
        <StatCard title="Failed"               value={stats.admission_failed + stats.alumni_failed}        color="text-red-600"    bg="bg-red-50" />
        <StatCard title="Unanswered"           value={stats.admission_unanswered + stats.alumni_unanswered} color="text-pink-600"  bg="bg-pink-50" />
        <StatCard title="Avg Duration"         value={stats.admission_avg_duration ? `${stats.admission_avg_duration}s` : "—"} color="text-blue-600" bg="bg-blue-50" />
      </div>

      {/* ── Charts row ── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

        {/* Line chart — full width on its row */}
        <div className="md:col-span-2 bg-white rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-700 mb-1">Daily Call Volume</h2>
          <p className="text-xs text-gray-400 mb-4">Last 7 days — Admission vs Alumni</p>
          {lineData && (
            <Line data={lineData} options={{
              responsive:true,
              plugins:{ legend:{ position:"top" } },
              scales:{ y:{ beginAtZero:true, ticks:{ stepSize:1 } } },
            }}/>
          )}
        </div>

        {/* Donut chart */}
        <div className="bg-white rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-700 mb-1">Overall Call Status</h2>
          <p className="text-xs text-gray-400 mb-4">All categories combined</p>
          {donutData && (
            <Doughnut data={donutData} options={{
              responsive:true,
              plugins:{
                legend:{ position:"bottom", labels:{ boxWidth:12, font:{ size:11 } } },
              },
              cutout:"65%",
            }}/>
          )}
        </div>
      </div>

      {/* ── Bar chart ── */}
      <div className="bg-white rounded-xl shadow p-5">
        <h2 className="font-semibold text-gray-700 mb-1">Admission vs Alumni Breakdown</h2>
        <p className="text-xs text-gray-400 mb-4">Completed · Failed · Unanswered · Follow-up</p>
        {barData && (
          <Bar data={barData} options={{
            responsive:true,
            plugins:{ legend:{ position:"top" } },
            scales:{ y:{ beginAtZero:true, ticks:{ stepSize:1 } } },
          }}/>
        )}
      </div>

      {/* ── Admission vs Alumni summary cards ── */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Admission */}
        <div className="bg-purple-50 border border-purple-200 rounded-xl p-5">
          <h3 className="font-bold text-purple-700 mb-3">🎓 Admission Summary</h3>
          <div className="grid grid-cols-2 gap-3 text-sm">
            {[
              ["Total Calls",    stats.admission_total],
              ["Completed",      stats.admission_completed],
              ["Failed",         stats.admission_failed],
              ["Unanswered",     stats.admission_unanswered],
              ["Follow-up Due",  stats.admission_needs_followup],
              ["Avg Duration",   stats.admission_avg_duration ? `${stats.admission_avg_duration}s` : "—"],
            ].map(([k,v])=>(
              <div key={k} className="bg-white rounded-lg p-2">
                <p className="text-xs text-gray-400">{k}</p>
                <p className="font-bold text-gray-800">{v}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Alumni */}
        <div className="bg-orange-50 border border-orange-200 rounded-xl p-5">
          <h3 className="font-bold text-orange-700 mb-3">👨‍💼 Alumni Summary</h3>
          <div className="grid grid-cols-2 gap-3 text-sm">
            {[
              ["Total Calls",    stats.alumni_total],
              ["Completed",      stats.alumni_completed],
              ["Failed",         stats.alumni_failed],
              ["Unanswered",     stats.alumni_unanswered],
              ["Follow-up Due",  stats.alumni_needs_followup],
              ["Avg Duration",   stats.alumni_avg_duration ? `${stats.alumni_avg_duration}s` : "—"],
            ].map(([k,v])=>(
              <div key={k} className="bg-white rounded-lg p-2">
                <p className="text-xs text-gray-400">{k}</p>
                <p className="font-bold text-gray-800">{v}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── Recent Calls ── */}
      <div className="bg-white rounded-xl shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-gray-700">Recent Calls</h2>
          <a href="/calls" className="text-xs text-purple-600 hover:underline font-medium">View all →</a>
        </div>
        <CallsTable calls={recentCalls} onViewTranscript={handleViewTranscript} />
      </div>

      {/* Transcript modal */}
      {transcript && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full p-6 max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-gray-800">📄 Call Transcript</h3>
              <button onClick={()=>setTranscript(null)} className="text-gray-400 hover:text-gray-800 text-2xl leading-none">✕</button>
            </div>
            <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono bg-gray-50 rounded-lg p-4 leading-6">
              {transcript.full_transcript}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
