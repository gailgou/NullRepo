import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Card, 
  Row, 
  Col, 
  Statistic, 
  Button, 
  Tag, 
  Spin, 
  Empty,
  List,
  Typography,
  message
} from 'antd';
import { 
  WalletOutlined, 
  ArrowUpOutlined, 
  ArrowDownOutlined,
  PlusOutlined,
  TeamOutlined,
  FileTextOutlined,
  TagOutlined
} from '@ant-design/icons';
import { useLedgerStore } from '../store';
import { ledgerApi, transactionApi } from '../services/api';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import dayjs from 'dayjs';

const { Title, Text } = Typography;
const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

const LedgerDetail = () => {
  const { ledgerId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [ledger, setLedger] = useState(null);
  const [stats, setStats] = useState(null);
  const [categoryStats, setCategoryStats] = useState([]);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const { currentLedger, setCurrentLedger } = useLedgerStore();

  useEffect(() => {
    fetchLedgerDetail();
  }, [ledgerId]);

  const fetchLedgerDetail = async () => {
    setLoading(true);
    try {
      const response = await ledgerApi.getLedger(ledgerId);
      if (response.data.success) {
        const ledgerData = response.data.data.ledger;
        setLedger(ledgerData);
        
        if (!currentLedger || currentLedger._id !== ledgerId) {
          setCurrentLedger(ledgerData);
        }
      }

      const startOfMonth = dayjs().startOf('month').format('YYYY-MM-DD');
      const endOfMonth = dayjs().endOf('month').format('YYYY-MM-DD');

      const [statsResponse, categoryResponse, transactionsResponse] = await Promise.all([
        ledgerApi.getStats(ledgerId, {
          startDate: startOfMonth,
          endDate: endOfMonth
        }),
        transactionApi.getCategorySummary(ledgerId, {
          startDate: startOfMonth,
          endDate: endOfMonth,
          type: 'expense'
        }),
        transactionApi.getTransactions(ledgerId, { limit: 10 })
      ]);

      if (statsResponse.data.success) {
        setStats(statsResponse.data.data);
      }

      if (categoryResponse.data.success) {
        setCategoryStats(categoryResponse.data.data.summary || []);
      }

      if (transactionsResponse.data.success) {
        setRecentTransactions(transactionsResponse.data.data.transactions || []);
      }
    } catch (error) {
      console.error('Failed to fetch ledger detail:', error);
      message.error('获取账本详情失败');
    } finally {
      setLoading(false);
    }
  };

  const chartData = categoryStats.map((item, index) => ({
    name: item.categoryName,
    value: item.totalAmount,
    fill: COLORS[index % COLORS.length]
  }));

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

  const getCategoryIcon = (category) => {
    if (!category) return '📝';
    const iconMap = {
      'food': '🍜',
      'transport': '🚗',
      'shopping': '🛒',
      'entertainment': '🎮',
      'medical': '💊',
      'education': '📚',
      'house': '🏠',
      'communication': '📱',
      'daily': '🧴',
      'salary': '💰',
      'bonus': '🎁',
      'investment': '📈',
      'side': '💼',
      'other': '📦'
    };
    return iconMap[category.icon] || '📝';
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 100 }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!ledger) {
    return (
      <Empty
        description="账本不存在或您没有权限访问"
      >
        <Button type="primary" onClick={() => navigate('/ledgers')}>
          返回账本列表
        </Button>
      </Empty>
    );
  }

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center' }}>
            <div
              style={{
                width: 56,
                height: 56,
                borderRadius: 16,
                background: ledger.color,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginRight: 16,
                fontSize: 28
              }}
            >
              {getTypeIcon(ledger.type)}
            </div>
            <div>
              <Title level={2} style={{ margin: 0, marginBottom: 4 }}>
                {ledger.name}
                {ledger.isDefault && <Tag color="blue" style={{ marginLeft: 12 }}>默认账本</Tag>}
              </Title>
              <Text type="secondary">
                {ledger.description || '暂无描述'}
              </Text>
              <div style={{ marginTop: 8 }}>
                {ledger.isOwner && (
                  <Tag color="blue">所有者</Tag>
                )}
                {!ledger.isOwner && (
                  <Tag color={ledger.userPermission === 'admin' ? 'purple' : ledger.userPermission === 'write' ? 'orange' : 'green'}>
                    {ledger.userPermission === 'admin' ? '管理员' : 
                     ledger.userPermission === 'write' ? '可编辑' : '只读'}
                  </Tag>
                )}
              </div>
            </div>
          </div>
          <Button 
            type="primary" 
            size="large"
            icon={<PlusOutlined />}
            onClick={() => navigate(`/ledgers/${ledgerId}/transactions`)}
            disabled={!ledger.isOwner && ledger.userPermission === 'read'}
          >
            记一笔
          </Button>
        </div>
      </div>

      <Row gutter={[16, 16]}>
        <Col xs={12} sm={6}>
          <Card>
            <Statistic
              title="总收入"
              value={stats?.income || 0}
              precision={2}
              prefix={<ArrowUpOutlined style={{ color: '#10b981' }} />}
              valueStyle={{ color: '#10b981' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card>
            <Statistic
              title="总支出"
              value={stats?.expense || 0}
              precision={2}
              prefix={<ArrowDownOutlined style={{ color: '#ef4444' }} />}
              valueStyle={{ color: '#ef4444' }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card>
            <Statistic
              title="结余"
              value={(stats?.income || 0) - (stats?.expense || 0)}
              precision={2}
              prefix={<WalletOutlined />}
              valueStyle={{ 
                color: (stats?.income || 0) - (stats?.expense || 0) >= 0 ? '#3b82f6' : '#ef4444' 
              }}
            />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card>
            <Statistic
              title="记账笔数"
              value={stats?.transactionCount || 0}
              suffix="笔"
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={14}>
          <Card 
            title="本月支出分类统计"
            extra={
              <Button 
                type="link" 
                onClick={() => navigate(`/ledgers/${ledgerId}/categories`)}
              >
                管理分类
              </Button>
            }
          >
            {chartData.length > 0 ? (
              <Row>
                <Col xs={24} md={12}>
                  <div style={{ height: 280 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={chartData}
                          cx="50%"
                          cy="50%"
                          innerRadius={50}
                          outerRadius={90}
                          paddingAngle={2}
                          dataKey="value"
                        >
                          {chartData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip 
                          formatter={(value) => `¥${value}`}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </Col>
                <Col xs={24} md={12}>
                  <List
                    size="small"
                    dataSource={chartData.slice(0, 8)}
                    renderItem={(item) => (
                      <List.Item>
                        <div style={{ display: 'flex', alignItems: 'center', width: '100%' }}>
                          <div 
                            style={{ 
                              width: 12, 
                              height: 12, 
                              borderRadius: '50%',
                              background: item.fill,
                              marginRight: 8
                            }}
                          />
                          <span style={{ flex: 1 }}>{item.name}</span>
                          <Text strong>¥{item.value.toFixed(2)}</Text>
                        </div>
                      </List.Item>
                    )}
                  />
                </Col>
              </Row>
            ) : (
              <Empty 
                description="本月暂无支出记录" 
                style={{ margin: '60px 0' }}
              />
            )}
          </Card>
        </Col>

        <Col xs={24} lg={10}>
          <Card 
            title="最近记账"
            extra={
              <Button 
                type="link"
                onClick={() => navigate(`/ledgers/${ledgerId}/transactions`)}
              >
                查看全部
              </Button>
            }
          >
            {recentTransactions.length > 0 ? (
              <List
                dataSource={recentTransactions}
                renderItem={(transaction) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={
                        <div style={{ fontSize: 20 }}>
                          {getCategoryIcon(transaction.categoryId)}
                        </div>
                      }
                      title={
                        <span>
                          {transaction.description || transaction.categoryId?.name}
                          {transaction.type === 'income' && (
                            <Tag color="green" style={{ marginLeft: 8 }}>收入</Tag>
                          )}
                          {transaction.type === 'expense' && (
                            <Tag color="red" style={{ marginLeft: 8 }}>支出</Tag>
                          )}
                        </span>
                      }
                      description={
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {dayjs(transaction.transactionDate).format('MM-DD HH:mm')}
                        </Text>
                      }
                    />
                    <Text 
                      strong 
                      style={{ 
                        fontSize: 16,
                        color: transaction.type === 'income' ? '#10b981' : '#ef4444'
                      }}
                    >
                      {transaction.type === 'income' ? '+' : '-'}{transaction.amount.toFixed(2)}
                    </Text>
                  </List.Item>
                )}
              />
            ) : (
              <Empty description="暂无记账记录" style={{ margin: '60px 0' }} />
            )}
          </Card>
        </Col>
      </Row>

      <Card 
        title="快捷入口"
        style={{ marginTop: 16 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={12} sm={8}>
            <Card 
              hoverable
              onClick={() => navigate(`/ledgers/${ledgerId}/transactions`)}
              style={{ cursor: 'pointer', textAlign: 'center' }}
            >
              <div style={{ fontSize: 32, marginBottom: 8 }}>📝</div>
              <Text strong>记账记录</Text>
            </Card>
          </Col>
          <Col xs={12} sm={8}>
            <Card 
              hoverable
              onClick={() => navigate(`/ledgers/${ledgerId}/categories`)}
              style={{ cursor: 'pointer', textAlign: 'center' }}
            >
              <div style={{ fontSize: 32, marginBottom: 8 }}>🏷️</div>
              <Text strong>分类管理</Text>
            </Card>
          </Col>
          <Col xs={12} sm={8}>
            <Card 
              hoverable
              onClick={() => navigate(`/ledgers/${ledgerId}/collaborations`)}
              style={{ cursor: 'pointer', textAlign: 'center' }}
              disabled={!ledger.isOwner && ledger.userPermission !== 'admin'}
            >
              <div style={{ fontSize: 32, marginBottom: 8 }}>👥</div>
              <Text strong>协作成员</Text>
              {ledger.collaborators && ledger.collaborators.length > 0 && (
                <Tag style={{ marginTop: 8 }}>{ledger.collaborators.length} 位成员</Tag>
              )}
            </Card>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default LedgerDetail;
