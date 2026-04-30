import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  List, 
  Tag, 
  Modal, 
  Form, 
  Input, 
  Select, 
  message, 
  Popconfirm,
  Empty,
  Avatar,
  Typography,
  Space,
  Divider
} from 'antd';
import { 
  PlusOutlined, 
  UserOutlined, 
  DeleteOutlined,
  ShareAltOutlined,
  TeamOutlined,
  CheckOutlined,
  CloseOutlined,
  EyeOutlined,
  EditOutlined
} from '@ant-design/icons';
import { useLedgerStore } from '../store';
import { collaborationApi, ledgerApi } from '../services/api';
import dayjs from 'dayjs';

const { Title, Text } = Typography;
const { Option } = Select;

const permissionOptions = [
  { value: 'read', label: '只读', description: '只能查看数据，不能修改' },
  { value: 'write', label: '可编辑', description: '可以记账、修改自己的记录' },
  { value: 'admin', label: '管理员', description: '完全权限，可以管理成员' }
];

const Collaborations = () => {
  const { ledgerId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [collaborations, setCollaborations] = useState([]);
  const [pendingInvitations, setPendingInvitations] = useState([]);
  const [inviteModalVisible, setInviteModalVisible] = useState(false);
  const [form] = Form.useForm();
  const { currentLedger } = useLedgerStore();

  const isOwner = currentLedger?.isOwner;
  const isAdmin = currentLedger?.userPermission === 'admin';
  const canManage = isOwner || isAdmin;

  useEffect(() => {
    fetchCollaborations();
  }, [ledgerId]);

  const fetchCollaborations = async () => {
    try {
      const [collabResponse, inviteResponse] = await Promise.all([
        collaborationApi.getCollaborations(ledgerId),
        collaborationApi.getCollaborations(ledgerId, { status: 'pending' })
      ]);

      if (collabResponse.data.success) {
        const accepted = (collabResponse.data.data.collaborations || []).filter(
          c => c.status === 'accepted'
        );
        setCollaborations(accepted);
      }

      if (inviteResponse.data.success) {
        const pending = (inviteResponse.data.data.collaborations || []).filter(
          c => c.status === 'pending'
        );
        setPendingInvitations(pending);
      }
    } catch (error) {
      console.error('Failed to fetch collaborations:', error);
      message.error('获取协作成员失败');
    }
  };

  const handleInvite = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const response = await collaborationApi.createInvitation(ledgerId, {
        email: values.email,
        permission: values.permission,
        message: values.message || ''
      });

      if (response.data.success) {
        message.success('邀请已发送');
        setInviteModalVisible(false);
        form.resetFields();
        fetchCollaborations();
      }
    } catch (error) {
      console.error('Failed to invite:', error);
      message.error(error.response?.data?.message || '邀请失败');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdatePermission = async (collaborationId, permission) => {
    try {
      setLoading(true);
      const response = await collaborationApi.updatePermission(collaborationId, { permission });
      if (response.data.success) {
        message.success('权限已更新');
        fetchCollaborations();
      }
    } catch (error) {
      console.error('Failed to update permission:', error);
      message.error('更新权限失败');
    } finally {
      setLoading(false);
    }
  };

  const handleRevoke = async (collaborationId) => {
    try {
      setLoading(true);
      await collaborationApi.revokeCollaboration(collaborationId);
      message.success('已撤销权限');
      fetchCollaborations();
    } catch (error) {
      console.error('Failed to revoke:', error);
      message.error('撤销失败');
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async (invitation) => {
    message.info('重新发送邀请功能开发中');
  };

  const getPermissionTag = (permission) => {
    const colors = {
      read: 'default',
      write: 'orange',
      admin: 'purple'
    };
    const labels = {
      read: '只读',
      write: '可编辑',
      admin: '管理员'
    };
    return <Tag color={colors[permission]}>{labels[permission]}</Tag>;
  };

  const renderCollaborator = (collab) => (
    <List.Item
      actions={
        canManage ? [
          <Select
            value={collab.permission}
            onChange={(value) => handleUpdatePermission(collab._id, value)}
            style={{ width: 100 }}
            size="small"
          >
            {permissionOptions.map(opt => (
              <Option key={opt.value} value={opt.value}>
                {opt.label}
              </Option>
            ))}
          </Select>,
          <Popconfirm
            title="确定要撤销该用户的协作权限吗？"
            onConfirm={() => handleRevoke(collab._id)}
            okText="确定"
            cancelText="取消"
          >
            <Button 
              type="text" 
              danger 
              icon={<DeleteOutlined />}
              size="small"
            >
              撤销
            </Button>
          </Popconfirm>
        ] : []
      }
    >
      <List.Item.Meta
        avatar={
          collab.userId?.avatar ? (
            <Avatar src={collab.userId.avatar} size={48} />
          ) : (
            <Avatar size={48} icon={<UserOutlined />} />
          )
        }
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Text strong>{collab.userId?.nickname || collab.userId?.username}</Text>
            {getPermissionTag(collab.permission)}
          </div>
        }
        description={
          <div>
            <Text type="secondary">{collab.userId?.email}</Text>
            <div style={{ marginTop: 4 }}>
              <Text type="secondary" style={{ fontSize: 12 }}>
                由 {collab.inviterId?.nickname || collab.inviterId?.username} 邀请于 
                {dayjs(collab.acceptedAt || collab.createdAt).format('YYYY-MM-DD')}
              </Text>
            </div>
          </div>
        }
      />
    </List.Item>
  );

  const renderPendingInvitation = (invitation) => (
    <List.Item
      actions={
        canManage ? [
          <Button 
            type="link" 
            size="small"
            onClick={() => handleResend(invitation)}
          >
            重发
          </Button>,
          <Popconfirm
            title="确定要撤销这个邀请吗？"
            onConfirm={() => handleRevoke(invitation._id)}
            okText="确定"
            cancelText="取消"
          >
            <Button 
              type="text" 
              danger 
              icon={<CloseOutlined />}
              size="small"
            >
              撤销
            </Button>
          </Popconfirm>
        ] : []
      }
    >
      <List.Item.Meta
        avatar={
          <Avatar size={48} icon={<UserOutlined />} style={{ background: '#ffc53d' }} />
        }
        title={
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Text strong>{invitation.inviteEmail}</Text>
            <Tag color="gold">待接受</Tag>
            {getPermissionTag(invitation.permission)}
          </div>
        }
        description={
          <div>
            {invitation.message && (
              <Text type="secondary" style={{ display: 'block', marginBottom: 4 }}>
                邀请消息：{invitation.message}
              </Text>
            )}
            <Text type="secondary" style={{ fontSize: 12 }}>
              由 {invitation.inviterId?.nickname || invitation.inviterId?.username} 邀请于 
              {dayjs(invitation.createdAt).format('YYYY-MM-DD HH:mm')}
            </Text>
          </div>
        }
      />
    </List.Item>
  );

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>
            <TeamOutlined style={{ marginRight: 8 }} />
            协作成员
          </Title>
          <Text type="secondary">
            邀请他人一起记账，共享账本数据
          </Text>
        </div>
        {canManage && (
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            size="large"
            onClick={() => setInviteModalVisible(true)}
          >
            邀请成员
          </Button>
        )}
      </div>

      {pendingInvitations.length > 0 && (
        <Card 
          title={
            <span>
              待接受的邀请 ({pendingInvitations.length})
            </span>
          }
          style={{ marginBottom: 16 }}
        >
          <List
            dataSource={pendingInvitations}
            renderItem={renderPendingInvitation}
          />
        </Card>
      )}

      <Card 
        title={
          <span>
            协作成员 ({collaborations.length})
          </span>
        }
      >
        <List
          dataSource={collaborations}
          renderItem={renderCollaborator}
          locale={{
            emptyText: (
              <Empty description="暂无协作成员">
                {canManage && (
                  <Button 
                    type="primary"
                    onClick={() => setInviteModalVisible(true)}
                  >
                    邀请第一个成员
                  </Button>
                )}
              </Empty>
            )
          }}
        />
      </Card>

      <Card title="权限说明" style={{ marginTop: 16 }}>
        <List>
          {permissionOptions.map(opt => (
            <List.Item key={opt.value}>
              <List.Item.Meta
                avatar={
                  <div style={{ 
                    width: 32, 
                    height: 32, 
                    borderRadius: '50%',
                    background: opt.value === 'read' ? '#f0f0f0' : 
                                opt.value === 'write' ? '#fff7e6' : '#f9f0ff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: opt.value === 'read' ? '#8c8c8c' : 
                           opt.value === 'write' ? '#fa8c16' : '#722ed1'
                  }}>
                    {opt.value === 'read' && <EyeOutlined />}
                    {opt.value === 'write' && <EditOutlined />}
                    {opt.value === 'admin' && <TeamOutlined />}
                  </div>
                }
                title={<Text strong>{opt.label}</Text>}
                description={opt.description}
              />
            </List.Item>
          ))}
        </List>
      </Card>

      <Modal
        title="邀请成员"
        open={inviteModalVisible}
        onOk={handleInvite}
        onCancel={() => setInviteModalVisible(false)}
        confirmLoading={loading}
        okText="发送邀请"
        cancelText="取消"
        width={520}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            permission: 'read'
          }}
        >
          <Form.Item
            name="email"
            label="邮箱地址"
            rules={[
              { required: true, message: '请输入邮箱地址' },
              { type: 'email', message: '请输入有效的邮箱地址' }
            ]}
            extra="邀请对象将收到包含邀请链接的邀请通知"
          >
            <Input placeholder="请输入邀请对象的邮箱地址" />
          </Form.Item>

          <Form.Item
            name="permission"
            label="权限设置"
            rules={[{ required: true, message: '请选择权限' }]}
          >
            <Select style={{ width: '100%' }} dropdownStyle={{ minWidth: 300 }}>
              {permissionOptions.map(opt => (
                <Option key={opt.value} value={opt.value}>
                  <div style={{ padding: '4px 0' }}>
                    <Text strong>{opt.label}</Text>
                    <div>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        {opt.description}
                      </Text>
                    </div>
                  </div>
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="message"
            label="邀请消息（可选）"
          >
            <Input.TextArea
              rows={3}
              placeholder="添加一些消息让对方知道这是什么邀请..."
              maxLength={200}
              showCount
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Collaborations;
