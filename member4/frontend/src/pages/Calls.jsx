import { useState } from "react";

const DEMO_CALLS = [
  { call_id:"adm_001", category:"admission", caller_name:"Arjun Sharma",   phone_number:"+919876543201", status:"completed",  attempt_number:1, started_at:"2026-12-15T10:00:00Z", duration_seconds:240, follow_up_required:false,
    details:{ entrance_rank:1200, marks_12th:92.5, board:"CBSE", preferred_course:"Computer Science", student_category:"General", eligible:true } },
  { call_id:"adm_002", category:"admission", caller_name:"Priya Nair",     phone_number:"+919876543202", status:"completed",  attempt_number:1, started_at:"2026-12-15T10:30:00Z", duration_seconds:180, follow_up_required:true,
    details:{ entrance_rank:2800, marks_12th:85.0, board:"State Board", preferred_course:"Electronics", student_category:"OBC", eligible:true } },
  { call_id:"adm_003", category:"admission", caller_name:"Rahul Verma",    phone_number:"+919876543203", status:"unanswered", attempt_number:1, started_at:"2026-12-14T09:00:00Z", duration_seconds:null, follow_up_required:true,
    details:null },
  { call_id:"adm_004", category:"admission", caller_name:"Sneha Patel",    phone_number:"+919876543204", status:"completed",  attempt_number:1, started_at:"2026-12-12T10:00:00Z", duration_seconds:320, follow_up_required:false,
    details:{ entrance_rank:650, marks_12th:96.0, board:"CBSE", preferred_course:"Computer Science", student_category:"EWS", eligible:true } },
  { call_id:"adm_005", category:"admission", caller_name:"Mohammed Khan",  phone_number:"+919876543205", status:"completed",  attempt_number:1, started_at:"2026-12-11T14:00:00Z", duration_seconds:200, follow_up_required:false,
    details:{ entrance_rank:3200, marks_12th:82.1, board:"ICSE", preferred_course:"Civil Engineering", student_category:"OBC", eligible:true } },
  { call_id:"adm_006", category:"admission", caller_name:"Anjali Singh",   phone_number:"+919876543206", status:"failed",     attempt_number:1, started_at:"2026-12-10T09:00:00Z", duration_seconds:null, follow_up_required:true,
    details:null },
  { call_id:"adm_007", category:"admission", caller_name:"Vikram Rajan",   phone_number:"+919876543207", status:"completed",  attempt_number:2, started_at:"2026-12-09T11:00:00Z", duration_seconds:260, follow_up_required:false,
    details:{ entrance_rank:4100, marks_12th:78.5, board:"State Board", preferred_course:"Mechanical Engineering", student_category:"General", eligible:true } },

  { call_id:"alm_001", category:"alumni",    caller_name:"Kavya Reddy",    phone_number:"+919988776601", status:"completed",  attempt_number:1, started_at:"2026-12-13T11:00:00Z", duration_seconds:300, follow_up_required:false,
    details:{ graduation_year:2022, degree:"B.Tech Computer Science", employment_status:"employed", organization:"TCS", designation:"Software Engineer", salary_range:"5_10lpa", higher_studies:false, willing_to_mentor:true } },
  { call_id:"alm_002", category:"alumni",    caller_name:"Aditya Kumar",   phone_number:"+919988776602", status:"completed",  attempt_number:1, started_at:"2026-12-12T14:00:00Z", duration_seconds:240, follow_up_required:false,
    details:{ graduation_year:2021, degree:"B.Tech Electronics", employment_status:"employed", organization:"Infosys", designation:"Systems Analyst", salary_range:"5_10lpa", higher_studies:false, willing_to_mentor:false } },
  { call_id:"alm_003", category:"alumni",    caller_name:"Meera Joshi",    phone_number:"+919988776603", status:"failed",     attempt_number:2, started_at:"2026-12-11T09:00:00Z", duration_seconds:null, follow_up_required:true,
    details:null },
  { call_id:"alm_004", category:"alumni",    caller_name:"Ravi Shankar",   phone_number:"+919988776604", status:"completed",  attempt_number:1, started_at:"2026-12-10T10:00:00Z", duration_seconds:280, follow_up_required:false,
    details:{ graduation_year:2019, degree:"B.Tech Mechanical Engineering", employment_status:"self_employed", organization:"RaviTech Solutions", designation:"Founder", salary_range:"10_15lpa", higher_studies:false, willing_to_mentor:true } },
  { call_id:"alm_005", category:"alumni",    caller_name:"Anjali Menon",   phone_number:"+919988776605", status:"completed",  attempt_number:1, started_at:"2026-12-09T13:00:00Z", duration_seconds:220, follow_up_required:false,
    details:{ graduation_year:2023, degree:"B.Tech Computer Science", employment_status:"employed", organization:"Wipro", designation:"Graduate Trainee", salary_range:"3_5lpa", higher_studies:false, willing_to_mentor:false } },
];

const STATUS_COLORS = {
  completed:   "bg-green-100 text-green-700",
  failed:      "bg-red-100 text-red-700",
  unanswered:  "bg-yellow-100 text-yellow-700",
  in_progress: "bg-blue-100 text-blue-700",
};

function fmt(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("en-IN", { day:"2-digit", month:"short", year:"numeric", hour:"2-digit", minute:"2-digit" });
}
function dur(s) {
  if (!s) return "—";
  return `${Math.floor(s/60)}m ${s%60}s`;
}

function DetailDrawer({ call, onClose }) {
  if (!call) return null;
  const isAdm = call.category === "admission";
  const d     = call.details;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 z-50 flex justify-end" onClick={onClose}>
      <div className="bg-white w-full max-w-md h-full overflow-y-auto shadow-2xl" onClick={e=>e.stopPropagation()}>
        <div className={`p-5 ${isAdm ? "bg-purple-600" : "bg-orange-500"} text-white`}>
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs opacity-75 uppercase tracking-wide mb-1">{call.category} call</p>
              <h3 className="text-xl font-bold">{call.caller_name || "Unknown"}</h3>
              <p className="text-sm opacity-80 mt-0.5">{call.phone_number}</p>
            </div>
            <button onClick={onClose} className="text-white opacity-70 hover:opacity-100 text-2xl leading-none">✕</button>
          </div>
        </div>

        <div className="p-5 space-y-5">
          {/* Call info */}
          <div>
            <h4 className="font-semibold text-gray-700 text-sm mb-2 uppercase tracking-wide">Call Information</h4>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {[
                ["Call ID",        call.call_id],
                ["Status",         call.status],
                ["Date & Time",    fmt(call.started_at)],
                ["Duration",       dur(call.duration_seconds)],
                ["Attempt",        `#${call.attempt_number}`],
                ["Follow-up",      call.follow_up_required ? "⚑ Required" : "No"],
              ].map(([k,v])=>(
                <div key={k} className="bg-gray-50 rounded-lg p-2">
                  <p className="text-xs text-gray-400">{k}</p>
                  <p className="font-semibold text-gray-800">{v}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Collected data */}
          {d && isAdm && (
            <div>
              <h4 className="font-semibold text-gray-700 text-sm mb-2 uppercase tracking-wide">Collected Data — Admission</h4>
              <div className="grid grid-cols-2 gap-2 text-sm">
                {[
                  ["Entrance Rank",    d.entrance_rank],
                  ["12th Marks",       d.marks_12th ? `${d.marks_12th}%` : "—"],
                  ["Board",            d.board],
                  ["Preferred Course", d.preferred_course],
                  ["Category",         d.student_category],
                  ["Eligible",         d.eligible ? "✅ Yes" : "❌ No"],
                ].map(([k,v])=>(
                  <div key={k} className="bg-purple-50 rounded-lg p-2">
                    <p className="text-xs text-gray-400">{k}</p>
                    <p className="font-semibold text-gray-800">{v}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {d && !isAdm && (
            <div>
              <h4 className="font-semibold text-gray-700 text-sm mb-2 uppercase tracking-wide">Collected Data — Alumni</h4>
              <div className="grid grid-cols-2 gap-2 text-sm">
                {[
                  ["Graduation Year",    d.graduation_year],
                  ["Degree",             d.degree],
                  ["Employment",         d.employment_status?.replace("_"," ")],
                  ["Organization",       d.organization || "—"],
                  ["Designation",        d.designation || "—"],
                  ["Salary Range",       d.salary_range?.replace(/_/g," ") || "—"],
                  ["Higher Studies",     d.higher_studies ? "Yes" : "No"],
                  ["Willing to Mentor",  d.willing_to_mentor ? "✅ Yes" : "No"],
                ].map(([k,v])=>(
                  <div key={k} className="bg-orange-50 rounded-lg p-2">
                    <p className="text-xs text-gray-400">{k}</p>
                    <p className="font-semibold text-gray-800">{v}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {!d && (
            <div className="bg-gray-50 rounded-xl p-4 text-center text-gray-400 text-sm">
              No data collected — call was {call.status}
            </div>
          )}

          {/* Sample transcript */}
          {call.status === "completed" && (
            <div>
              <h4 className="font-semibold text-gray-700 text-sm mb-2 uppercase tracking-wide">Transcript Preview</h4>
              <pre className="text-xs bg-gray-900 text-green-300 rounded-xl p-4 whitespace-pre-wrap font-mono leading-5 max-h-48 overflow-y-auto">
{isAdm
  ? `System: Hello! This is ABC College admission helpline.\nCaller: Yes, this is ${call.caller_name}.\nSystem: What is your entrance rank?\nCaller: My rank is ${d?.entrance_rank || "—"}.\nSystem: What percentage in 12th?\nCaller: I scored ${d?.marks_12th || "—"} percent.\nSystem: Which course?\nCaller: I am interested in ${d?.preferred_course || "—"}.\nSystem: ${d?.eligible ? "You are eligible. We will send details shortly." : "Thank you. We will review and contact you."}`
  : `System: Hello! This is ABC College alumni team.\nCaller: Yes, this is ${call.caller_name}.\nSystem: Are you currently employed?\nCaller: Yes, I work at ${d?.organization || "—"} as ${d?.designation || "—"}.\nSystem: What is your salary range?\nCaller: Around ${d?.salary_range?.replace(/_/g," ") || "—"}.\nSystem: Are you pursuing higher studies?\nCaller: ${d?.higher_studies ? "Yes" : "No"}.\nSystem: Thank you for updating your information!`}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function Calls() {
  const [filterCat,    setFilterCat]    = useState("all");
  const [filterStatus, setFilterStatus] = useState("all");
  const [search,       setSearch]       = useState("");
  const [selected,     setSelected]     = useState(null);
  const [page,         setPage]         = useState(1);
  const PER_PAGE = 8;

  const filtered = DEMO_CALLS.filter(c => {
    if (filterCat !== "all"    && c.category !== filterCat) return false;
    if (filterStatus !== "all" && c.status   !== filterStatus) return false;
    if (search && !c.caller_name?.toLowerCase().includes(search.toLowerCase()) &&
                  !c.phone_number.includes(search)) return false;
    return true;
  });

  const pages     = Math.ceil(filtered.length / PER_PAGE);
  const paginated = filtered.slice((page-1)*PER_PAGE, page*PER_PAGE);

  return (
    <div className="p-6 space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Call History</h1>
        <p className="text-sm text-gray-400">All admission and alumni calls — click any row to see full details</p>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl shadow p-4 flex flex-wrap gap-3 items-center">
        <input
          type="text"
          placeholder="🔍 Search name or phone…"
          value={search}
          onChange={e=>{setSearch(e.target.value);setPage(1);}}
          className="border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400 w-56"
        />
        <select value={filterCat} onChange={e=>{setFilterCat(e.target.value);setPage(1);}}
          className="border rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:ring-2 focus:ring-purple-400">
          <option value="all">All Categories</option>
          <option value="admission">🎓 Admission</option>
          <option value="alumni">👨‍💼 Alumni</option>
        </select>
        <select value={filterStatus} onChange={e=>{setFilterStatus(e.target.value);setPage(1);}}
          className="border rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:ring-2 focus:ring-purple-400">
          <option value="all">All Statuses</option>
          <option value="completed">Completed</option>
          <option value="failed">Failed</option>
          <option value="unanswered">Unanswered</option>
        </select>
        <span className="ml-auto text-sm text-gray-400">{filtered.length} calls found</span>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl shadow overflow-hidden">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
            <tr>
              <th className="px-4 py-3 text-left">Name / Phone</th>
              <th className="px-4 py-3 text-left">Category</th>
              <th className="px-4 py-3 text-left">Status</th>
              <th className="px-4 py-3 text-left">Key Info</th>
              <th className="px-4 py-3 text-left">Duration</th>
              <th className="px-4 py-3 text-left">Date</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {paginated.length === 0 && (
              <tr><td colSpan={6} className="text-center text-gray-400 py-10">No calls match your filters</td></tr>
            )}
            {paginated.map(call => (
              <tr key={call.call_id}
                onClick={()=>setSelected(call)}
                className="hover:bg-purple-50 cursor-pointer transition-colors">
                <td className="px-4 py-3">
                  <p className="font-medium text-gray-800">{call.caller_name || "Unknown"}</p>
                  <p className="text-gray-400 text-xs">{call.phone_number}</p>
                </td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${call.category==="admission"?"bg-purple-100 text-purple-700":"bg-orange-100 text-orange-700"}`}>
                    {call.category==="admission" ? "🎓 Admission" : "👨‍💼 Alumni"}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_COLORS[call.status]||"bg-gray-100 text-gray-600"}`}>
                    {call.status}
                  </span>
                  {call.follow_up_required && <span className="ml-1 text-xs text-orange-500">⚑</span>}
                </td>
                <td className="px-4 py-3 text-xs text-gray-500">
                  {call.details && call.category==="admission" &&
                    <span>Rank: <b>{call.details.entrance_rank}</b> · {call.details.preferred_course}</span>}
                  {call.details && call.category==="alumni" &&
                    <span>{call.details.organization} · {call.details.designation}</span>}
                  {!call.details && <span className="text-gray-300">—</span>}
                </td>
                <td className="px-4 py-3 text-gray-500">{dur(call.duration_seconds)}</td>
                <td className="px-4 py-3 text-gray-400 text-xs">{fmt(call.started_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {pages > 1 && (
        <div className="flex gap-2 justify-center">
          {Array.from({length:pages},(_,i)=>i+1).map(p=>(
            <button key={p} onClick={()=>setPage(p)}
              className={`px-3 py-1 rounded-lg text-sm ${page===p?"bg-purple-600 text-white":"bg-white border text-gray-600 hover:bg-gray-50"}`}>
              {p}
            </button>
          ))}
        </div>
      )}

      {/* Detail drawer */}
      <DetailDrawer call={selected} onClose={()=>setSelected(null)} />
    </div>
  );
}
