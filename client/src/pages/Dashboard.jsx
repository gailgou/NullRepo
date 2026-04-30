import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Card, 
  Row, 
  Col, 
  Statistic, 
  Button, 
  Empty, 
  message,
  Tag,
  Spin,
  List,
  Typography
} from 'antd';
import { 
  WalletOutlined, 
  PlusOutlined, 
  ArrowUpOutlined, 
  ArrowDownOutlined,
  TeamOutlined,
  BookOutlined
} from '@ant-design/icons';
import { useAuthStore, useLedgerStore } from '../store';
import { ledgerApi, transactionApi } from '../services/api';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import dayjs from 'dayjs';

const { Title, Text } = Typography;

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

const Dashboard = () => {
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState(null);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const [categoryStats, setCategoryStats] = useState([]);
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { ledgers, currentLedger, setCurrentLedger } = useLedgerStore();

  useEffect(() => {
    if (currentLedger) {
      fetchStats();
      fetchRecentTransactions();
    }
  }, [currentLedger]);

  const fetchStats = async () => {
    if (!currentLedger) return;
    
    setLoading(true);
    try {
      const startOfMonth = dayjs().startOf('month').format('YYYY-MM-DD');
      const endOfMonth = dayjs().endOf('month').format('YYYY-MM-DD');

      const [statsResponse, categoryResponse] = await Promise.all([
        ledgerApi.getStats(currentLedger._id, {
          startDate: startOfMonth,
          endDate: endOfMonth
        }),
        transactionApi.getCategorySummary(currentLedger._id, {
          startDate: startOfMonth,
          endDate: endOfMonth,
          type: 'expense'
        })
      ]);

      if (statsResponse.data.success) {
        setStats(statsResponse.data.data);
      }

      if (categoryResponse.data.success) {
        setCategoryStats(categoryResponse.data.data.summary || []);
      }
    } catch (error) {
      console.error('Failed to fetch stats:', error);
      message.error('获取统计数据失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchRecentTransactions = async () => {
    if (!currentLedger) return;
    
    try {
      const response = await transactionApi.getTransactions(currentLedger._id, {
        limit: 5
      });

      if (response.data.success) {
        setRecentTransactions(response.data.data.transactions || []);
      }
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    }
  };

  const handleLedgerSelect = (ledger) => {
    setCurrentLedger(ledger);
  };

  const chartData = categoryStats.map((item, index) => ({
    name: item.categoryName,
    value: item.totalAmount,
    fill: COLORS[index % COLORS.length]
  }));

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

  if (ledgers.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Empty
          image={<WalletOutlined style={{ fontSize: 64, color: '#bfbfbf' }} />}
          description={<Title level={4}>暂无账本</Title>}
        >
          <Text type="secondary" style={{ display: 'block', marginBottom: 24 }}>
            创建您的第一个账本，开始记录每一笔收支
          </Text>
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            size="large"
            onClick={() => navigate('/ledgers')}
          >
            创建账本
          </Button>
        </Empty>
      </div>
    );
  }

  return (
    <Spin spinning={loading}>
      <div>
        <div style={{ marginBottom: 24 }}>
          <Title level={3} style={{ marginBottom: 0 }}>
            欢迎回来，{user?.nickname || user?.username} 👋
          </Title>
          <Text type="secondary">
            {dayjs().format('YYYY年MM月DD日 dddd')}
          </Text>
        </div>

        <Row gutter={[16, 16]}>
          <Col xs={24} md={6}>
            <Card 
              size="small"
              style={{ 
                cursor: 'pointer',
                borderColor: currentLedger?.isDefault ? '#3b82f6' : undefined,
                borderWidth: currentLedger?.isDefault ? 2 : 1
              }}
              extra={currentLedger?.isDefault && <Tag color="blue">默认</Tag>}
            >
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <div 
                  style={{ 
                    width: 40, 
                    height: 40, 
                    borderRadius: 8,
                    background: currentLedger?.color || '#3b82f6',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginRight: 12,
                    fontSize: 20
                  }}
                >
                  💰
                </div>
                <div>
                  <Text strong style={{ display: 'block' }}>
                    {currentLedger?.name || '未选择账本'}
                  </Text>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    {currentLedger?.type === 'personal' && '个人账本'}
                    {currentLedger?.type === 'family' && '家庭账本'}
                    {currentLedger?.type === 'business' && '副业/生意'}
                    {currentLedger?.type === 'investment' && '投资账本'}
                    {currentLedger?.type === 'other' && '其他'}
                  </Text>
                </div>
              </div>
            </Card>
          </Col>

          <Col xs={24} sm={8} md={6}>
            <Card>
              <Statistic
                title="本月支出"
                value={stats?.expense || 0}
                precision={2}
                prefix={<ArrowDownOutlined style={{ color: '#ef4444' }} />}
                valueStyle={{ color: '#ef4444' }}
              />
            </Card>
          </Col>

          <Col xs={24} sm={8} md={6}>
            <Card>
              <Statistic
                title="本月收入"
                value={stats?.income || 0}
                precision={2}
                prefix={<ArrowUpOutlined style={{ color: '#10b981' }} />}
                valueStyle={{ color: '#10b981' }}
              />
            </Card>
          </Col>

          <Col xs={24} sm={8} md={6}>
            <Card>
              <Statistic
                title="本月结余"
                value={(stats?.income || 0) - (stats?.expense || 0)}
                precision={2}
                prefix={<WalletOutlined />}
                valueStyle={{ 
                  color: (stats?.income || 0) - (stats?.expense || 0) >= 0 ? '#3b82f6' : '#ef4444' 
                }}
              />
            </Card>
          </Col>
        </Row>

        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={24} lg={14}>
            <Card 
              title="本月支出分类"
              extra={
                <Button 
                  type="link" 
                  size="small"
                  onClick={() => navigate(`/ledgers/${currentLedger?._id}/categories`)}
                >
                  管理分类
                </Button>
              }
            >
              {chartData.length > 0 ? (
                <Row>
                  <Col xs={24} md={12}>
                    <div style={{ height: 250 }}>
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={chartData}
                            cx="50%"
                            cy="50%"
                            innerRadius={40}
                            outerRadius={80}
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
                      dataSource={chartData.slice(0, 6)}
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
                  style={{ margin: '40px 0' }}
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
                  size="small"
                  onClick={() => navigate(`/ledgers/${currentLedger?._id}/transactions`)}
                >
                  查看全部
                </Button>
              }
            >
              {recentTransactions.length > 0 ? (
                <List
                  dataSource={recentTransactions}
                  renderItem={(transaction) => (
                    <List.Item
                      actions={[
                        <Button 
                          type="link" 
                          size="small"
                          onClick={() => navigate(`/ledgers/${currentLedger?._id}/transactions`)}
                        >
                          详情
                        </Button>
                      ]}
                    >
                      <List.Item.Meta
                        avatar={
                          <div 
                            style={{ 
                              fontSize: 24,
                              display: 'flex',
                              alignItems: 'center'
                            }}
                          >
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
                <Empty 
                  description="暂无记账记录" 
                  style={{ margin: '40px 0' }}
                >
                  <Button 
                    type="primary"
                    onClick={() => navigate(`/ledgers/${currentLedger?._id}/transactions`)}
                  >
                    记一笔
                  </Button>
                </Empty>
              )}
            </Card>
          </Col>
        </Row>

        {ledgers.length > 1 && (
          <Card 
            title="我的账本"
            extra={
              <Button 
                type="link"
                icon={<BookOutlined />}
                onClick={() => navigate('/ledgers')}
              >
                管理账本
              </Button>
            }
            style={{ marginTop: 16 }}
          >
            <Row gutter={[16, 16]}>
              {ledgers.filter(l => l._id !== currentLedger?._id).slice(0, 4).map(ledger => (
                <Col xs={12} sm={6} key={ledger._id}>
                  <Card 
                    size="small"
                    hoverable
                    onClick={() => handleLedgerSelect(ledger)}
                    style={{ cursor: 'pointer' }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center' }}>
                      <div 
                        style={{ 
                          width: 36, 
                          height: 36, 
                          borderRadius: 8,
                          background: ledger.color,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          marginRight: 10,
                          fontSize: 16
                        }}
                      >
                        💰
                      </div>
                      <div>
                        <Text strong style={{ display: 'block', fontSize: 13 }}>
                          {ledger.name}
                        </Text>
                        {ledger.isCollaborated && (
                          <Tag icon={<TeamOutlined />} size="small" color="purple">
                            协作
                          </Tag>
                        )}
                      </div>
                    </div>
                  </Card>
                </Col>
              ))}
            </Row>
          </Card>
        )}
      </div>
    </Spin>
  );
};

export default Dashboard;
