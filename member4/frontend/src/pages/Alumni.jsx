import { useState } from "react";
import {
  Chart as ChartJS, ArcElement, BarElement,
  CategoryScale, LinearScale, Tooltip, Legend,
} from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

const ALUMNI = [
  { id:"alm_001", name:"Kavya Reddy",   phone:"+919988776601", graduation_year:2022, degree:"B.Tech Computer Science",       employment_status:"employed",      organization:"TCS",                 designation:"Software Engineer",  salary_range:"5_10lpa",      higher_studies:false, willing_to_mentor:true,  work_location:"Bangalore", last_call:"completed",  last_called:"2026-12-13" },
  { id:"alm_002", name:"Aditya Kumar",  phone:"+919988776602", graduation_year:2021, degree:"B.Tech Electronics",            employment_status:"employed",      organization:"Infosys",             designation:"Systems Analyst",    salary_range:"5_10lpa",      higher_studies:false, willing_to_mentor:false, work_location:"Hyderabad", last_call:"completed",  last_called:"2026-12-12" },
  { id:"alm_003", name:"Meera Joshi",   phone:"+919988776603", graduation_year:2020, degree:"B.Tech Computer Science",       employment_status:"student",       organization:"IIT Madras",          designation:"M.Tech Student",     salary_range:null,           higher_studies:true,  willing_to_mentor:false, work_location:"Chennai",   last_call:"failed",     last_called:"2026-12-11" },
  { id:"alm_004", name:"Ravi Shankar",  phone:"+919988776604", graduation_year:2019, degree:"B.Tech Mechanical Engineering", employment_status:"self_employed", organization:"RaviTech Solutions",  designation:"Founder & CEO",      salary_range:"10_15lpa",     higher_studies:false, willing_to_mentor:true,  work_location:"Pune",      last_call:"completed",  last_called:"2026-12-10" },
  { id:"alm_005", name:"Anjali Menon",  phone:"+919988776605", graduation_year:2023, degree:"B.Tech Computer Science",       employment_status:"employed",      organization:"Wipro",               designation:"Graduate Trainee",   salary_range:"3_5lpa",       higher_studies:false, willing_to_mentor:false, work_location:"Bangalore", last_call:"completed",  last_called:"2026-12-09" },
  { id:"alm_006", name:"Deepak Nair",   phone:"+919988776606", graduation_year:2018, degree:"B.Tech Civil Engineering",      employment_status:"employed",      organization:"L&T Construction",    designation:"Project Engineer",   salary_range:"10_15lpa",     higher_studies:false, willing_to_mentor:true,  work_location:"Mumbai",    last_call:"completed",  last_called:"2026-12-08" },
  { id:"alm_007", name:"Pooja Sharma",  phone:"+919988776607", graduation_year:2022, degree:"B.Tech Electronics",            employment_status:"employed",      organization:"Samsung R&D",         designation:"Design Engineer",    salary_range:"5_10lpa",      higher_studies:false, willing_to_mentor:false, work_location:"Noida",     last_call:"unanswered", last_called:"2026-12-07" },
  { id:"alm_008", name:"Kiran Babu",    phone:"+919988776608", graduation_year:2017, degree:"B.Tech Computer Science",       employment_status:"employed",      organization:"Google India",        designation:"Senior Engineer",    salary_range:"15_plus_lpa",  higher_studies:false, willing_to_mentor:true,  work_location:"Bangalore", last_call:"completed",  last_called:"2026-12-06" },
  { id:"alm_009", name:"Swathi Pillai", phone:"+919988776609", graduation_year:2021, degree:"B.Tech Computer Science",       employment_status:"student",       organization:"NUS Singapore",       designation:"MS Student",         salary_range:null,           higher_studies:true,  willing_to_mentor:false, work_location:"Singapore", last_call:"completed",  last_called:"2026-12-05" },
  { id:"alm_010", name:"Sanjay Patel",  phone:"+919988776610", graduation_year:2020, degree:"B.Tech Mechanical Engineering", employment_status:"unemployed",    organization:null,                  designation:null,                 salary_range:null,           higher_studies:false, willing_to_mentor:false, work_location:null,        last_call:"completed",  last_called:"2026-12-04" },
];

const EMP_COLORS = {
  employed:      "bg-green-100 text-green-700",
  self_employed: "bg-blue-100 text-blue-700",
  student:       "bg-purple-100 text-purple-700",
  unemployed:    "bg-red-100 text-red-700",
  freelancer:    "bg-yellow-100 text-yellow-700",
};
const CALL_COLORS = {
  completed:  "bg-green-100 text-green-700",
  failed:     "bg-red-100 text-red-700",
  unanswered: "bg-yellow-100 text-yellow-700",
};
const SALARY_LABELS = {
  "3_5lpa":"₹3–5 LPA", "5_10lpa":"₹5–10 LPA",
  "10_15lpa":"₹10–15 LPA", "15_plus_lpa":"₹15+ LPA",
  "below_3lpa":"Below ₹3 LPA", "not_disclosed":"Not Disclosed",
};

function ProfileDrawer({ alumni, onClose }) {
  if (!alumni) return null;
  const a = alumni;
  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 z-50 flex justify-end" onClick={onClose}>
      <div className="bg-white w-full max-w-md h-full overflow-y-auto shadow-2xl" onClick={e=>e.stopPropagation()}>
        {/* Header */}
        <div className="bg-orange-500 text-white p-6">
          <div className="flex justify-between items-start">
            <div>
              <div className="w-14 h-14 rounded-full bg-white bg-opacity-20 flex items-center justify-center text-2xl font-bold mb-2">
                {a.name.charAt(0)}
              </div>
              <h3 className="text-xl font-bold">{a.name}</h3>
              <p className="text-sm opacity-80">{a.degree}</p>
              <p className="text-sm opacity-70">Batch of {a.graduation_year}</p>
            </div>
            <button onClick={onClose} className="text-white opacity-70 hover:opacity-100 text-2xl">✕</button>
          </div>
        </div>

        <div className="p-5 space-y-5">
          {/* Contact */}
          <div>
            <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wide mb-2">Contact</h4>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {[["Phone", a.phone], ["Location", a.work_location||"—"], ["Last Called", a.last_called], ["Call Status", a.last_call]].map(([k,v])=>(
                <div key={k} className="bg-gray-50 rounded-lg p-2">
                  <p className="text-xs text-gray-400">{k}</p>
                  <p className="font-semibold text-gray-800">{v}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Employment */}
          <div>
            <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wide mb-2">Employment</h4>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {[
                ["Status",       a.employment_status.replace("_"," ")],
                ["Organization", a.organization||"—"],
                ["Designation",  a.designation||"—"],
                ["Salary Range", a.salary_range ? SALARY_LABELS[a.salary_range]||a.salary_range : "—"],
              ].map(([k,v])=>(
                <div key={k} className="bg-orange-50 rounded-lg p-2">
                  <p className="text-xs text-gray-400">{k}</p>
                  <p className="font-semibold text-gray-800">{v}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Education */}
          <div>
            <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wide mb-2">Education</h4>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {[
                ["Degree",           a.degree],
                ["Graduation Year",  a.graduation_year],
                ["Higher Studies",   a.higher_studies ? "✅ Yes" : "No"],
                ["Willing to Mentor",a.willing_to_mentor ? "✅ Yes" : "No"],
              ].map(([k,v])=>(
                <div key={k} className="bg-purple-50 rounded-lg p-2">
                  <p className="text-xs text-gray-400">{k}</p>
                  <p className="font-semibold text-gray-800">{v}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function Alumni() {
  const [search,     setSearch]     = useState("");
  const [filterEmp,  setFilterEmp]  = useState("all");
  const [filterYear, setFilterYear] = useState("all");
  const [selected,   setSelected]   = useState(null);

  const filtered = ALUMNI.filter(a => {
    if (filterEmp !== "all"  && a.employment_status !== filterEmp)  return false;
    if (filterYear !== "all" && String(a.graduation_year) !== filterYear) return false;
    if (search && !a.name.toLowerCase().includes(search.toLowerCase()) &&
                  !a.organization?.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  // Chart data
  const empCounts = {
    employed:      ALUMNI.filter(a=>a.employment_status==="employed").length,
    self_employed: ALUMNI.filter(a=>a.employment_status==="self_employed").length,
    student:       ALUMNI.filter(a=>a.employment_status==="student").length,
    unemployed:    ALUMNI.filter(a=>a.employment_status==="unemployed").length,
  };
  const donutData = {
    labels: ["Employed","Self-Employed","Student","Unemployed"],
    datasets: [{ data: Object.values(empCounts), backgroundColor:["#22c55e","#3b82f6","#a855f7","#ef4444"], borderWidth:2, borderColor:"#fff" }],
  };

  const salaryGroups = ["3_5lpa","5_10lpa","10_15lpa","15_plus_lpa"];
  const barData = {
    labels: salaryGroups.map(s=>SALARY_LABELS[s]),
    datasets:[{
      label:"Alumni Count",
      data: salaryGroups.map(s=>ALUMNI.filter(a=>a.salary_range===s).length),
      backgroundColor:["#c4b5fd","#a78bfa","#7c3aed","#5b21b6"],
      borderRadius:6,
    }],
  };

  const years = [...new Set(ALUMNI.map(a=>a.graduation_year))].sort((a,b)=>b-a);

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Alumni Records</h1>
        <p className="text-sm text-gray-400">Employment status, higher studies, and mentoring data collected from alumni calls</p>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label:"Total Alumni",    value:ALUMNI.length,                                            color:"text-gray-800",   bg:"bg-white" },
          { label:"Employed",        value:empCounts.employed + empCounts.self_employed,              color:"text-green-600",  bg:"bg-green-50" },
          { label:"Higher Studies",  value:ALUMNI.filter(a=>a.higher_studies).length,                 color:"text-purple-600", bg:"bg-purple-50" },
          { label:"Willing to Mentor",value:ALUMNI.filter(a=>a.willing_to_mentor).length,             color:"text-orange-600", bg:"bg-orange-50" },
        ].map(s=>(
          <div key={s.label} className={`${s.bg} rounded-xl shadow p-5`}>
            <p className="text-xs text-gray-500 font-medium mb-1">{s.label}</p>
            <p className={`text-3xl font-bold ${s.color}`}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-700 mb-1">Employment Status</h2>
          <p className="text-xs text-gray-400 mb-4">Distribution across all alumni</p>
          <Doughnut data={donutData} options={{ responsive:true, cutout:"65%", plugins:{ legend:{ position:"bottom", labels:{ boxWidth:12, font:{ size:11 } } } } }}/>
        </div>
        <div className="bg-white rounded-xl shadow p-5">
          <h2 className="font-semibold text-gray-700 mb-1">Salary Distribution</h2>
          <p className="text-xs text-gray-400 mb-4">Among employed alumni</p>
          <Bar data={barData} options={{ responsive:true, plugins:{ legend:{ display:false } }, scales:{ y:{ beginAtZero:true, ticks:{ stepSize:1 } } } }}/>
        </div>
      </div>

      {/* Filters + Table */}
      <div className="bg-white rounded-xl shadow overflow-hidden">
        {/* Filter bar */}
        <div className="p-4 border-b border-gray-100 flex flex-wrap gap-3 items-center">
          <input type="text" placeholder="🔍 Search name or company…" value={search}
            onChange={e=>setSearch(e.target.value)}
            className="border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-orange-400 w-56"/>
          <select value={filterEmp} onChange={e=>setFilterEmp(e.target.value)}
            className="border rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:ring-2 focus:ring-orange-400">
            <option value="all">All Employment</option>
            <option value="employed">Employed</option>
            <option value="self_employed">Self-Employed</option>
            <option value="student">Student</option>
            <option value="unemployed">Unemployed</option>
          </select>
          <select value={filterYear} onChange={e=>setFilterYear(e.target.value)}
            className="border rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:ring-2 focus:ring-orange-400">
            <option value="all">All Years</option>
            {years.map(y=><option key={y} value={y}>{y}</option>)}
          </select>
          <span className="ml-auto text-sm text-gray-400">{filtered.length} alumni</span>
        </div>

        {/* Table */}
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
            <tr>
              <th className="px-4 py-3 text-left">Name / Batch</th>
              <th className="px-4 py-3 text-left">Degree</th>
              <th className="px-4 py-3 text-left">Employment</th>
              <th className="px-4 py-3 text-left">Organization</th>
              <th className="px-4 py-3 text-left">Salary</th>
              <th className="px-4 py-3 text-left">Mentor</th>
              <th className="px-4 py-3 text-left">Last Call</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {filtered.length === 0 && (
              <tr><td colSpan={7} className="text-center text-gray-400 py-10">No alumni match your filters</td></tr>
            )}
            {filtered.map(a=>(
              <tr key={a.id} onClick={()=>setSelected(a)}
                className="hover:bg-orange-50 cursor-pointer transition-colors">
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-full bg-orange-100 text-orange-600 flex items-center justify-center text-xs font-bold flex-shrink-0">
                      {a.name.charAt(0)}
                    </div>
                    <div>
                      <p className="font-medium text-gray-800">{a.name}</p>
                      <p className="text-xs text-gray-400">Batch {a.graduation_year}</p>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3 text-xs text-gray-500 max-w-[140px]">
                  <span className="truncate block">{a.degree.replace("B.Tech ","")}</span>
                </td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${EMP_COLORS[a.employment_status]||"bg-gray-100 text-gray-600"}`}>
                    {a.employment_status.replace("_"," ")}
                  </span>
                </td>
                <td className="px-4 py-3 text-sm text-gray-700">{a.organization||"—"}</td>
                <td className="px-4 py-3 text-xs text-gray-500">
                  {a.salary_range ? SALARY_LABELS[a.salary_range] : "—"}
                </td>
                <td className="px-4 py-3 text-center">
                  {a.willing_to_mentor ? <span className="text-green-500 font-bold">✓</span> : <span className="text-gray-300">—</span>}
                </td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${CALL_COLORS[a.last_call]||"bg-gray-100 text-gray-500"}`}>
                    {a.last_call}
                  </span>
                  <p className="text-xs text-gray-400 mt-0.5">{a.last_called}</p>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <ProfileDrawer alumni={selected} onClose={()=>setSelected(null)} />
    </div>
  );
}
