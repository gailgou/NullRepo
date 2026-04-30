import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  Form, 
  Input, 
  Avatar, 
  message,
  Typography,
  Tabs,
  List,
  Tag,
  Popconfirm,
  Modal
} from 'antd';
import { 
  UserOutlined, 
  LogoutOutlined,
  MailOutlined,
  TeamOutlined,
  EyeOutlined,
  CheckOutlined,
  CloseOutlined
} from '@ant-design/icons';
import { useAuthStore } from '../store';
import { authApi, collaborationApi } from '../services/api';
import dayjs from 'dayjs';

const { Title, Text } = Typography;
const { TextArea } = Input;

const Profile = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [user, setUser] = useState(null);
  const [pendingInvitations, setPendingInvitations] = useState([]);
  const [profileForm] = Form.useForm();
  const [passwordForm] = Form.useForm();
  const { user: authUser, logout, updateProfile } = useAuthStore();

  useEffect(() => {
    fetchUserProfile();
    fetchPendingInvitations();
  }, []);

  const fetchUserProfile = async () => {
    try {
      const response = await authApi.getCurrentUser();
      if (response.data.success) {
        const userData = response.data.data.user;
        setUser(userData);
        profileForm.setFieldsValue({
          nickname: userData.nickname || '',
          email: userData.email
        });
      }
    } catch (error) {
      console.error('Failed to fetch profile:', error);
      message.error('获取用户信息失败');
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

  const handleUpdateProfile = async () => {
    try {
      const values = await profileForm.validateFields();
      setLoading(true);

      const response = await authApi.updateProfile({
        nickname: values.nickname
      });

      if (response.data.success) {
        const updatedUser = response.data.data.user;
        updateProfile(updatedUser);
        setUser(updatedUser);
        message.success('资料更新成功');
      }
    } catch (error) {
      console.error('Failed to update profile:', error);
      message.error(error.response?.data?.message || '更新失败');
    } finally {
      setLoading(false);
    }
  };

  const handleChangePassword = async () => {
    try {
      const values = await passwordForm.validateFields();
      setLoading(true);

      const response = await authApi.changePassword({
        oldPassword: values.oldPassword,
        newPassword: values.newPassword
      });

      if (response.data.success) {
        message.success('密码修改成功');
        passwordForm.resetFields();
      }
    } catch (error) {
      console.error('Failed to change password:', error);
      message.error(error.response?.data?.message || '密码修改失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAcceptInvitation = async (collaborationId) => {
    try {
      setLoading(true);
      const response = await collaborationApi.acceptInvitation({ token: undefined, collaborationId });
      if (response.data.success) {
        message.success('已接受邀请');
        fetchPendingInvitations();
      }
    } catch (error) {
      console.error('Failed to accept invitation:', error);
      message.error(error.response?.data?.message || '接受邀请失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDeclineInvitation = async (collaborationId) => {
    try {
      setLoading(true);
      await collaborationApi.declineInvitation(collaborationId);
      message.success('已拒绝邀请');
      fetchPendingInvitations();
    } catch (error) {
      console.error('Failed to decline invitation:', error);
      message.error('拒绝邀请失败');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    Modal.confirm({
      title: '确认退出',
      content: '确定要退出登录吗？',
      okText: '确定',
      cancelText: '取消',
      onOk: async () => {
        try {
          await authApi.logout();
        } catch (error) {
          console.error('Logout error:', error);
        } finally {
          logout();
          navigate('/login');
        }
      }
    });
  };

  const getPermissionLabel = (permission) => {
    const labels = {
      read: '只读',
      write: '可编辑',
      admin: '管理员'
    };
    return labels[permission] || permission;
  };

  const getPermissionColor = (permission) => {
    const colors = {
      read: 'default',
      write: 'orange',
      admin: 'purple'
    };
    return colors[permission] || 'default';
  };

  const tabs = [
    {
      key: 'profile',
      label: '个人资料',
      children: (
        <div style={{ maxWidth: 500 }}>
          <div style={{ textAlign: 'center', marginBottom: 32 }}>
            <Avatar 
              size={80} 
              icon={<UserOutlined />}
              src={user?.avatar}
              style={{ marginBottom: 16 }}
            />
            <Title level={4} style={{ margin: 0 }}>
              {user?.nickname || user?.username}
            </Title>
            <Text type="secondary">@{user?.username}</Text>
          </div>

          <Form
            form={profileForm}
            layout="vertical"
          >
            <Form.Item
              name="username"
              label="用户名"
            >
              <Input disabled value={user?.username} />
            </Form.Item>

            <Form.Item
              name="email"
              label="邮箱"
            >
              <Input 
                disabled 
                value={user?.email}
                prefix={<MailOutlined />}
              />
            </Form.Item>

            <Form.Item
              name="nickname"
              label="昵称"
              rules={[
                { max: 50, message: '昵称最多50个字符' }
              ]}
            >
              <Input placeholder="请输入昵称" />
            </Form.Item>

            <Form.Item
              label="注册时间"
            >
              <Input 
                disabled 
                value={user?.createdAt ? dayjs(user.createdAt).format('YYYY-MM-DD HH:mm') : ''}
              />
            </Form.Item>

            <Form.Item
              label="最后登录"
            >
              <Input 
                disabled 
                value={user?.lastLoginAt ? dayjs(user.lastLoginAt).format('YYYY-MM-DD HH:mm') : '首次登录'}
              />
            </Form.Item>

            <Form.Item>
              <Button 
                type="primary" 
                onClick={handleUpdateProfile}
                loading={loading}
              >
                保存修改
              </Button>
            </Form.Item>
          </Form>
        </div>
      )
    },
    {
      key: 'password',
      label: '修改密码',
      children: (
        <div style={{ maxWidth: 500 }}>
          <Form
            form={passwordForm}
            layout="vertical"
          >
            <Form.Item
              name="oldPassword"
              label="原密码"
              rules={[
                { required: true, message: '请输入原密码' }
              ]}
            >
              <Input.Password placeholder="请输入原密码" />
            </Form.Item>

            <Form.Item
              name="newPassword"
              label="新密码"
              rules={[
                { required: true, message: '请输入新密码' },
                { min: 6, message: '密码至少6个字符' },
                { 
                  pattern: /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{6,}$/,
                  message: '密码必须包含字母和数字'
                }
              ]}
              extra="密码至少6位，必须包含字母和数字，可包含特殊字符 @$!%*#?&"
            >
              <Input.Password placeholder="请输入新密码" />
            </Form.Item>

            <Form.Item
              name="confirmPassword"
              label="确认新密码"
              dependencies={['newPassword']}
              rules={[
                { required: true, message: '请确认新密码' },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('newPassword') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('两次输入的密码不一致'));
                  }
                })
              ]}
            >
              <Input.Password placeholder="请再次输入新密码" />
            </Form.Item>

            <Form.Item>
              <Button 
                type="primary" 
                onClick={handleChangePassword}
                loading={loading}
              >
                修改密码
              </Button>
            </Form.Item>
          </Form>
        </div>
      )
    },
    {
      key: 'invitations',
      label: `待处理邀请 (${pendingInvitations.length})`,
      children: (
        <div>
          {pendingInvitations.length > 0 ? (
            <List
              dataSource={pendingInvitations}
              renderItem={(invitation) => (
                <List.Item
                  actions={[
                    <Button 
                      type="primary" 
                      icon={<CheckOutlined />}
                      size="small"
                      onClick={() => handleAcceptInvitation(invitation._id)}
                      loading={loading}
                    >
                      接受
                    </Button>,
                    <Popconfirm
                      title="确定要拒绝这个邀请吗？"
                      onConfirm={() => handleDeclineInvitation(invitation._id)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <Button 
                        danger 
                        icon={<CloseOutlined />}
                        size="small"
                      >
                        拒绝
                      </Button>
                    </Popconfirm>
                  ]}
                >
                  <List.Item.Meta
                    avatar={
                      <div style={{ 
                        width: 48, 
                        height: 48, 
                        borderRadius: 8,
                        background: invitation.ledgerId?.color || '#3b82f6',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: 20
                      }}>
                        <TeamOutlined style={{ color: '#fff' }} />
                      </div>
                    }
                    title={
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <Text strong>{invitation.ledgerId?.name}</Text>
                        <Tag color="gold">待接受</Tag>
                        <Tag color={getPermissionColor(invitation.permission)}>
                          {getPermissionLabel(invitation.permission)}
                        </Tag>
                      </div>
                    }
                    description={
                      <div>
                        <Text type="secondary">
                          由 {invitation.inviterId?.nickname || invitation.inviterId?.username} 邀请
                        </Text>
                        {invitation.message && (
                          <div style={{ marginTop: 4 }}>
                            <Text type="secondary" style={{ fontSize: 12 }}>
                              邀请消息：{invitation.message}
                            </Text>
                          </div>
                        )}
                        <div style={{ marginTop: 4 }}>
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            邀请时间：{dayjs(invitation.createdAt).format('YYYY-MM-DD HH:mm')}
                          </Text>
                        </div>
                      </div>
                    }
                  />
                </List.Item>
              )}
            />
          ) : (
            <Empty description="暂无待处理的邀请" />
          )}
        </div>
      )
    }
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>
            <UserOutlined style={{ marginRight: 8 }} />
            个人中心
          </Title>
        </div>
        <Button 
          danger 
          icon={<LogoutOutlined />}
          onClick={handleLogout}
        >
          退出登录
        </Button>
      </div>

      <Card>
        <Tabs items={tabs} defaultActiveKey="profile" />
      </Card>
    </div>
  );
};

export default Profile;
