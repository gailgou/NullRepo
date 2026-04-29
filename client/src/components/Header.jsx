import React from 'react';
import { Layout, Menu, Dropdown, Avatar, Badge } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  TeamOutlined,
  FileTextOutlined,
  BellOutlined,
  MedicineBoxOutlined,
  ShareAltOutlined,
  UserOutlined,
  LogoutOutlined,
  DownOutlined
} from '@ant-design/icons';
import useAuthStore from '../store/authStore';

const { Header: AntHeader } = Layout;

const Header = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuthStore();

  const menuItems = [
    {
      key: '/dashboard',
      icon: <DashboardOutlined />,
      label: '仪表盘'
    },
    {
      key: '/pets',
      icon: <TeamOutlined />,
      label: '宠物管理'
    },
    {
      key: '/daily-records',
      icon: <FileTextOutlined />,
      label: '日常记录'
    },
    {
      key: '/reminders',
      icon: <BellOutlined />,
      label: '提醒管理'
    },
    {
      key: '/medical-records',
      icon: <MedicineBoxOutlined />,
      label: '就医记录'
    },
    {
      key: '/moments',
      icon: <ShareAltOutlined />,
      label: '朋友圈'
    }
  ];

  const handleMenuClick = (e) => {
    navigate(e.key);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人中心',
      onClick: () => navigate('/profile')
    },
    {
      type: 'divider'
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout
    }
  ];

  return (
    <AntHeader
      style={{
        padding: '0 24px',
        background: '#fff',
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.06)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        height: 64
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center' }}>
        <div
          style={{
            fontSize: 20,
            fontWeight: 600,
            color: '#1890ff',
            marginRight: 48
          }}
        >
          🐾 宠物日常管理平台
        </div>
        <Menu
          mode="horizontal"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{
            borderBottom: 'none',
            lineHeight: '64px'
          }}
        />
      </div>
      <div style={{ display: 'flex', alignItems: 'center' }}>
        <Badge count={0} style={{ marginRight: 24 }}>
          <BellOutlined style={{ fontSize: 18, cursor: 'pointer', color: '#666' }} />
        </Badge>
        <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              cursor: 'pointer',
              padding: '4px 12px',
              borderRadius: 8,
              transition: 'background 0.3s'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = '#f5f5f5';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'transparent';
            }}
          >
            <Avatar
              size={32}
              icon={<UserOutlined />}
              src={user?.avatar}
              style={{ marginRight: 8 }}
            />
            <span style={{ marginRight: 8 }}>
              {user?.nickname || user?.username}
            </span>
            <DownOutlined style={{ fontSize: 12 }} />
          </div>
        </Dropdown>
      </div>
    </AntHeader>
  );
};

export default Header;