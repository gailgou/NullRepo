import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Card,
  Descriptions,
  Tag,
  Timeline,
  Button,
  Space,
  Modal,
  Form,
  Input,
  message,
  Spin,
  List,
  Row,
  Col
} from 'antd';
import {
  CheckOutlined,
  CloseOutlined,
  ArrowLeftOutlined,
  FileOutlined
} from '@ant-design/icons';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';

const { TextArea } = Input;

const statusMap = {
  pending: { text: '审批中', color: 'orange' },
  approved: { text: '已通过', color: 'green' },
  rejected: { text: '已驳回', color: 'red' },
  completed: { text: '已完成', color: 'blue' }
};

const actionMap = {
  approve: { text: '通过', color: 'green' },
  reject: { text: '驳回', color: 'red' },
  comment: { text: '评论', color: 'blue' }
};

const RequestDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user, isApprover } = useAuth();
  const [request, setRequest] = useState(null);
  const [loading, setLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [approveModalVisible, setApproveModalVisible] = useState(false);
  const [rejectModalVisible, setRejectModalVisible] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchRequest();
  }, [id]);

  const fetchRequest = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`/api/approvals/${id}`);
      setRequest(response.data);
    } catch (error) {
      console.error('获取审批详情失败:', error);
      message.error('获取审批详情失败');
    } finally {
      setLoading(false);
    }
  };

  const isCurrentApprover = () => {
    if (!request || !isApprover() || !user) return false;
    
    const steps = request.template?.approvalSteps || [];
    const currentStep = request.currentStep || 0;
    
    if (currentStep >= steps.length) return false;
    
    const step = steps[currentStep];
    if (!step || !Array.isArray(step.approverIds)) return false;
    
    return step.approverIds.includes(user.id);
  };

  const handleApprove = async (values) => {
    setActionLoading(true);
    try {
      await axios.post(`/api/approvals/${id}/approve`, {
        comment: values.comment
      });
      message.success('审批通过');
      setApproveModalVisible(false);
      fetchRequest();
    } catch (error) {
      console.error('审批失败:', error);
      message.error(error.response?.data?.message || '审批失败');
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async (values) => {
    setActionLoading(true);
    try {
      await axios.post(`/api/approvals/${id}/reject`, {
        comment: values.comment
      });
      message.success('已驳回');
      setRejectModalVisible(false);
      fetchRequest();
    } catch (error) {
      console.error('驳回失败:', error);
      message.error(error.response?.data?.message || '驳回失败');
    } finally {
      setActionLoading(false);
    }
  };

  const renderFields = () => {
    if (!request?.fields || Object.keys(request.fields).length === 0) {
      return null;
    }

    const items = Object.entries(request.fields).map(([key, value], index) => ({
      key: index,
      label: key,
      children: value || '-'
    }));

    return (
      <Card title="申请内容" className="mb-4">
        <Descriptions column={1} bordered items={items} />
      </Card>
    );
  };

  const renderAttachments = () => {
    if (!request?.attachments || request.attachments.length === 0) {
      return null;
    }

    return (
      <Card title="附件" className="mb-4">
        <List
          dataSource={request.attachments}
          renderItem={(attachment) => (
            <List.Item>
              <List.Item.Meta
                avatar={<FileOutlined />}
                title={
                  <a
                    href={attachment.path}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {attachment.originalname}
                  </a>
                }
                description={`${(attachment.size / 1024).toFixed(2)} KB`}
              />
            </List.Item>
          )}
        />
      </Card>
    );
  };

  const renderSteps = () => {
    if (!request?.template?.approvalSteps || !Array.isArray(request.template.approvalSteps)) {
      return null;
    }

    const steps = request.template.approvalSteps;
    const currentStep = request.currentStep || 0;

    return steps.filter(step => step).map((step, index) => {
      const isCompleted = index < currentStep;
      const isCurrent = index === currentStep;
      const isRejected = request.status === 'rejected' && index === currentStep;

      return {
        key: index,
        color: isRejected ? 'red' : isCompleted ? 'green' : 'gray',
        dot: isCurrent && request.status === 'pending' ? <CheckOutlined style={{ color: '#faad14' }} /> : undefined,
        children: (
          <div>
            <h4 className="font-bold">
              第 {index + 1} 步: {step.name || '未命名'}
              {isCompleted && <Tag color="green" className="ml-2">已完成</Tag>}
              {isCurrent && request.status === 'pending' && <Tag color="orange" className="ml-2">进行中</Tag>}
              {isRejected && <Tag color="red" className="ml-2">已驳回</Tag>}
            </h4>
            <p className="text-gray-500 text-sm">
              审批人: {Array.isArray(step.approverNames) ? step.approverNames.join(', ') : (step.approverNames || '未配置')}
            </p>
          </div>
        )
      };
    });
  };

  const renderRecords = () => {
    if (!request?.records || request.records.length === 0) {
      return null;
    }

    return request.records.map((record, index) => ({
      key: index,
      color: actionMap[record.action]?.color || 'gray',
      children: (
        <div>
          <h4 className="font-bold">
            <Tag color={actionMap[record.action]?.color}>
              {actionMap[record.action]?.text}
            </Tag>
            <span className="ml-2">{record.approver?.name}</span>
          </h4>
          {record.comment && <p className="text-gray-600 mt-1">{record.comment}</p>}
          <p className="text-gray-400 text-sm mt-1">
            {new Date(record.createdAt).toLocaleString()}
          </p>
        </div>
      )
    }));
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Spin size="large" />
      </div>
    );
  }

  if (!request) {
    return <div>审批申请不存在</div>;
  }

  return (
    <div>
      <div className="flex items-center mb-6">
        <Button
          icon={<ArrowLeftOutlined />}
          onClick={() => navigate(-1)}
          className="mr-4"
        >
          返回
        </Button>
        <h1 className="text-2xl font-bold text-gray-800">{request.title}</h1>
      </div>

      <Row gutter={16}>
        <Col span={isApprover() && isCurrentApprover() && request.status === 'pending' ? 16 : 24}>
          <Card className="mb-4">
            <Descriptions bordered column={2}>
              <Descriptions.Item label="审批类型">
                {request.template?.name}
              </Descriptions.Item>
              <Descriptions.Item label="状态">
                <Tag color={statusMap[request.status]?.color}>
                  {statusMap[request.status]?.text}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="申请人">
                {request.applicant?.name}
              </Descriptions.Item>
              <Descriptions.Item label="申请时间">
                {new Date(request.createdAt).toLocaleString()}
              </Descriptions.Item>
              {request.updatedAt !== request.createdAt && (
                <Descriptions.Item label="更新时间" span={2}>
                  {new Date(request.updatedAt).toLocaleString()}
                </Descriptions.Item>
              )}
            </Descriptions>
          </Card>

          {renderFields()}
          {renderAttachments()}

          <Card title="审批流程" className="mb-4">
            <Timeline items={renderSteps()} />
          </Card>

          {request.records && request.records.length > 0 && (
            <Card title="审批记录">
              <Timeline items={renderRecords()} />
            </Card>
          )}
        </Col>

        {isApprover() && isCurrentApprover() && request.status === 'pending' && (
          <Col span={8}>
            <Card title="审批操作" className="sticky top-0">
              <Space direction="vertical" className="w-full">
                <Button
                  type="primary"
                  icon={<CheckOutlined />}
                  block
                  size="large"
                  onClick={() => setApproveModalVisible(true)}
                >
                  通过
                </Button>
                <Button
                  danger
                  icon={<CloseOutlined />}
                  block
                  size="large"
                  onClick={() => setRejectModalVisible(true)}
                >
                  驳回
                </Button>
              </Space>
            </Card>
          </Col>
        )}
      </Row>

      <Modal
        title="审批通过"
        open={approveModalVisible}
        onOk={form.submit}
        confirmLoading={actionLoading}
        onCancel={() => setApproveModalVisible(false)}
      >
        <Form form={form} onFinish={handleApprove} layout="vertical">
          <Form.Item name="comment" label="审批意见（可选）">
            <TextArea rows={4} placeholder="请输入审批意见" />
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title="驳回申请"
        open={rejectModalVisible}
        onOk={form.submit}
        confirmLoading={actionLoading}
        onCancel={() => setRejectModalVisible(false)}
        okButtonProps={{ danger: true }}
      >
        <Form form={form} onFinish={handleReject} layout="vertical">
          <Form.Item name="comment" label="驳回原因" rules={[{ required: true, message: '请输入驳回原因' }]}>
            <TextArea rows={4} placeholder="请输入驳回原因" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default RequestDetail;
