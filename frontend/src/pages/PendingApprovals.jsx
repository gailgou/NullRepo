import React, { useState, useEffect } from 'react';
import { Table, Tag, Card, Button, Space } from 'antd';
import { EyeOutlined, CheckOutlined, CloseOutlined } from '@ant-design/icons';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const PendingApprovals = () => {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchRequests();
  }, []);

  const fetchRequests = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/approvals/pending-approvals');
      setRequests(response.data);
    } catch (error) {
      console.error('获取待审批列表失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      render: (text, record) => (
        <a onClick={() => navigate(`/pending-approvals/${record.id}`)}>{text}</a>
      )
    },
    {
      title: '审批类型',
      dataIndex: ['template', 'name'],
      key: 'template'
    },
    {
      title: '申请人',
      dataIndex: ['applicant', 'name'],
      key: 'applicant'
    },
    {
      title: '当前步骤',
      key: 'step',
      render: (_, record) => {
        const steps = record.template?.approvalSteps || [];
        const currentStep = record.currentStep || 0;
        const stepInfo = steps[currentStep];
        return (
          <span>
            第 {currentStep + 1} 步 - {stepInfo?.name || '待审批'}
          </span>
        );
      }
    },
    {
      title: '申请时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date) => new Date(date).toLocaleString()
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Tag color="orange">待处理</Tag>
      )
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            icon={<EyeOutlined />}
            onClick={() => navigate(`/pending-approvals/${record.id}`)}
          >
            查看详情
          </Button>
          <Button
            type="link"
            icon={<CheckOutlined />}
            style={{ color: '#52c41a' }}
            onClick={() => navigate(`/pending-approvals/${record.id}`)}
          >
            通过
          </Button>
          <Button
            type="link"
            icon={<CloseOutlined />}
            style={{ color: '#ff4d4f' }}
            onClick={() => navigate(`/pending-approvals/${record.id}`)}
          >
            驳回
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">待我审批</h1>

      <Card>
        <Table
          columns={columns}
          dataSource={requests}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showTotal: (total) => `共 ${total} 条待审批`
          }}
          locale={{ emptyText: '暂无待审批的申请' }}
        />
      </Card>
    </div>
  );
};

export default PendingApprovals;
