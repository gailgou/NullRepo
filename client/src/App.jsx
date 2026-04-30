import { useEffect, useState } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { Spin } from 'antd';
import { useAuthStore } from './store';
import { authApi } from './services/api';

import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Ledgers from './pages/Ledgers';
import LedgerDetail from './pages/LedgerDetail';
import Transactions from './pages/Transactions';
import Categories from './pages/Categories';
import Collaborations from './pages/Collaborations';
import InvitationAccept from './pages/InvitationAccept';
import Profile from './pages/Profile';
import Layout from './components/Layout';

const PrivateRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
};

const PublicRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

function App() {
  const [isLoading, setIsLoading] = useState(true);
  const { setUser, logout, isAuthenticated } = useAuthStore();

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const response = await authApi.checkAuth();
        if (response.data.data?.isAuthenticated) {
          try {
            const userResponse = await authApi.getCurrentUser();
            if (userResponse.data.success) {
              setUser(userResponse.data.data.user);
            }
          } catch {
            logout();
          }
        } else if (isAuthenticated) {
          logout();
        }
      } catch (error) {
        console.error('Auth check failed:', error);
      } finally {
        setIsLoading(false);
      }
    };

    checkAuth();
  }, [setUser, logout, isAuthenticated]);

  if (isLoading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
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
        path="/invitation/:token" 
        element={<InvitationAccept />} 
      />
      
      <Route 
        path="/" 
        element={
          <PrivateRoute>
            <Layout />
          </PrivateRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="ledgers" element={<Ledgers />} />
        <Route path="ledgers/:ledgerId" element={<LedgerDetail />} />
        <Route path="ledgers/:ledgerId/transactions" element={<Transactions />} />
        <Route path="ledgers/:ledgerId/categories" element={<Categories />} />
        <Route path="ledgers/:ledgerId/collaborations" element={<Collaborations />} />
        <Route path="profile" element={<Profile />} />
      </Route>

      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

export default App;
