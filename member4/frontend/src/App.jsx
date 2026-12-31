/**
 * App.jsx
 * -------
 * Root component with routing and sidebar navigation.
 */
import { BrowserRouter, Routes, Route, NavLink, Navigate } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Calls     from "./pages/Calls";
import Alumni    from "./pages/Alumni";
import Demo      from "./pages/Demo";
import Login     from "./pages/Login";

function Sidebar() {
  const name = localStorage.getItem("admin_name") || "Admin";
  const role = localStorage.getItem("admin_role") || "";

  const navClass = ({ isActive }) =>
    `flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${
      isActive ? "bg-purple-600 text-white" : "text-gray-600 hover:bg-gray-100"
    }`;

  return (
    <aside className="w-56 bg-white border-r border-gray-200 flex flex-col min-h-screen">
      <div className="p-5 border-b border-gray-100">
        <p className="font-bold text-gray-800 text-sm">🎓 College Admin</p>
        <p className="text-xs text-gray-400 mt-0.5">Voice Call System</p>
      </div>

      <nav className="p-3 space-y-1 flex-1">
        <NavLink to="/"       end className={navClass}>📊 Dashboard</NavLink>
        <NavLink to="/calls"      className={navClass}>📞 Call History</NavLink>
        <NavLink to="/alumni"     className={navClass}>👨‍💼 Alumni</NavLink>
        <NavLink to="/demo"       className={navClass}>🎬 Live Demo</NavLink>
      </nav>

      <div className="p-4 border-t border-gray-100">
        <p className="text-xs text-gray-700 font-medium">{name}</p>
        <p className="text-xs text-gray-400">{role}</p>
        <button
          onClick={() => { localStorage.clear(); window.location.href = "/login"; }}
          className="mt-2 text-xs text-red-500 hover:underline"
        >
          Sign out
        </button>
      </div>
    </aside>
  );
}

function Layout({ children }) {
  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar />
      <main className="flex-1 overflow-auto">{children}</main>
    </div>
  );
}

function PrivateRoute({ children }) {
  const token = localStorage.getItem("admin_token");
  return token ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/" element={
          <PrivateRoute>
            <Layout><Dashboard /></Layout>
          </PrivateRoute>
        } />
        <Route path="/calls" element={
          <PrivateRoute>
            <Layout><Calls /></Layout>
          </PrivateRoute>
        } />
        <Route path="/demo" element={
          <PrivateRoute>
            <Layout><Demo /></Layout>
          </PrivateRoute>
        } />
        <Route path="/alumni" element={
          <PrivateRoute>
            <Layout><Alumni /></Layout>
          </PrivateRoute>
        } />
      </Routes>
    </BrowserRouter>
  );
}
