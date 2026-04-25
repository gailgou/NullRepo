import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, List, Tag, Button } from 'antd';
import {
  FileTextOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  PlusOutlined
} from '@ant-design/icons';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const statusMap = {
  pending: { text: '审批中', color: 'orange' },
  approved: { text: '已通过', color: 'green' },
  rejected: { text: '已驳回', color: 'red' },
  completed: { text: '已完成', color: 'blue' }
};

const Dashboard = () => {
  const [stats, setStats] = useState({
    pending: 0,
    completed: 0,
    rejected: 0,
    total: 0
  });
  const [recentRequests, setRecentRequests] = useState([]);
  const [pendingForMe, setPendingForMe] = useState([]);
  const { isApprover } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchStats();
    fetchRecentRequests();
    if (isApprover()) {
      fetchPendingForMe();
    }
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/approvals/my-requests');
      const requests = response.data;
      
      setStats({
        pending: requests.filter(r => r.status === 'pending').length,
        completed: requests.filter(r => r.status === 'completed').length,
        rejected: requests.filter(r => r.status === 'rejected').length,
        total: requests.length
      });
    } catch (error) {
      console.error('获取统计数据失败:', error);
    }
  };

  const fetchRecentRequests = async () => {
    try {
      const response = await axios.get('/api/approvals/my-requests');
      setRecentRequests(response.data.slice(0, 5));
    } catch (error) {
      console.error('获取最近申请失败:', error);
    }
  };

  const fetchPendingForMe = async () => {
    try {
      const response = await axios.get('/api/approvals/pending-approvals');
      setPendingForMe(response.data.slice(0, 5));
    } catch (error) {
      console.error('获取待审批失败:', error);
    }
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">首页</h1>
        <Button 
          type="primary" 
          icon={<PlusOutlined />}
          onClick={() => navigate('/create-request')}
        >
          提交新申请
        </Button>
      </div>

      <Row gutter={16} className="mb-6">
        <Col span={6}>
          <Card>
            <Statistic
              title="待审批"
              value={stats.pending}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已完成"
              value={stats.completed}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已驳回"
              value={stats.rejected}
              prefix={<CloseCircleOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="总申请数"
              value={stats.total}
              prefix={<FileTextOutlined />}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col span={isApprover() ? 12 : 24}>
          <Card title="我的最近申请" extra={<a onClick={() => navigate('/my-requests')}>查看全部</a>}>
            <List
              dataSource={recentRequests}
              renderItem={(item) => (
                <List.Item
                  actions={[
                    <a key="view" onClick={() => navigate(`/my-requests/${item.id}`)}>
                      查看详情
                    </a>
                  ]}
                >
                  <List.Item.Meta
                    title={
                      <span className="flex items-center gap-2">
                        {item.title}
                        <Tag color={statusMap[item.status].color}>
                          {statusMap[item.status].text}
                        </Tag>
                      </span>
                    }
                    description={
                      <span className="text-gray-500">
                        {item.template?.name} · {new Date(item.createdAt).toLocaleString()}
                      </span>
                    }
                  />
                </List.Item>
              )}
              locale={{ emptyText: '暂无申请' }}
            />
          </Card>
        </Col>

        {isApprover() && (
          <Col span={12}>
            <Card title="待我审批" extra={<a onClick={() => navigate('/pending-approvals')}>查看全部</a>}>
              <List
                dataSource={pendingForMe}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <a key="view" onClick={() => navigate(`/pending-approvals/${item.id}`)}>
                        处理
                      </a>
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <span className="flex items-center gap-2">
                          {item.title}
                          <Tag color="orange">待处理</Tag>
                        </span>
                      }
                      description={
                        <span className="text-gray-500">
                          申请人: {item.applicant?.name} · {item.template?.name} · {new Date(item.createdAt).toLocaleString()}
                        </span>
                      }
                    />
                  </List.Item>
                )}
                locale={{ emptyText: '暂无待审批' }}
              />
            </Card>
          </Col>
        )}
      </Row>
    </div>
  );
};

export default Dashboard;
