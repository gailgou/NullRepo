import React, { useState, useEffect } from 'react';
import {
  Card,
  Table,
  Button,
  Tag,
  Modal,
  Form,
  Input,
  Select,
  Switch,
  Space,
  message,
  Popconfirm,
  Row,
  Col,
  Divider,
  List
} from 'antd';
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  MinusCircleOutlined
} from '@ant-design/icons';
import axios from 'axios';

const { Option } = Select;
const { TextArea } = Input;

const fieldTypes = [
  { value: 'text', label: '文本输入' },
  { value: 'textarea', label: '多行文本' },
  { value: 'number', label: '数字输入' },
  { value: 'select', label: '下拉选择' }
];

const roleOptions = [
  { value: 'leave', label: '请假审批' },
  { value: 'expense', label: '报销审批' },
  { value: 'purchase', label: '采购审批' },
  { value: 'travel', label: '出差审批' },
  { value: 'other', label: '其他审批' }
];

const TemplateManagement = () => {
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingTemplate, setEditingTemplate] = useState(null);
  const [approvers, setApprovers] = useState([]);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchTemplates();
    fetchApprovers();
  }, []);

  const fetchTemplates = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/templates');
      setTemplates(response.data);
    } catch (error) {
      console.error('获取模板列表失败:', error);
      message.error('获取模板列表失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchApprovers = async () => {
    try {
      const response = await axios.get('/api/auth/approvers');
      setApprovers(response.data);
    } catch (error) {
      console.error('获取审批员列表失败:', error);
    }
  };

  const handleCreate = () => {
    setEditingTemplate(null);
    form.resetFields();
    form.setFieldsValue({
      isActive: true,
      requireAttachment: false,
      fields: [],
      approvalSteps: []
    });
    setModalVisible(true);
  };

  const handleEdit = (record) => {
    setEditingTemplate(record);
    form.setFieldsValue({
      ...record,
      fields: record.fields || [],
      approvalSteps: record.approvalSteps || []
    });
    setModalVisible(true);
  };

  const handleDelete = async (id) => {
    try {
      await axios.delete(`/api/templates/${id}`);
      message.success('删除成功');
      fetchTemplates();
    } catch (error) {
      console.error('删除模板失败:', error);
      message.error(error.response?.data?.message || '删除失败');
    }
  };

  const handleToggleStatus = async (record) => {
    try {
      await axios.put(`/api/templates/${record.id}`, {
        isActive: !record.isActive
      });
      message.success(record.isActive ? '已禁用' : '已启用');
      fetchTemplates();
    } catch (error) {
      console.error('更新模板状态失败:', error);
      message.error('操作失败');
    }
  };

  const handleSubmit = async (values) => {
    try {
      const templateData = {
        ...values,
        approvalSteps: values.approvalSteps?.map(step => ({
          ...step,
          approverNames: step.approverIds?.map(id => {
            const approver = approvers.find(a => a.id === id);
            return approver?.name || '未知';
          }) || []
        })) || []
      };

      if (editingTemplate) {
        await axios.put(`/api/templates/${editingTemplate.id}`, templateData);
        message.success('更新成功');
      } else {
        await axios.post('/api/templates', templateData);
        message.success('创建成功');
      }

      setModalVisible(false);
      fetchTemplates();
    } catch (error) {
      console.error('保存模板失败:', error);
      message.error(error.response?.data?.message || '保存失败');
    }
  };

  const columns = [
    {
      title: '模板名称',
      dataIndex: 'name',
      key: 'name'
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (type) => {
        const option = roleOptions.find(o => o.value === type);
        return option?.label || type;
      }
    },
    {
      title: '字段数量',
      key: 'fieldCount',
      render: (_, record) => (record.fields?.length || 0) + ' 个'
    },
    {
      title: '审批步骤',
      key: 'stepCount',
      render: (_, record) => (record.approvalSteps?.length || 0) + ' 级'
    },
    {
      title: '附件要求',
      dataIndex: 'requireAttachment',
      key: 'requireAttachment',
      render: (required) => (
        <Tag color={required ? 'red' : 'default'}>
          {required ? '必须上传' : '可选'}
        </Tag>
      )
    },
    {
      title: '状态',
      dataIndex: 'isActive',
      key: 'isActive',
      render: (isActive) => (
        <Tag color={isActive ? 'green' : 'default'}>
          {isActive ? '启用' : '禁用'}
        </Tag>
      )
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Button
            type="link"
            onClick={() => handleToggleStatus(record)}
          >
            {record.isActive ? '禁用' : '启用'}
          </Button>
          <Popconfirm
            title="确定要删除这个模板吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      )
    }
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-800">模板管理</h1>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建模板
        </Button>
      </div>

      <Card>
        <Table
          columns={columns}
          dataSource={templates}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showTotal: (total) => `共 ${total} 个模板`
          }}
        />
      </Card>

      <Modal
        title={editingTemplate ? '编辑模板' : '新建模板'}
        open={modalVisible}
        onOk={form.submit}
        onCancel={() => setModalVisible(false)}
        width={800}
        okText="保存"
        cancelText="取消"
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="name"
                label="模板名称"
                rules={[{ required: true, message: '请输入模板名称' }]}
              >
                <Input placeholder="请输入模板名称" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="type"
                label="审批类型"
                rules={[{ required: true, message: '请选择审批类型' }]}
              >
                <Select placeholder="请选择审批类型">
                  {roleOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="description" label="模板描述">
            <TextArea rows={2} placeholder="请输入模板描述" />
          </Form.Item>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="requireAttachment"
                label="是否需要附件"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="isActive"
                label="是否启用"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>
            </Col>
          </Row>

          <Divider />

          <Form.List name="fields">
            {(fields, { add, remove }) => (
              <div className="mb-4">
                <div className="flex justify-between items-center mb-2">
                  <h4 className="font-bold">表单字段</h4>
                  <Button type="dashed" onClick={() => add()} icon={<PlusOutlined />}>
                    添加字段
                  </Button>
                </div>
                {fields.map(({ key, name, ...restField }) => (
                  <Card
                    key={key}
                    size="small"
                    className="mb-2"
                    extra={
                      <Button
                        type="text"
                        danger
                        icon={<MinusCircleOutlined />}
                        onClick={() => remove(name)}
                      />
                    }
                  >
                    <Row gutter={8}>
                      <Col span={6}>
                        <Form.Item
                          {...restField}
                          name={[name, 'name']}
                          label="字段名"
                          rules={[{ required: true, message: '请输入字段名' }]}
                        >
                          <Input placeholder="如: amount" size="small" />
                        </Form.Item>
                      </Col>
                      <Col span={6}>
                        <Form.Item
                          {...restField}
                          name={[name, 'label']}
                          label="显示名称"
                          rules={[{ required: true, message: '请输入显示名称' }]}
                        >
                          <Input placeholder="如: 金额" size="small" />
                        </Form.Item>
                      </Col>
                      <Col span={5}>
                        <Form.Item
                          {...restField}
                          name={[name, 'type']}
                          label="字段类型"
                          rules={[{ required: true, message: '请选择类型' }]}
                        >
                          <Select placeholder="类型" size="small">
                            {fieldTypes.map(ft => (
                              <Option key={ft.value} value={ft.value}>
                                {ft.label}
                              </Option>
                            ))}
                          </Select>
                        </Form.Item>
                      </Col>
                      <Col span={5}>
                        <Form.Item
                          {...restField}
                          name={[name, 'required']}
                          label="必填"
                          valuePropName="checked"
                        >
                          <Switch size="small" />
                        </Form.Item>
                      </Col>
                    </Row>
                    <Form.Item
                      {...restField}
                      name={[name, 'options']}
                      label="选项（仅下拉选择有效，用逗号分隔）"
                    >
                      <Input placeholder="选项1,选项2,选项3" size="small" />
                    </Form.Item>
                  </Card>
                ))}
              </div>
            )}
          </Form.List>

          <Divider />

          <Form.List name="approvalSteps">
            {(fields, { add, remove }) => (
              <div>
                <div className="flex justify-between items-center mb-2">
                  <h4 className="font-bold">审批步骤</h4>
                  <Button type="dashed" onClick={() => add()} icon={<PlusOutlined />}>
                    添加步骤
                  </Button>
                </div>
                {fields.map(({ key, name, ...restField }) => (
                  <Card
                    key={key}
                    size="small"
                    className="mb-2"
                    title={`第 ${name + 1} 步`}
                    extra={
                      name > 0 ? (
                        <Button
                          type="text"
                          danger
                          icon={<MinusCircleOutlined />}
                          onClick={() => remove(name)}
                        />
                      ) : null
                    }
                  >
                    <Row gutter={16}>
                      <Col span={12}>
                        <Form.Item
                          {...restField}
                          name={[name, 'name']}
                          label="步骤名称"
                          rules={[{ required: true, message: '请输入步骤名称' }]}
                        >
                          <Input placeholder="如: 部门主管审批" />
                        </Form.Item>
                      </Col>
                      <Col span={12}>
                        <Form.Item
                          {...restField}
                          name={[name, 'approverIds']}
                          label="审批人"
                          rules={[{ required: true, message: '请选择审批人' }]}
                        >
                          <Select
                            mode="multiple"
                            placeholder="请选择审批人（多选）"
                            optionFilterProp="children"
                          >
                            {approvers.map(approver => (
                              <Option key={approver.id} value={approver.id}>
                                {approver.name} ({approver.role === 'admin' ? '管理员' : '审批员'})
                              </Option>
                            ))}
                          </Select>
                        </Form.Item>
                      </Col>
                    </Row>
                  </Card>
                ))}
                {fields.length === 0 && (
                  <div className="text-gray-400 text-center py-4 border border-dashed rounded">
                    请添加至少一个审批步骤
                  </div>
                )}
              </div>
            )}
          </Form.List>
        </Form>
      </Modal>
    </div>
  );
};

export default TemplateManagement;
