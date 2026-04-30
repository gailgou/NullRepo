import { useState, useEffect } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Dropdown, Avatar, Button, Badge, theme } from 'antd';
import { 
  DashboardOutlined, 
  BookOutlined, 
  SettingOutlined, 
  UserOutlined,
  LogoutOutlined,
  PlusOutlined,
  BellOutlined,
  WalletOutlined
} from '@ant-design/icons';
import { useAuthStore, useLedgerStore } from '../store';
import { authApi, ledgerApi, collaborationApi } from '../services/api';
import CreateLedgerModal from '../components/CreateLedgerModal';

const { Header, Sider, Content } = Layout;

const LayoutComponent = () => {
  const [collapsed, setCollapsed] = useState(false);
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [pendingInvitations, setPendingInvitations] = useState([]);
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuthStore();
  const { ledgers, currentLedger, setLedgers, setCurrentLedger } = useLedgerStore();
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken();

  useEffect(() => {
    fetchLedgers();
    fetchPendingInvitations();
  }, []);

  const fetchLedgers = async () => {
    try {
      const response = await ledgerApi.getLedgers({ isArchived: false });
      if (response.data.success) {
        const ledgersData = response.data.data.ledgers;
        setLedgers(ledgersData);
        
        if (!currentLedger) {
          const defaultLedger = ledgersData.find(l => l.isDefault) || ledgersData[0];
          if (defaultLedger) {
            setCurrentLedger(defaultLedger);
          }
        }
      }
    } catch (error) {
      console.error('Failed to fetch ledgers:', error);
    }
  };

  const fetchPendingInvitations = async () => {
    try {
      const response = await collaborationApi.getInvitations({ status: 'pending' });
      if (response.data.success) {
        setPendingInvitations(response.data.data.pending || []);
      }
    } catch (error) {
      console.error('Failed to fetch invitations:', error);
    }
  };

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      logout();
      navigate('/login');
    }
  };

  const getSelectedKeys = () => {
    const path = location.pathname;
    if (path === '/dashboard') return ['dashboard'];
    if (path === '/ledgers') return ['ledgers'];
    if (path === '/profile') return ['profile'];
    if (path.startsWith('/ledgers/')) {
      if (path.includes('/transactions')) return ['transactions'];
      if (path.includes('/categories')) return ['categories'];
      if (path.includes('/collaborations')) return ['collaborations'];
      return ['ledger-detail'];
    }
    return ['dashboard'];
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
      onClick: handleLogout,
      danger: true
    }
  ];

  const menuItems = [
    {
      key: 'dashboard',
      icon: <DashboardOutlined />,
      label: '仪表盘',
      onClick: () => navigate('/dashboard')
    },
    {
      key: 'ledgers',
      icon: <BookOutlined />,
      label: '账本管理',
      onClick: () => navigate('/ledgers')
    },
    ...(currentLedger ? [
      {
        type: 'divider',
        key: 'divider-1'
      },
      {
        key: 'current-ledger',
        icon: <WalletOutlined />,
        label: (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: 120 }}>
              {currentLedger.name}
            </span>
          </div>
        ),
        disabled: true,
        style: { background: 'rgba(59, 130, 246, 0.1)', marginBottom: 8 }
      },
      {
        key: 'transactions',
        label: '记账记录',
        onClick: () => navigate(`/ledgers/${currentLedger._id}/transactions`)
      },
      {
        key: 'categories',
        label: '分类管理',
        onClick: () => navigate(`/ledgers/${currentLedger._id}/categories`)
      },
      {
        key: 'collaborations',
        label: '协作成员',
        onClick: () => navigate(`/ledgers/${currentLedger._id}/collaborations`)
      }
    ] : [])
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider 
        trigger={null} 
        collapsible 
        collapsed={collapsed}
        theme="light"
        style={{
          boxShadow: '2px 0 8px rgba(0,0,0,0.08)'
        }}
      >
        <div style={{
          height: 64,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: collapsed ? 20 : 18,
          fontWeight: 'bold',
          color: '#3b82f6',
          borderBottom: '1px solid #f0f0f0'
        }}>
          {collapsed ? '💰' : '💰 账本'}
        </div>
        <Menu
          mode="inline"
          selectedKeys={getSelectedKeys()}
          items={menuItems}
          style={{ borderRight: 0 }}
        />
      </Sider>
      <Layout>
        <Header 
          style={{ 
            padding: '0 24px', 
            background: colorBgContainer,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            {currentLedger && !location.pathname.includes('/ledgers/') && (
              <Button 
                type="primary" 
                icon={<PlusOutlined />}
                onClick={() => navigate(`/ledgers/${currentLedger._id}/transactions`)}
              >
                记一笔
              </Button>
            )}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <Badge count={pendingInvitations.length}>
              <Button 
                type="text" 
                icon={<BellOutlined style={{ fontSize: 18 }} />}
                onClick={() => navigate('/profile')}
              />
            </Badge>
            
            <Dropdown 
              menu={{ items: userMenuItems }}
              placement="bottomRight"
            >
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                cursor: 'pointer',
                padding: '4px 8px',
                borderRadius: 6,
                transition: 'background 0.2s'
              }}>
                <Avatar 
                  icon={<UserOutlined />} 
                  size="small"
                  style={{ marginRight: 8 }}
                />
                <span>{user?.nickname || user?.username}</span>
              </div>
            </Dropdown>
          </div>
        </Header>
        <Content
          style={{
            margin: 24,
            padding: 24,
            background: colorBgContainer,
            borderRadius: borderRadiusLG,
            minHeight: 280,
            overflow: 'auto'
          }}
        >
          <Outlet />
        </Content>
      </Layout>
      
      <CreateLedgerModal
        visible={createModalVisible}
        onClose={() => setCreateModalVisible(false)}
        onSuccess={fetchLedgers}
      />
    </Layout>
  );
};

export default LayoutComponent;
