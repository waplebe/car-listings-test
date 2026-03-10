import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { Container } from "@mui/material";
import LoginPage from "./pages/Login";
import CarsPage from "./pages/Cars";

function RequireAuth({ children }: { children: JSX.Element }) {
  const token = localStorage.getItem("token");
  const location = useLocation();
  if (!token) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  return children;
}

export default function App() {
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/"
          element={
            <RequireAuth>
              <CarsPage />
            </RequireAuth>
          }
        />
      </Routes>
    </Container>
  );
}

