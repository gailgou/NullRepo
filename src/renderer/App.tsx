import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './contexts/AuthContext';
import Layout from './components/Layout';
import Login from './pages/Login';
import Register from './pages/Register';
import Home from './pages/Home';
import { Hobbies, HobbyDetail } from './pages/Hobbies';
import { Groups, GroupDetail } from './pages/Groups';
import { Events, EventDetail } from './pages/Events';
import { PostDetail, CreatePost } from './pages/Posts';
import { Profile, CreateGroup, CreateEvent } from './pages/Profile';

const PrivateRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div style={styles.loading}>
        <div style={styles.loadingText}>加载中...</div>
      </div>
    );
  }

  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
};

const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div style={styles.loading}>
        <div style={styles.loadingText}>加载中...</div>
      </div>
    );
  }

  return isAuthenticated ? <Navigate to="/" /> : <>{children}</>;
};

const App: React.FC = () => {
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
        path="/"
        element={
          <PrivateRoute>
            <Layout>
              <Home />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route
        path="/hobbies"
        element={
          <PrivateRoute>
            <Layout>
              <Hobbies />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/hobbies/:id"
        element={
          <PrivateRoute>
            <Layout>
              <HobbyDetail />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route
        path="/groups"
        element={
          <PrivateRoute>
            <Layout>
              <Groups />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/groups/:id"
        element={
          <PrivateRoute>
            <Layout>
              <GroupDetail />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/create-group"
        element={
          <PrivateRoute>
            <Layout>
              <CreateGroup />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route
        path="/events"
        element={
          <PrivateRoute>
            <Layout>
              <Events />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/events/:id"
        element={
          <PrivateRoute>
            <Layout>
              <EventDetail />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/create-event"
        element={
          <PrivateRoute>
            <Layout>
              <CreateEvent />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route
        path="/posts/:id"
        element={
          <PrivateRoute>
            <Layout>
              <PostDetail />
            </Layout>
          </PrivateRoute>
        }
      />
      <Route
        path="/create"
        element={
          <PrivateRoute>
            <Layout>
              <CreatePost />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route
        path="/profile"
        element={
          <PrivateRoute>
            <Layout>
              <Profile />
            </Layout>
          </PrivateRoute>
        }
      />
      
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
};

const styles: Record<string, React.CSSProperties> = {
  loading: {
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    height: '100vh',
    backgroundColor: '#f5f5f5'
  },
  loadingText: {
    fontSize: '18px',
    color: '#666'
  }
};

export default App;
