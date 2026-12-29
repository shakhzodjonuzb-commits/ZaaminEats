import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AppProvider, useApp } from "./context/AppContext";
import { AuthModal } from "./components/AuthModal";
import { CustomerApp } from "./pages/customer/CustomerApp";
import { RestaurantApp } from "./pages/restaurant/RestaurantApp";
import { CourierApp } from "./pages/courier/CourierApp";
import { AdminApp } from "./pages/admin/AdminApp";

const AppRoutes: React.FC = () => {
  const { authOpen, setAuthOpen } = useApp();
  return (
    <>
      <Routes>
        <Route path="/" element={<CustomerApp />} />
        <Route path="/restaurant/*" element={<RestaurantApp />} />
        <Route path="/courier/*" element={<CourierApp />} />
        <Route path="/admin/*" element={<AdminApp />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <AuthModal open={authOpen} onClose={() => setAuthOpen(false)} />
    </>
  );
};

export const App: React.FC = () => (
  <BrowserRouter>
    <AppProvider>
      <AppRoutes />
    </AppProvider>
  </BrowserRouter>
);

export default App;
