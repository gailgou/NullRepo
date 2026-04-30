import { useState } from 'react';
import { Modal, Form, Input, Select, Radio, message } from 'antd';
import { ledgerApi } from '../services/api';
import { useLedgerStore } from '../store';

const { TextArea } = Input;
const { Option } = Select;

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

const CreateLedgerModal = ({ visible, onClose, onSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();
  const { addLedger } = useLedgerStore();

  const handleOk = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const response = await ledgerApi.createLedger({
        name: values.name,
        description: values.description || '',
        type: values.type,
        icon: values.icon,
        color: values.color,
        isDefault: values.isDefault
      });

      if (response.data.success) {
        const newLedger = response.data.data.ledger;
        addLedger(newLedger);
        message.success('账本创建成功');
        form.resetFields();
        onClose();
        if (onSuccess) {
          onSuccess();
        }
      }
    } catch (error) {
      console.error('Failed to create ledger:', error);
      const errorMessage = error.response?.data?.message || '创建失败，请稍后重试';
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
      title="创建新账本"
      open={visible}
      onOk={handleOk}
      onCancel={handleCancel}
      confirmLoading={loading}
      okText="创建"
      cancelText="取消"
      width={520}
    >
      <Form
        form={form}
        layout="vertical"
        initialValues={{
          type: 'personal',
          color: '#3b82f6',
          isDefault: false
        }}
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
          name="isDefault"
          valuePropName="checked"
        >
          <Radio>
            设为默认账本（新记账记录将优先使用此账本）
          </Radio>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default CreateLedgerModal;
