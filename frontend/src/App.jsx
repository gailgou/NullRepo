import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './contexts/AuthContext';
import Login from './pages/Login';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import MyRequests from './pages/MyRequests';
import PendingApprovals from './pages/PendingApprovals';
import AllApprovals from './pages/AllApprovals';
import RequestDetail from './pages/RequestDetail';
import CreateRequest from './pages/CreateRequest';
import TemplateManagement from './pages/TemplateManagement';
import UserManagement from './pages/UserManagement';

const ProtectedRoute = ({ children, requireAdmin = false, requireApprover = false }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="flex items-center justify-center h-screen">加载中...</div>;
  }

  if (!user) {
    return <Navigate to="/login" />;
  }

  if (requireAdmin && user.role !== 'admin') {
    return <Navigate to="/" />;
  }

  if (requireApprover && user.role !== 'admin' && user.role !== 'approver') {
    return <Navigate to="/" />;
  }

  return children;
};

function App() {
  const { user } = useAuth();

  return (
    <Routes>
      <Route path="/login" element={!user ? <Login /> : <Navigate to="/" />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="my-requests" element={<MyRequests />} />
        <Route path="my-requests/:id" element={<RequestDetail />} />
        <Route
          path="pending-approvals"
          element={
            <ProtectedRoute requireApprover>
              <PendingApprovals />
            </ProtectedRoute>
          }
        />
        <Route
          path="pending-approvals/:id"
          element={
            <ProtectedRoute requireApprover>
              <RequestDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="all-approvals"
          element={
            <ProtectedRoute requireApprover>
              <AllApprovals />
            </ProtectedRoute>
          }
        />
        <Route
          path="all-approvals/:id"
          element={
            <ProtectedRoute requireApprover>
              <RequestDetail />
            </ProtectedRoute>
          }
        />
        <Route path="create-request" element={<CreateRequest />} />
        <Route
          path="templates"
          element={
            <ProtectedRoute requireAdmin>
              <TemplateManagement />
            </ProtectedRoute>
          }
        />
        <Route
          path="users"
          element={
            <ProtectedRoute requireApprover>
              <UserManagement />
            </ProtectedRoute>
          }
        />
      </Route>
    </Routes>
  );
}

export default App;
