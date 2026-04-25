import React, { useState, useEffect } from 'react';
import { Table, Tag, Select, Card, Button, Space } from 'antd';
import { PlusOutlined, EyeOutlined } from '@ant-design/icons';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const { Option } = Select;

const statusMap = {
  pending: { text: '审批中', color: 'orange' },
  approved: { text: '已通过', color: 'green' },
  rejected: { text: '已驳回', color: 'red' },
  completed: { text: '已完成', color: 'blue' }
};

const MyRequests = () => {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState('all');
  const navigate = useNavigate();

  useEffect(() => {
    fetchRequests();
  }, [statusFilter]);

  const fetchRequests = async () => {
    setLoading(true);
    try {
      const params = statusFilter !== 'all' ? { status: statusFilter } : {};
      const response = await axios.get('/api/approvals/my-requests', { params });
      setRequests(response.data);
    } catch (error) {
      console.error('获取申请列表失败:', error);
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
        <a onClick={() => navigate(`/my-requests/${record.id}`)}>{text}</a>
      )
    },
    {
      title: '审批类型',
      dataIndex: ['template', 'name'],
      key: 'template'
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Tag color={statusMap[status]?.color || 'default'}>
          {statusMap[status]?.text || status}
        </Tag>
      )
    },
    {
      title: '审批进度',
      key: 'progress',
      render: (_, record) => {
        const steps = record.template?.approvalSteps || [];
        const currentStep = record.currentStep || 0;
        const totalSteps = steps.length;
        let progressText = '';
        
        if (record.status === 'rejected') {
          progressText = `已驳回 (第${currentStep + 1}步)`;
        } else if (record.status === 'completed') {
          progressText = `已完成 (共${totalSteps}步)`;
        } else {
          progressText = `第 ${currentStep + 1} / ${totalSteps} 步`;
        }
        
        return <span>{progressText}</span>;
      }
    },
    {
      title: '申请时间',
      dataIndex: 'createdAt',
      key: 'createdAt',
      render: (date) => new Date(date).toLocaleString()
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            icon={<EyeOutlined />}
            onClick={() => navigate(`/my-requests/${record.id}`)}
          >
            查看详情
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">我的申请</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => navigate('/create-request')}
        >
          提交新申请
        </Button>
      </div>

      <Card>
        <div className="mb-4">
          <Space>
            <span>状态筛选:</span>
            <Select
              value={statusFilter}
              onChange={setStatusFilter}
              style={{ width: 150 }}
            >
              <Option value="all">全部</Option>
              <Option value="pending">审批中</Option>
              <Option value="completed">已完成</Option>
              <Option value="rejected">已驳回</Option>
            </Select>
          </Space>
        </div>

        <Table
          columns={columns}
          dataSource={requests}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showTotal: (total) => `共 ${total} 条记录`
          }}
        />
      </Card>
    </div>
  );
};

export default MyRequests;
