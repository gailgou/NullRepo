import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  Spin, 
  Empty, 
  message,
  Typography,
  Tag
} from 'antd';
import { 
  CheckOutlined, 
  CloseOutlined,
  WalletOutlined,
  UserOutlined
} from '@ant-design/icons';
import { useAuthStore } from '../store';
import { collaborationApi } from '../services/api';

const { Title, Text } = Typography;

const InvitationAccept = () => {
  const { token } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [invitation, setInvitation] = useState(null);
  const [error, setError] = useState(null);
  const { isAuthenticated, user } = useAuthStore();

  useEffect(() => {
    fetchInvitation();
  }, [token]);

  const fetchInvitation = async () => {
    try {
      setLoading(true);
      const response = await collaborationApi.getInvitation(token);
      if (response.data.success) {
        setInvitation(response.data.data.invitation);
      }
    } catch (error) {
      console.error('Failed to fetch invitation:', error);
      const errorMessage = error.response?.data?.message || '邀请链接无效或已过期';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleAccept = async () => {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: { pathname: `/invitation/${token}` } } });
      return;
    }

    try {
      setLoading(true);
      const response = await collaborationApi.acceptInvitation({ token });
      if (response.data.success) {
        message.success('已接受邀请');
        navigate('/dashboard');
      }
    } catch (error) {
      console.error('Failed to accept invitation:', error);
      message.error(error.response?.data?.message || '接受邀请失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDecline = async () => {
    message.info('已拒绝邀请');
    navigate('/login');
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

  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '100vh' 
      }}>
        <Spin size="large" />
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '100vh',
        padding: 20
      }}>
        <Card style={{ maxWidth: 480, width: '100%', textAlign: 'center' }}>
          <Empty
            description={
              <div>
                <Title level={4}>邀请链接无效</Title>
                <Text type="secondary">{error}</Text>
              </div>
            }
          >
            <Button type="primary" onClick={() => navigate('/login')}>
              返回首页
            </Button>
          </Empty>
        </Card>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      padding: '20px'
    }}>
      <Card 
        style={{ 
          width: '100%', 
          maxWidth: 480,
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          borderRadius: '12px'
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <div style={{ 
            fontSize: 56, 
            marginBottom: 16,
            color: '#3b82f6'
          }}>
            👥
          </div>
          <Title level={2} style={{ marginBottom: 8 }}>账本协作邀请</Title>
          <Text type="secondary">有人邀请您加入协作账本</Text>
        </div>

        {invitation && (
          <div style={{ marginBottom: 32 }}>
            <Card 
              size="small"
              style={{ marginBottom: 16 }}
            >
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <div
                  style={{
                    width: 56,
                    height: 56,
                    borderRadius: 12,
                    background: invitation.ledger?.color || '#3b82f6',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginRight: 16,
                    fontSize: 28
                  }}
                >
                  <WalletOutlined style={{ color: '#fff' }} />
                </div>
                <div>
                  <Title level={4} style={{ margin: 0, marginBottom: 4 }}>
                    {invitation.ledger?.name || '账本'}
                  </Title>
                  <Tag color={getPermissionColor(invitation.permission)}>
                    {getPermissionLabel(invitation.permission)}
                  </Tag>
                </div>
              </div>
            </Card>

            <Card size="small">
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <div
                  style={{
                    width: 48,
                    height: 48,
                    borderRadius: '50%',
                    background: '#f0f0f0',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginRight: 12,
                    fontSize: 20
                  }}
                >
                  {invitation.inviter?.avatar ? (
                    <img 
                      src={invitation.inviter.avatar} 
                      alt="avatar" 
                      style={{ width: '100%', height: '100%', borderRadius: '50%' }}
                    />
                  ) : (
                    <UserOutlined />
                  )}
                </div>
                <div>
                  <Text strong>
                    {invitation.inviter?.nickname || invitation.inviter?.username}
                  </Text>
                  <Text type="secondary" style={{ display: 'block', fontSize: 12 }}>
                    邀请您加入协作
                  </Text>
                </div>
              </div>
            </Card>

            {invitation.message && (
              <Card size="small" style={{ marginTop: 16 }}>
                <Text type="secondary" style={{ fontSize: 12 }}>邀请消息：</Text>
                <div style={{ marginTop: 8 }}>
                  <Text>{invitation.message}</Text>
                </div>
              </Card>
            )}
          </div>
        )}

        {isAuthenticated ? (
          <div style={{ display: 'flex', gap: 12 }}>
            <Button 
              type="default" 
              block
              icon={<CloseOutlined />}
              onClick={handleDecline}
            >
              拒绝
            </Button>
            <Button 
              type="primary" 
              block
              icon={<CheckOutlined />}
              onClick={handleAccept}
              loading={loading}
            >
              接受邀请
            </Button>
          </div>
        ) : (
          <div style={{ textAlign: 'center' }}>
            <div style={{ marginBottom: 16 }}>
              <Text type="secondary">
                您需要登录后才能接受邀请
              </Text>
            </div>
            <div style={{ display: 'flex', gap: 12 }}>
              <Button 
                block
                onClick={() => navigate('/register')}
              >
                注册账号
              </Button>
              <Button 
                type="primary" 
                block
                onClick={() => navigate('/login', { 
                  state: { from: { pathname: `/invitation/${token}` } } 
                })}
              >
                登录
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};

export default InvitationAccept;
