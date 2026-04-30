import { useState, useEffect } from 'react';
import { Modal, Form, Input, Select, Radio, message } from 'antd';
import { ledgerApi } from '../services/api';

const { TextArea } = Input;

const ledgerTypes = [
  { value: 'personal', label: '个人账本', icon: '👤' },
  { value: 'family', label: '家庭账本', icon: '👨‍👩‍👧‍👦' },
  { value: 'business', label: '副业/生意', icon: '💼' },
  { value: 'investment', label: '投资账本', icon: '📈' },
  { value: 'other', label: '其他', icon: '📁' }
];

const colors = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
  '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
];

const EditLedgerModal = ({ visible, ledger, onClose, onSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    if (visible && ledger) {
      form.setFieldsValue({
        name: ledger.name,
        description: ledger.description || '',
        type: ledger.type,
        color: ledger.color,
        isArchived: ledger.isArchived
      });
    }
  }, [visible, ledger, form]);

  const handleOk = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const response = await ledgerApi.updateLedger(ledger._id, {
        name: values.name,
        description: values.description || '',
        type: values.type,
        color: values.color,
        isArchived: values.isArchived
      });

      if (response.data.success) {
        message.success('账本更新成功');
        onClose();
        if (onSuccess) {
          onSuccess();
        }
      }
    } catch (error) {
      console.error('Failed to update ledger:', error);
      const errorMessage = error.response?.data?.message || '更新失败，请稍后重试';
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    form.resetFields();
    onClose();
  };

  return (
    <Modal
      title="编辑账本"
      open={visible}
      onOk={handleOk}
      onCancel={handleCancel}
      confirmLoading={loading}
      okText="保存"
      cancelText="取消"
      width={520}
    >
      <Form
        form={form}
        layout="vertical"
      >
        <Form.Item
          name="name"
          label="账本名称"
          rules={[
            { required: true, message: '请输入账本名称' },
            { max: 100, message: '账本名称最多100个字符' }
          ]}
        >
          <Input placeholder="例如：我的日常开支、家庭开销" />
        </Form.Item>

        <Form.Item
          name="type"
          label="账本类型"
          rules={[{ required: true, message: '请选择账本类型' }]}
        >
          <Radio.Group>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12 }}>
              {ledgerTypes.map(type => (
                <Radio.Button 
                  key={type.value} 
                  value={type.value}
                  style={{ 
                    height: 48, 
                    display: 'inline-flex', 
                    alignItems: 'center',
                    padding: '0 16px'
                  }}
                >
                  <span style={{ marginRight: 8 }}>{type.icon}</span>
                  {type.label}
                </Radio.Button>
              ))}
            </div>
          </Radio.Group>
        </Form.Item>

        <Form.Item
          name="color"
          label="主题颜色"
        >
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {colors.map(color => (
              <Form.Item 
                key={color} 
                name="color" 
                noStyle
              >
                <Radio.Button 
                  value={color}
                  style={{ 
                    width: 36, 
                    height: 36, 
                    padding: 0,
                    borderRadius: '50%',
                    border: 'none',
                    boxShadow: 'none'
                  }}
                >
                  <div 
                    style={{ 
                      width: '100%', 
                      height: '100%', 
                      borderRadius: '50%',
                      background: color
                    }} 
                  />
                </Radio.Button>
              </Form.Item>
            ))}
          </div>
        </Form.Item>

        <Form.Item
          name="description"
          label="描述（可选）"
        >
          <TextArea 
            rows={3} 
            placeholder="添加一些描述，帮助你记住这个账本的用途..."
            maxLength={500}
            showCount
          />
        </Form.Item>

        <Form.Item
          name="isArchived"
          valuePropName="checked"
        >
          <Radio>
            归档账本（归档后将不再在列表中显示，可用于历史账本）
          </Radio>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default EditLedgerModal;
