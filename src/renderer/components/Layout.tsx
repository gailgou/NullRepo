import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { path: '/', label: '首页', icon: '🏠' },
    { path: '/hobbies', label: '兴趣圈', icon: '🎯' },
    { path: '/groups', label: '小组', icon: '👥' },
    { path: '/events', label: '活动', icon: '📅' },
  ];

  if (!isAuthenticated) {
    return <>{children}</>;
  }

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <div style={styles.logo}>
          <span style={styles.logoIcon}>🎨</span>
          <span style={styles.logoText}>兴趣圈</span>
        </div>
        
        <nav style={styles.nav}>
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              style={{
                ...styles.navItem,
                ...(location.pathname === item.path ? styles.navItemActive : {})
              }}
            >
              <span style={styles.navIcon}>{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>

        <div style={styles.userArea}>
          <Link to="/create" style={styles.createBtn}>
            <span>✏️</span>
            <span>发布</span>
          </Link>
          
          <div style={styles.userMenu}>
            <Link to="/profile" style={styles.userInfo}>
              <span style={styles.avatar}>{user?.avatar || '👤'}</span>
              <span style={styles.username}>{user?.username}</span>
            </Link>
            <button onClick={handleLogout} style={styles.logoutBtn}>
              退出
            </button>
          </div>
        </div>
      </header>

      <main style={styles.main}>
        {children}
      </main>

      <footer style={styles.footer}>
        <p>兴趣圈 © 2024 - 发现志同道合的人</p>
      </footer>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  container: {
    minHeight: '100vh',
    display: 'flex',
    flexDirection: 'column'
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '0 24px',
    height: '64px',
    backgroundColor: '#fff',
    borderBottom: '1px solid #e8e8e8',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  logo: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    cursor: 'pointer'
  },
  logoIcon: {
    fontSize: '28px'
  },
  logoText: {
    fontSize: '20px',
    fontWeight: 'bold',
    color: '#1890ff'
  },
  nav: {
    display: 'flex',
    gap: '8px'
  },
  navItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '8px 16px',
    borderRadius: '8px',
    color: '#666',
    textDecoration: 'none',
    transition: 'all 0.2s'
  },
  navItemActive: {
    backgroundColor: '#e6f7ff',
    color: '#1890ff'
  },
  navIcon: {
    fontSize: '16px'
  },
  userArea: {
    display: 'flex',
    alignItems: 'center',
    gap: '16px'
  },
  createBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '8px 16px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    textDecoration: 'none',
    fontSize: '14px',
    transition: 'background-color 0.2s'
  },
  userMenu: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },
  userInfo: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    textDecoration: 'none',
    color: '#333'
  },
  avatar: {
    fontSize: '28px'
  },
  username: {
    fontWeight: '500',
    fontSize: '14px'
  },
  logoutBtn: {
    padding: '6px 12px',
    backgroundColor: '#f5f5f5',
    color: '#666',
    borderRadius: '6px',
    fontSize: '13px',
    transition: 'all 0.2s'
  },
  main: {
    flex: 1,
    padding: '24px',
    maxWidth: '1400px',
    margin: '0 auto',
    width: '100%'
  },
  footer: {
    padding: '20px',
    textAlign: 'center',
    color: '#999',
    fontSize: '13px',
    borderTop: '1px solid #e8e8e8',
    backgroundColor: '#fff'
  }
};

export default Layout;
