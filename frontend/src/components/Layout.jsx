import React, { useEffect } from 'react';
import { Layout, Menu, Dropdown, Avatar, Badge, notification } from 'antd';
import {
  HomeOutlined,
  FileOutlined,
  ClockCircleOutlined,
  FolderOpenOutlined,
  PlusCircleOutlined,
  SettingOutlined,
  TeamOutlined,
  LogoutOutlined,
  UserOutlined,
  BellOutlined
} from '@ant-design/icons';
import { useAuth } from '../contexts/AuthContext';
import { useSocket } from '../contexts/SocketContext';
import { useNavigate, Outlet, useLocation } from 'react-router-dom';

const { Header, Sider, Content } = Layout;

const AppLayout = () => {
  const { user, logout, isAdmin, isApprover } = useAuth();
  const { approvalUpdates, clearUpdates } = useSocket();
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (approvalUpdates.length > 0) {
      const latestUpdate = approvalUpdates[approvalUpdates.length - 1];
      
      if (latestUpdate.type === 'created') {
        notification.info({
          message: '新的审批申请',
          description: `收到新的审批申请: ${latestUpdate.data.title}`,
          placement: 'topRight'
        });
      } else if (latestUpdate.type === 'updated') {
        const statusMap = {
          'completed': '已通过',
          'rejected': '已驳回'
        };
        notification.info({
          message: '审批状态更新',
          description: `审批 \"${latestUpdate.data.title}\" ${statusMap[latestUpdate.data.status] || '状态已更新'}`,
          placement: 'topRight'
        });
      }
    }
  }, [approvalUpdates]);

  const getMenuItems = () => {
    const items = [
      {
        key: '/',
        icon: <HomeOutlined />,
        label: '首页',
        onClick: () => navigate('/')
      },
      {
        key: '/my-requests',
        icon: <FileOutlined />,
        label: '我的申请',
        onClick: () => navigate('/my-requests')
      },
      {
        key: '/create-request',
        icon: <PlusCircleOutlined />,
        label: '提交申请',
        onClick: () => navigate('/create-request')
      }
    ];

    if (isApprover()) {
      items.splice(2, 0, {
        key: '/pending-approvals',
        icon: <ClockCircleOutlined />,
        label: (
          <span>
            待我审批
            {approvalUpdates.length > 0 && (
              <Badge 
                count={approvalUpdates.length} 
                size="small" 
                style={{ marginLeft: 8 }} 
              />
            )}
          </span>
        ),
        onClick: () => {
          navigate('/pending-approvals');
          clearUpdates();
        }
      });

      items.splice(3, 0, {
        key: '/all-approvals',
        icon: <FolderOpenOutlined />,
        label: '所有审批',
        onClick: () => navigate('/all-approvals')
      });
    }

    if (isApprover()) {
      items.push({
        key: '/users',
        icon: <TeamOutlined />,
        label: '用户管理',
        onClick: () => navigate('/users')
      });
    }

    if (isAdmin()) {
      items.push({
        key: '/templates',
        icon: <SettingOutlined />,
        label: '模板管理',
        onClick: () => navigate('/templates')
      });
    }

    return items;
  };

  const userMenu = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: `${user?.name} (${user?.role})`
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true
    }
  ];

  const handleMenuClick = ({ key }) => {
    if (key === 'logout') {
      logout();
      navigate('/login');
    }
  };

  const getSelectedKey = () => {
    if (location.pathname === '/') return '/';
    const pathParts = location.pathname.split('/');
    return `/${pathParts[1]}`;
  };

  return (
    <Layout className="min-h-screen">
      <Sider theme="dark" width={240}>
        <div className="h-16 flex items-center justify-center text-white text-xl font-bold border-b border-gray-700">
          审批系统
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[getSelectedKey()]}
          items={getMenuItems()}
        />
      </Sider>
      <Layout>
        <Header className="bg-white px-6 flex items-center justify-between shadow-sm">
          <div className="text-gray-600">
            欢迎使用公司审批系统
          </div>
          <div className="flex items-center gap-4">
            {approvalUpdates.length > 0 && (
              <Badge count={approvalUpdates.length} size="small">
                <BellOutlined className="text-xl text-gray-600 cursor-pointer" />
              </Badge>
            )}
            <Dropdown 
              menu={{ items: userMenu, onClick: handleMenuClick }}
              placement="bottomRight"
            >
              <div className="flex items-center gap-2 cursor-pointer hover:bg-gray-100 px-3 py-2 rounded-lg">
                <Avatar icon={<UserOutlined />} />
                <span className="text-gray-700">{user?.name}</span>
              </div>
            </Dropdown>
          </div>
        </Header>
        <Content className="m-6 p-6 bg-white rounded-lg shadow-sm min-h-[calc(100vh-176px)]">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
};

export default AppLayout;
