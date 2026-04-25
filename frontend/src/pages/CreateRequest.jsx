import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Card,
  Form,
  Input,
  InputNumber,
  Select,
  Upload,
  Button,
  message,
  Descriptions,
  Tag,
  Spin,
  Space
} from 'antd';
import {
  UploadOutlined,
  ArrowLeftOutlined,
  PlusOutlined
} from '@ant-design/icons';
import axios from 'axios';

const { Option } = Select;
const { TextArea } = Input;

const CreateRequest = () => {
  const [templates, setTemplates] = useState([]);
  const [selectedTemplate, setSelectedTemplate] = useState(null);
  const [loading, setLoading] = useState(false);
  const [submitLoading, setSubmitLoading] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  useEffect(() => {
    fetchTemplates();
  }, []);

  const fetchTemplates = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/templates?isActive=true');
      setTemplates(response.data);
    } catch (error) {
      console.error('获取模板列表失败:', error);
      message.error('获取模板列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleTemplateChange = (templateId) => {
    const template = templates.find(t => t.id === templateId);
    setSelectedTemplate(template || null);
    form.resetFields(['title', 'fields', 'attachments']);
  };

  const handleSubmit = async (values) => {
    setSubmitLoading(true);
    try {
      const formData = new FormData();
      formData.append('templateId', values.templateId);
      formData.append('title', values.title);
      
      const fields = {};
      selectedTemplate?.fields?.forEach(field => {
        if (values[`field_${field.name}`] !== undefined) {
          fields[field.name] = values[`field_${field.name}`];
        }
      });
      formData.append('fields', JSON.stringify(fields));

      if (values.attachments) {
        values.attachments.forEach(file => {
          if (file.originFileObj) {
            formData.append('attachments', file.originFileObj);
          }
        });
      }

      await axios.post('/api/approvals', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      message.success('申请提交成功');
      navigate('/my-requests');
    } catch (error) {
      console.error('提交申请失败:', error);
      message.error(error.response?.data?.message || '提交申请失败');
    } finally {
      setSubmitLoading(false);
    }
  };

  const parseOptions = (options) => {
    if (!options) return [];
    
    if (Array.isArray(options)) {
      return options;
    }
    
    if (typeof options === 'string') {
      return options.split(',').map(opt => opt.trim()).filter(opt => opt && opt.length > 0);
    }
    
    return [];
  };

  const renderDynamicFields = () => {
    if (!selectedTemplate?.fields || !Array.isArray(selectedTemplate.fields) || selectedTemplate.fields.length === 0) {
      return null;
    }

    return selectedTemplate.fields.map((field, index) => {
      if (!field) return null;
      
      let inputComponent;
      const fieldName = field.name || `field_${index}`;
      const fieldLabel = field.label || fieldName;

      switch (field.type) {
        case 'textarea':
          inputComponent = (
            <TextArea 
              rows={4} 
              placeholder={field.placeholder || `请输入${fieldLabel}`}
            />
          );
          break;
        case 'number':
          inputComponent = (
            <InputNumber 
              style={{ width: '100%' }}
              placeholder={field.placeholder || `请输入${fieldLabel}`}
            />
          );
          break;
        case 'select':
          const options = parseOptions(field.options);
          inputComponent = (
            <Select placeholder={field.placeholder || `请选择${fieldLabel}`}>
              {options.map((opt, i) => {
                if (typeof opt === 'object') {
                  return <Option key={i} value={opt.value || opt.label}>{opt.label || opt.value}</Option>;
                }
                return <Option key={i} value={opt}>{opt}</Option>;
              })}
            </Select>
          );
          break;
        default:
          inputComponent = (
            <Input placeholder={field.placeholder || `请输入${fieldLabel}`} />
          );
      }

      return (
        <Form.Item
          key={index}
          name={`field_${fieldName}`}
          label={fieldLabel}
          rules={field.required ? [{ required: true, message: `${fieldLabel}不能为空` }] : []}
        >
          {inputComponent}
        </Form.Item>
      );
    });
  };

  const uploadProps = {
    beforeUpload: () => false,
    multiple: true
  };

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
        <h1 className="text-2xl font-bold text-gray-800">提交申请</h1>
      </div>

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <Spin size="large" />
        </div>
      ) : (
        <Card>
          <Form
            form={form}
            layout="vertical"
            onFinish={handleSubmit}
            initialValues={{ templateId: undefined }}
          >
            <Form.Item
              name="templateId"
              label="审批类型"
              rules={[{ required: true, message: '请选择审批类型' }]}
            >
              <Select
                placeholder="请选择审批类型"
                onChange={handleTemplateChange}
                showSearch
                optionFilterProp="children"
              >
                {templates.map(template => (
                  <Option key={template.id} value={template.id}>
                    {template.name} ({template.type})
                  </Option>
                ))}
              </Select>
            </Form.Item>

            {selectedTemplate && (
              <>
                <Card size="small" className="mb-4 bg-gray-50">
                  <Descriptions column={1} size="small">
                    <Descriptions.Item label="模板描述">
                      {selectedTemplate.description || '暂无描述'}
                    </Descriptions.Item>
                    <Descriptions.Item label="审批步骤">
                      <Space>
                        {selectedTemplate.approvalSteps?.map((step, index) => (
                          <Tag key={index}>
                            第{index + 1}步: {step.name}
                          </Tag>
                        ))}
                      </Space>
                    </Descriptions.Item>
                    {selectedTemplate.requireAttachment && (
                      <Descriptions.Item label="附件要求">
                        <Tag color="red">必须上传附件</Tag>
                      </Descriptions.Item>
                    )}
                  </Descriptions>
                </Card>

                <Form.Item
                  name="title"
                  label="申请标题"
                  rules={[{ required: true, message: '请输入申请标题' }]}
                >
                  <Input placeholder="请输入申请标题" />
                </Form.Item>

                {renderDynamicFields()}

                <Form.Item
                  name="attachments"
                  label="附件"
                  rules={[
                    {
                      validator: (_, value) => {
                        if (selectedTemplate.requireAttachment) {
                          const fileList = value || [];
                          const validFiles = fileList.filter(
                            (file) => file.status !== 'error' && (file.originFileObj || file.response)
                          );
                          if (validFiles.length === 0) {
                            return Promise.reject(new Error('请上传附件'));
                          }
                        }
                        return Promise.resolve();
                      }
                    }
                  ]}
                  valuePropName="fileList"
                  getValueFromEvent={(e) => {
                    if (Array.isArray(e)) {
                      return e;
                    }
                    return e?.fileList;
                  }}
                >
                  <Upload {...uploadProps}>
                    <Button icon={<UploadOutlined />}>
                      点击上传
                    </Button>
                  </Upload>
                  {selectedTemplate.requireAttachment && (
                    <span className="text-red-500 text-sm ml-2">* 必须上传附件</span>
                  )}
                </Form.Item>

                <Form.Item>
                  <Button type="primary" htmlType="submit" loading={submitLoading} size="large">
                    提交申请
                  </Button>
                </Form.Item>
              </>
            )}
          </Form>
        </Card>
      )}
    </div>
  );
};

export default CreateRequest;
