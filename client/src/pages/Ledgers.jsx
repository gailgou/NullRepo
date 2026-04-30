import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  List, 
  Tag, 
  Space, 
  Modal, 
  message, 
  Popconfirm, 
  Empty,
  Badge,
  Typography,
  Tooltip
} from 'antd';
import { 
  PlusOutlined, 
  SettingOutlined, 
  DeleteOutlined, 
  TeamOutlined,
  ShareAltOutlined,
  StarFilled,
  StarOutlined,
  EditOutlined,
  FolderOutlined
} from '@ant-design/icons';
import { useLedgerStore } from '../store';
import { ledgerApi } from '../services/api';
import CreateLedgerModal from '../components/CreateLedgerModal';
import EditLedgerModal from '../components/EditLedgerModal';

const { Title, Text } = Typography;

const Ledgers = () => {
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingLedger, setEditingLedger] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { ledgers, currentLedger, setLedgers, setCurrentLedger, removeLedger } = useLedgerStore();

  useEffect(() => {
    fetchLedgers();
  }, []);

  const fetchLedgers = async () => {
    try {
      const response = await ledgerApi.getLedgers({ isArchived: false });
      if (response.data.success) {
        setLedgers(response.data.data.ledgers || []);
      }
    } catch (error) {
      console.error('Failed to fetch ledgers:', error);
      message.error('获取账本列表失败');
    }
  };

  const handleSetDefault = async (ledgerId) => {
    try {
      setLoading(true);
      const response = await ledgerApi.setDefault(ledgerId);
      if (response.data.success) {
        message.success('已设为默认账本');
        fetchLedgers();
      }
    } catch (error) {
      console.error('Failed to set default:', error);
      message.error('设置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (ledgerId) => {
    try {
      setLoading(true);
      await ledgerApi.deleteLedger(ledgerId);
      removeLedger(ledgerId);
      message.success('账本已删除');
    } catch (error) {
      console.error('Failed to delete ledger:', error);
      message.error(error.response?.data?.message || '删除失败');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (ledger) => {
    setEditingLedger(ledger);
    setEditModalVisible(true);
  };

  const handleSelect = (ledger) => {
    setCurrentLedger(ledger);
    navigate(`/ledgers/${ledger._id}`);
  };

  const getTypeIcon = (type) => {
    const icons = {
      personal: '👤',
      family: '👨‍👩‍👧‍👦',
      business: '💼',
      investment: '📈',
      other: '📁'
    };
    return icons[type] || '📁';
  };

  const getTypeLabel = (type) => {
    const labels = {
      personal: '个人账本',
      family: '家庭账本',
      business: '副业/生意',
      investment: '投资账本',
      other: '其他'
    };
    return labels[type] || '其他';
  };

  const ownedLedgers = ledgers.filter(l => l.isOwner);
  const collaboratedLedgers = ledgers.filter(l => !l.isOwner);

  const renderLedgerCard = (ledger) => (
    <Card
      key={ledger._id}
      size="small"
      hoverable
      onClick={() => handleSelect(ledger)}
      style={{ cursor: 'pointer' }}
      extra={
        <Space>
          {ledger.isDefault && <Badge color="#3b82f6" text="默认" />}
          {ledger.isCollaborated && (
            <Tag icon={<TeamOutlined />} color="purple">
              {ledger.userPermission === 'admin' ? '管理员' : 
               ledger.userPermission === 'write' ? '可编辑' : '只读'}
            </Tag>
          )}
        </Space>
      }
      actions={
        ledger.isOwner ? [
          <Tooltip title="设为默认">
            <Button
              type="text"
              icon={ledger.isDefault ? <StarFilled style={{ color: '#fadb14' }} /> : <StarOutlined />}
              onClick={(e) => {
                e.stopPropagation();
                if (!ledger.isDefault) handleSetDefault(ledger._id);
              }}
            />
          </Tooltip>,
          <Tooltip title="分享协作">
            <Button
              type="text"
              icon={<ShareAltOutlined />}
              onClick={(e) => {
                e.stopPropagation();
                navigate(`/ledgers/${ledger._id}/collaborations`);
              }}
            />
          </Tooltip>,
          <Tooltip title="编辑">
            <Button
              type="text"
              icon={<EditOutlined />}
              onClick={(e) => {
                e.stopPropagation();
                handleEdit(ledger);
              }}
            />
          </Tooltip>,
          <Popconfirm
            title="确定要删除这个账本吗？"
            description="删除后，账本内的所有记账记录和分类都将被删除，此操作不可恢复。"
            onConfirm={(e) => {
              e?.stopPropagation();
              handleDelete(ledger._id);
            }}
            okText="确定删除"
            cancelText="取消"
            okButtonProps={{ danger: true }}
          >
            <Tooltip title="删除">
              <Button
                type="text"
                danger
                icon={<DeleteOutlined />}
                onClick={(e) => e.stopPropagation()}
              />
            </Tooltip>
          </Popconfirm>
        ] : [
          <Tooltip title="查看详情">
            <Button
              type="text"
              icon={<SettingOutlined />}
              onClick={(e) => {
                e.stopPropagation();
                navigate(`/ledgers/${ledger._id}`);
              }}
            />
          </Tooltip>
        ]
      }
    >
      <div style={{ display: 'flex', alignItems: 'center' }}>
        <div
          style={{
            width: 48,
            height: 48,
            borderRadius: 12,
            background: ledger.color,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            marginRight: 16,
            fontSize: 24
          }}
        >
          {getTypeIcon(ledger.type)}
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', marginBottom: 4 }}>
            <Title level={5} style={{ margin: 0, marginRight: 8 }}>
              {ledger.name}
            </Title>
          </div>
          <Text type="secondary" style={{ display: 'block', marginBottom: 8 }}>
            {getTypeLabel(ledger.type)}
            {ledger.description && ` · ${ledger.description}`}
          </Text>
          <div style={{ display: 'flex', gap: 24 }}>
            <div>
              <Text type="secondary" style={{ fontSize: 12 }}>总收入</Text>
              <div style={{ color: '#10b981', fontWeight: 500 }}>
                ¥{(ledger.stats?.totalIncome || 0).toFixed(2)}
              </div>
            </div>
            <div>
              <Text type="secondary" style={{ fontSize: 12 }}>总支出</Text>
              <div style={{ color: '#ef4444', fontWeight: 500 }}>
                ¥{(ledger.stats?.totalExpense || 0).toFixed(2)}
              </div>
            </div>
            <div>
              <Text type="secondary" style={{ fontSize: 12 }}>结余</Text>
              <div style={{ 
                color: (ledger.stats?.totalIncome || 0) - (ledger.stats?.totalExpense || 0) >= 0 ? '#3b82f6' : '#ef4444',
                fontWeight: 500 
              }}>
                ¥{((ledger.stats?.totalIncome || 0) - (ledger.stats?.totalExpense || 0)).toFixed(2)}
              </div>
            </div>
            <div>
              <Text type="secondary" style={{ fontSize: 12 }}>记账笔数</Text>
              <div style={{ fontWeight: 500 }}>
                {ledger.stats?.transactionCount || 0} 笔
              </div>
            </div>
          </div>
        </div>
      </div>
    </Card>
  );

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>账本管理</Title>
          <Text type="secondary">
            共 {ledgers.length} 个账本，{ownedLedgers.length} 个自有，{collaboratedLedgers.length} 个协作
          </Text>
        </div>
        <Button 
          type="primary" 
          icon={<PlusOutlined />}
          size="large"
          onClick={() => setCreateModalVisible(true)}
        >
          创建账本
        </Button>
      </div>

      {ownedLedgers.length > 0 && (
        <div style={{ marginBottom: 32 }}>
          <Title level={4} style={{ marginBottom: 16 }}>
            <FolderOutlined style={{ marginRight: 8 }} />
            我的账本 ({ownedLedgers.length})
          </Title>
          <List
            grid={{ gutter: 16, xs: 1, sm: 1, md: 1, lg: 2, xl: 2 }}
            dataSource={ownedLedgers}
            renderItem={renderLedgerCard}
          />
        </div>
      )}

      {collaboratedLedgers.length > 0 && (
        <div>
          <Title level={4} style={{ marginBottom: 16 }}>
            <TeamOutlined style={{ marginRight: 8 }} />
            协作账本 ({collaboratedLedgers.length})
          </Title>
          <List
            grid={{ gutter: 16, xs: 1, sm: 1, md: 1, lg: 2, xl: 2 }}
            dataSource={collaboratedLedgers}
            renderItem={renderLedgerCard}
          />
        </div>
      )}

      {ledgers.length === 0 && (
        <Empty
          image={<FolderOutlined style={{ fontSize: 64, color: '#bfbfbf' }} />}
          description={
            <div>
              <Title level={4}>暂无账本</Title>
              <Text type="secondary">
                创建您的第一个账本，开始记录每一笔收支
              </Text>
            </div>
          }
        >
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={() => setCreateModalVisible(true)}
          >
            创建账本
          </Button>
        </Empty>
      )}

      <CreateLedgerModal
        visible={createModalVisible}
        onClose={() => setCreateModalVisible(false)}
        onSuccess={fetchLedgers}
      />

      <EditLedgerModal
        visible={editModalVisible}
        ledger={editingLedger}
        onClose={() => {
          setEditModalVisible(false);
          setEditingLedger(null);
        }}
        onSuccess={fetchLedgers}
      />
    </div>
  );
};

export default Ledgers;
