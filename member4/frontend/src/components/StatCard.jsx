/**
 * StatCard.jsx
 * ------------
 * A simple card that shows one number with a label and color.
 * Used on the Dashboard page.
 *
 * Props:
 *   title    - card heading, e.g. "Total Calls"
 *   value    - the number to display
 *   color    - Tailwind text color class, e.g. "text-blue-600"
 *   bg       - Tailwind bg color class, e.g. "bg-blue-50"
 */
export default function StatCard({ title, value, color = "text-gray-800", bg = "bg-white" }) {
  return (
    <div className={`${bg} rounded-xl shadow p-5 flex flex-col gap-1`}>
      <span className="text-sm text-gray-500 font-medium">{title}</span>
      <span className={`text-3xl font-bold ${color}`}>{value ?? "—"}</span>
    </div>
  );
}
