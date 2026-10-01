import { Navigate } from "react-router-dom";
import { getRole, isLoggedIn } from "../auth";

export default function ProtectedRoute({ role, children }) {
  if (!isLoggedIn()) {
    return <Navigate to="/login" replace />;
  }

  if (getRole() !== role) {
    return <Navigate to={getRole() === "admin" ? "/admin" : "/user"} replace />;
  }

  return children;
}