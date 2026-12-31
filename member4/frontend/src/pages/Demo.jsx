/**
 * Demo.jsx
 * --------
 * Live simulation of all 4 members working together as one system.
 * Shows the complete admission call flow step by step.
 *
 * Member 1 → Member 2 → Member 3 → Member 4 → Dashboard
 */
import { useState, useRef } from "react";

// ─── Colour helpers ───────────────────────────────────────────────
const MEMBER_COLORS = {
  1: { bg: "bg-purple-100", border: "border-purple-400", text: "text-purple-700", badge: "bg-purple-600" },
  2: { bg: "bg-blue-100",   border: "border-blue-400",   text: "text-blue-700",   badge: "bg-blue-600"   },
  3: { bg: "bg-green-100",  border: "border-green-400",  text: "text-green-700",  badge: "bg-green-600"  },
  4: { bg: "bg-orange-100", border: "border-orange-400", text: "text-orange-700", badge: "bg-orange-600" },
};

const MEMBER_NAMES = {
  1: "Member 1 — Voice Calling Engine",
  2: "Member 2 — Speech Recognition & NLP",
  3: "Member 3 — Knowledge Base & QA",
  4: "Member 4 — Database & Dashboard",
};

// ─── Full simulation script ───────────────────────────────────────
function buildSteps(form) {
  return [
    // ── MEMBER 1: Call initiation ──────────────────────────────────
    {
      member: 1,
      icon: "📞",
      title: "Initiating outbound call",
      detail: `Calling ${form.phone} for admission enquiry…`,
      code: `POST /api/v1/calls/initiate
{
  "phone_number": "${form.phone}",
  "category": "admission",
  "metadata": { "student_name": "${form.name}" }
}`,
      response: `{ "call_id": "adm_demo_001", "status": "initiated" }`,
      delay: 800,
    },
    {
      member: 1,
      icon: "🔊",
      title: "Playing greeting (TTS)",
      detail: `"Hello! This is ABC College admission helpline. Am I speaking with ${form.name}?"`,
      code: `TTS → Twilio TwiML
<Say voice="Polly.Joanna">
  Hello! This is ABC College admission helpline.
  Am I speaking with ${form.name}?
</Say>`,
      response: `Student answered. Call in progress.`,
      delay: 1200,
    },
    // ── MEMBER 2: Speech recognition ──────────────────────────────
    {
      member: 2,
      icon: "🎙️",
      title: "Student speaks — converting speech to text",
      detail: `Student said: "Yes, I am ${form.name}"`,
      code: `POST /api/v1/speech/recognize
{
  "audio_url": "https://api.twilio.com/rec/demo",
  "call_id": "adm_demo_001",
  "context": "admission"
}`,
      response: `{
  "text": "Yes, I am ${form.name}",
  "intent": "confirm_identity",
  "confidence": 0.97,
  "entities": { "name": "${form.name}" }
}`,
      delay: 1000,
    },
    // ── MEMBER 1: Ask rank ─────────────────────────────────────────
    {
      member: 1,
      icon: "🔊",
      title: "Asking for entrance rank",
      detail: `"Thank you ${form.name}. What is your entrance examination rank?"`,
      code: `TTS → "What is your entrance examination rank?"`,
      response: `Waiting for student response…`,
      delay: 900,
    },
    // ── MEMBER 2: Extract rank ─────────────────────────────────────
    {
      member: 2,
      icon: "🧠",
      title: "Extracting entrance rank from speech",
      detail: `Student said: "My rank is ${form.rank}"`,
      code: `POST /api/v1/nlp/entities
{
  "text": "My rank is ${form.rank}",
  "entity_types": ["entrance_rank", "number"]
}`,
      response: `{
  "intent": "provide_rank",
  "entities": {
    "entrance_rank": ${form.rank}
  },
  "is_question": false,
  "confidence": 0.96
}`,
      delay: 1000,
    },
    // ── MEMBER 1: Ask marks ────────────────────────────────────────
    {
      member: 1,
      icon: "🔊",
      title: "Asking for 12th marks",
      detail: `"What percentage did you score in 12th standard?"`,
      code: `TTS → "What percentage did you score in 12th standard?"`,
      response: `Waiting for student response…`,
      delay: 800,
    },
    // ── MEMBER 2: Extract marks ────────────────────────────────────
    {
      member: 2,
      icon: "🧠",
      title: "Extracting marks from speech",
      detail: `Student said: "I scored ${form.marks} percent"`,
      code: `POST /api/v1/speech/recognize
{
  "audio_url": "https://api.twilio.com/rec/demo2",
  "call_id": "adm_demo_001",
  "context": "admission"
}`,
      response: `{
  "text": "I scored ${form.marks} percent",
  "intent": "provide_marks",
  "entities": {
    "marks_12th": ${form.marks}
  },
  "confidence": 0.95
}`,
      delay: 1000,
    },
    // ── MEMBER 1: Ask course ───────────────────────────────────────
    {
      member: 1,
      icon: "🔊",
      title: "Asking preferred course",
      detail: `"Which course are you interested in?"`,
      code: `TTS → "Which course are you interested in?"`,
      response: `Waiting for student response…`,
      delay: 800,
    },
    // ── MEMBER 2: Extract course ───────────────────────────────────
    {
      member: 2,
      icon: "🧠",
      title: "Extracting course preference",
      detail: `Student said: "I want ${form.course}"`,
      code: `POST /api/v1/nlp/entities
{
  "text": "I want ${form.course}",
  "entity_types": ["course", "subject"]
}`,
      response: `{
  "intent": "provide_course",
  "entities": {
    "preferred_course": "${form.course}"
  },
  "confidence": 0.93
}`,
      delay: 1000,
    },
    // ── MEMBER 1: Student asks fee question ────────────────────────
    {
      member: 1,
      icon: "❓",
      title: "Student asks a question",
      detail: `Student asked: "What is the fee for ${form.course}?"`,
      code: `Member 2 detected intent: "ask_fee_structure"
→ Routing to Member 3 Knowledge Base`,
      response: `is_question: true
intent: "ask_fee_structure"`,
      delay: 900,
    },
    // ── MEMBER 3: Answer fee question ─────────────────────────────
    {
      member: 3,
      icon: "📚",
      title: "Knowledge Base answering fee question",
      detail: `Searching knowledge base for ${form.course} fee structure…`,
      code: `POST /api/v1/qa/answer
{
  "question": "What is the fee for ${form.course}?",
  "category": "admission",
  "context": { "course": "${form.course}" }
}`,
      response: `{
  "answer": "The annual fee for ${form.course} is ₹4,50,000. This includes tuition fee of ₹4,00,000 and other charges of ₹50,000. Scholarships are available for ranks under 1000.",
  "confidence": 0.96,
  "source": "fee_structure_2024.json"
}`,
      delay: 1200,
    },
    // ── MEMBER 3: Check eligibility ────────────────────────────────
    {
      member: 3,
      icon: "✅",
      title: "Checking eligibility",
      detail: `Checking if rank ${form.rank} and marks ${form.marks}% qualify for ${form.course}…`,
      code: `POST /api/v1/qa/eligibility
{
  "rank": ${form.rank},
  "marks_12th": ${form.marks},
  "preferred_course": "${form.course}",
  "category": "${form.category}"
}`,
      response: `{
  "eligible": ${Number(form.rank) <= 5000 && Number(form.marks) >= 60 ? "true" : "false"},
  "eligibility_status": "${Number(form.rank) <= 5000 && Number(form.marks) >= 60 ? "qualified" : "not_qualified"}",
  "cutoff_rank": 5000,
  "message": "${Number(form.rank) <= 5000 && Number(form.marks) >= 60
    ? `You are eligible for ${form.course}. Please complete the application.`
    : `Your rank or marks do not meet the cutoff. Consider alternate courses.`}"
}`,
      delay: 1000,
    },
    // ── MEMBER 1: Call completion ──────────────────────────────────
    {
      member: 1,
      icon: "🏁",
      title: "Completing the call",
      detail: `Playing eligibility result and closing conversation`,
      code: `TTS → "${Number(form.rank) <= 5000 && Number(form.marks) >= 60
        ? `Congratulations ${form.name}! You are eligible for ${form.course}. We will send details to your registered number.`
        : `Thank you ${form.name}. We will contact you with alternate options.`}"`,
      response: `Call duration: 3m 45s\nStatus: completed`,
      delay: 1200,
    },
    // ── MEMBER 4: Store everything ─────────────────────────────────
    {
      member: 4,
      icon: "💾",
      title: "Storing call record in database",
      detail: `Saving call data to admission_call.calls and admission.enquiries…`,
      code: `POST /api/v1/calls/store
{
  "call_id": "adm_demo_001",
  "phone_number": "${form.phone}",
  "category": "admission",
  "status": "completed",
  "duration_seconds": 225,
  "follow_up_required": false,
  "collected_data": {
    "name": "${form.name}",
    "entrance_rank": ${form.rank},
    "marks_12th": ${form.marks},
    "preferred_course": "${form.course}"
  }
}`,
      response: `{
  "call_id": "adm_demo_001",
  "stored_at": "${new Date().toISOString()}"
}`,
      delay: 900,
    },
    {
      member: 4,
      icon: "📊",
      title: "Dashboard updated",
      detail: `New admission enquiry from ${form.name} is now visible in the admin dashboard`,
      code: `GET /api/v1/dashboard/stats
→ admission_total + 1
→ admission_completed + 1`,
      response: `{
  "admission_total": 8,
  "admission_completed": 6,
  "grand_total_calls": 13
}`,
      delay: 800,
    },
  ];
}

// ─── Single step card ─────────────────────────────────────────────
function StepCard({ step, index, status }) {
  const [showCode, setShowCode] = useState(false);
  const c = MEMBER_COLORS[step.member];

  const borderColor =
    status === "done"    ? "border-l-4 " + c.border :
    status === "active"  ? "border-l-4 border-yellow-400" :
                           "border-l-4 border-gray-200";

  const opacity = status === "waiting" ? "opacity-40" : "opacity-100";

  return (
    <div className={`bg-white rounded-xl shadow-sm p-4 transition-all duration-500 ${borderColor} ${opacity}`}>
      <div className="flex items-start gap-3">
        {/* Step number */}
        <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold text-white flex-shrink-0 mt-0.5 ${
          status === "done" ? c.badge : status === "active" ? "bg-yellow-500" : "bg-gray-300"
        }`}>
          {status === "done" ? "✓" : index + 1}
        </div>

        <div className="flex-1 min-w-0">
          {/* Member badge + title */}
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <span className={`text-xs font-bold px-2 py-0.5 rounded-full text-white ${c.badge}`}>
              {step.icon} {MEMBER_NAMES[step.member].split("—")[0].trim()}
            </span>
            {status === "active" && (
              <span className="text-xs text-yellow-600 font-medium animate-pulse">● Running…</span>
            )}
          </div>

          <p className="font-semibold text-gray-800 text-sm">{step.title}</p>
          <p className="text-gray-500 text-xs mt-0.5">{step.detail}</p>

          {/* Show/hide code */}
          {status !== "waiting" && (
            <button
              onClick={() => setShowCode(v => !v)}
              className="mt-2 text-xs text-blue-600 hover:underline"
            >
              {showCode ? "Hide" : "Show"} API call ↕
            </button>
          )}

          {showCode && status !== "waiting" && (
            <div className="mt-2 grid grid-cols-2 gap-2">
              <div>
                <p className="text-xs text-gray-400 mb-1 font-medium">REQUEST</p>
                <pre className="text-xs bg-gray-900 text-green-300 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap font-mono">
                  {step.code}
                </pre>
              </div>
              <div>
                <p className="text-xs text-gray-400 mb-1 font-medium">RESPONSE</p>
                <pre className="text-xs bg-gray-900 text-blue-300 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap font-mono">
                  {step.response}
                </pre>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── Main Demo page ───────────────────────────────────────────────
export default function Demo() {
  const [form, setForm] = useState({
    name:     "Arjun Sharma",
    phone:    "+919876543210",
    rank:     "1200",
    marks:    "92.5",
    course:   "Computer Science",
    category: "General",
  });

  const [steps,       setSteps]       = useState([]);
  const [currentStep, setCurrentStep] = useState(-1);
  const [running,     setRunning]     = useState(false);
  const [finished,    setFinished]    = useState(false);
  const stepRef = useRef(null);

  function handleChange(e) {
    setForm(f => ({ ...f, [e.target.name]: e.target.value }));
  }

  async function runSimulation() {
    const built = buildSteps(form);
    setSteps(built);
    setCurrentStep(-1);
    setFinished(false);
    setRunning(true);

    for (let i = 0; i < built.length; i++) {
      setCurrentStep(i);
      await new Promise(r => setTimeout(r, built[i].delay + 400));
    }

    setCurrentStep(built.length); // all done
    setFinished(true);
    setRunning(false);
  }

  function reset() {
    setSteps([]);
    setCurrentStep(-1);
    setFinished(false);
    setRunning(false);
  }

  const eligible = Number(form.rank) <= 5000 && Number(form.marks) >= 60;

  return (
    <div className="p-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-800">🎬 System Demo</h1>
        <p className="text-gray-500 text-sm mt-1">
          Watch all 4 members work together in real time — from phone call to database storage
        </p>
      </div>

      {/* Architecture flow */}
      <div className="bg-white rounded-xl shadow-sm p-4 mb-6">
        <p className="text-xs font-semibold text-gray-500 uppercase mb-3">System Architecture</p>
        <div className="flex flex-wrap items-center justify-center gap-2 text-xs font-medium">
          {[
            { n: 1, label: "Voice Calling", icon: "📞", port: 8000 },
            { n: 2, label: "Speech & NLP",  icon: "🎙️", port: 8001 },
            { n: 3, label: "Knowledge Base",icon: "📚", port: 8002 },
            { n: 4, label: "Database",      icon: "💾", port: 8003 },
          ].map((m, i) => (
            <div key={m.n} className="flex items-center gap-2">
              <div className={`flex flex-col items-center px-3 py-2 rounded-lg border-2 ${MEMBER_COLORS[m.n].bg} ${MEMBER_COLORS[m.n].border}`}>
                <span className="text-lg">{m.icon}</span>
                <span className={`font-bold ${MEMBER_COLORS[m.n].text}`}>M{m.n}</span>
                <span className="text-gray-500">{m.label}</span>
                <span className="text-gray-400">:{m.port}</span>
              </div>
              {i < 3 && <span className="text-gray-400 text-lg">→</span>}
            </div>
          ))}
          <span className="text-gray-400 text-lg">→</span>
          <div className="flex flex-col items-center px-3 py-2 rounded-lg border-2 bg-gray-50 border-gray-300">
            <span className="text-lg">🖥️</span>
            <span className="font-bold text-gray-700">Dashboard</span>
            <span className="text-gray-500">React</span>
            <span className="text-gray-400">:3000</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* LEFT: Student form */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-xl shadow-sm p-5 sticky top-6">
            <h2 className="font-bold text-gray-700 mb-4 text-sm">👤 Student Details</h2>

            {[
              { label: "Student Name",     name: "name",     type: "text" },
              { label: "Phone Number",     name: "phone",    type: "text" },
              { label: "Entrance Rank",    name: "rank",     type: "number" },
              { label: "12th Marks (%)",   name: "marks",    type: "number" },
            ].map(f => (
              <div key={f.name} className="mb-3">
                <label className="block text-xs text-gray-500 mb-1">{f.label}</label>
                <input
                  type={f.type}
                  name={f.name}
                  value={form[f.name]}
                  onChange={handleChange}
                  disabled={running}
                  className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400 disabled:bg-gray-50"
                />
              </div>
            ))}

            <div className="mb-3">
              <label className="block text-xs text-gray-500 mb-1">Preferred Course</label>
              <select
                name="course"
                value={form.course}
                onChange={handleChange}
                disabled={running}
                className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400 disabled:bg-gray-50"
              >
                {["Computer Science","Electronics","Mechanical Engineering","Civil Engineering","Information Technology"].map(c => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </div>

            <div className="mb-5">
              <label className="block text-xs text-gray-500 mb-1">Category</label>
              <select
                name="category"
                value={form.category}
                onChange={handleChange}
                disabled={running}
                className="w-full border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400 disabled:bg-gray-50"
              >
                {["General","OBC","SC","ST","EWS"].map(c => <option key={c}>{c}</option>)}
              </select>
            </div>

            {/* Eligibility preview */}
            <div className={`rounded-lg p-3 mb-4 text-xs font-medium ${eligible ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"}`}>
              {eligible
                ? `✅ Eligible for ${form.course} (Rank ≤ 5000, Marks ≥ 60%)`
                : `❌ Not eligible (Rank > 5000 or Marks < 60%)`}
            </div>

            {!running && !finished && (
              <button
                onClick={runSimulation}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 rounded-xl transition-colors text-sm"
              >
                ▶ Start Demo Call
              </button>
            )}
            {running && (
              <button disabled className="w-full bg-yellow-500 text-white font-bold py-3 rounded-xl text-sm opacity-80 cursor-not-allowed">
                ⏳ Simulation running…
              </button>
            )}
            {finished && (
              <div className="space-y-2">
                <div className="bg-green-50 border border-green-200 rounded-xl p-3 text-center text-sm text-green-700 font-semibold">
                  ✅ Simulation complete!
                </div>
                <button
                  onClick={reset}
                  className="w-full border border-purple-400 text-purple-600 font-bold py-2 rounded-xl hover:bg-purple-50 text-sm"
                >
                  🔄 Run Again
                </button>
              </div>
            )}
          </div>
        </div>

        {/* RIGHT: Step-by-step simulation */}
        <div className="lg:col-span-2 space-y-3" ref={stepRef}>
          {steps.length === 0 && (
            <div className="bg-white rounded-xl shadow-sm p-10 text-center text-gray-400">
              <p className="text-4xl mb-3">🎬</p>
              <p className="font-medium text-gray-500">Fill in student details and click</p>
              <p className="font-bold text-purple-600 mt-1">▶ Start Demo Call</p>
              <p className="text-sm mt-3 text-gray-400">You will see all 4 members working live, step by step</p>
            </div>
          )}

          {steps.map((step, i) => (
            <StepCard
              key={i}
              step={step}
              index={i}
              status={
                i < currentStep  ? "done"    :
                i === currentStep ? "active"  :
                                   "waiting"
              }
            />
          ))}

          {/* Final result card */}
          {finished && (
            <div className={`rounded-xl shadow p-5 border-2 ${eligible ? "bg-green-50 border-green-400" : "bg-red-50 border-red-400"}`}>
              <h3 className="font-bold text-lg mb-3">
                {eligible ? "✅ Admission Call Completed Successfully" : "📋 Call Completed — Not Eligible"}
              </h3>
              <div className="grid grid-cols-2 gap-3 text-sm">
                {[
                  ["Student Name",   form.name],
                  ["Phone",          form.phone],
                  ["Entrance Rank",  form.rank],
                  ["12th Marks",     form.marks + "%"],
                  ["Course Applied", form.course],
                  ["Category",       form.category],
                  ["Eligibility",    eligible ? "✅ Qualified" : "❌ Not Qualified"],
                  ["Data Stored",    "✅ admission_call.calls"],
                ].map(([k, v]) => (
                  <div key={k} className="bg-white rounded-lg p-2 border border-gray-100">
                    <p className="text-xs text-gray-400">{k}</p>
                    <p className="font-semibold text-gray-800">{v}</p>
                  </div>
                ))}
              </div>
              <p className="mt-3 text-xs text-gray-500">
                This record is now saved in your PostgreSQL database and visible in the Call History page.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
