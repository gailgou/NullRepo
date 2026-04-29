import React, { useEffect } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Layout, message } from 'antd';
import useAuthStore from './store/authStore';
import Header from './components/Header';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Pets from './pages/Pets';
import DailyRecords from './pages/DailyRecords';
import Reminders from './pages/Reminders';
import MedicalRecords from './pages/MedicalRecords';
import Moments from './pages/Moments';
import Profile from './pages/Profile';

const { Content } = Layout;

const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
};

const PublicRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  const location = useLocation();
  const from = location.state?.from?.pathname || '/dashboard';

  if (isAuthenticated) {
    return <Navigate to={from} replace />;
  }

  return children;
};

function App() {
  const { isAuthenticated } = useAuthStore();
  const location = useLocation();

  useEffect(() => {
    message.config({
      top: 50,
      duration: 3,
      maxCount: 3
    });
  }, []);

  const isAuthPage = ['/login', '/register'].includes(location.pathname);

  return (
    <Layout style={{ minHeight: '100vh' }}>
      {isAuthenticated && !isAuthPage && <Header />}
      <Content
        style={{
          padding: isAuthenticated && !isAuthPage ? '24px' : '0',
          background: '#f0f2f5'
        }}
      >
        <Routes>
          <Route
            path="/login"
            element={
              <PublicRoute>
                <Login />
              </PublicRoute>
            }
          />
          <Route
            path="/register"
            element={
              <PublicRoute>
                <Register />
              </PublicRoute>
            }
          />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/pets"
            element={
              <ProtectedRoute>
                <Pets />
              </ProtectedRoute>
            }
          />
          <Route
            path="/daily-records"
            element={
              <ProtectedRoute>
                <DailyRecords />
              </ProtectedRoute>
            }
          />
          <Route
            path="/reminders"
            element={
              <ProtectedRoute>
                <Reminders />
              </ProtectedRoute>
            }
          />
          <Route
            path="/medical-records"
            element={
              <ProtectedRoute>
                <MedicalRecords />
              </ProtectedRoute>
            }
          />
          <Route
            path="/moments"
            element={
              <ProtectedRoute>
                <Moments />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />
          <Route
            path="/"
            element={
              isAuthenticated ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <Navigate to="/login" replace />
              )
            }
          />
        </Routes>
      </Content>
    </Layout>
  );
}

export default App;