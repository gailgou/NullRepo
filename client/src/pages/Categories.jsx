import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  List, 
  Tag, 
  Modal, 
  Form, 
  Input, 
  Radio, 
  message, 
  Popconfirm,
  Empty,
  Tabs,
  Typography
} from 'antd';
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined,
  TagOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined
} from '@ant-design/icons';
import { useLedgerStore, useCategoryStore } from '../store';
import { categoryApi } from '../services/api';

const { Title, Text } = Typography;
const { TextArea } = Input;

const colors = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
  '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
];

const categoryIcons = {
  income: [
    { value: 'salary', label: '工资', icon: '💰' },
    { value: 'bonus', label: '奖金', icon: '🎁' },
    { value: 'investment', label: '投资', icon: '📈' },
    { value: 'side', label: '兼职', icon: '💼' },
    { value: 'other', label: '其他', icon: '📦' }
  ],
  expense: [
    { value: 'food', label: '餐饮', icon: '🍜' },
    { value: 'transport', label: '交通', icon: '🚗' },
    { value: 'shopping', label: '购物', icon: '🛒' },
    { value: 'entertainment', label: '娱乐', icon: '🎮' },
    { value: 'medical', label: '医疗', icon: '💊' },
    { value: 'education', label: '教育', icon: '📚' },
    { value: 'house', label: '住房', icon: '🏠' },
    { value: 'communication', label: '通讯', icon: '📱' },
    { value: 'daily', label: '日用', icon: '🧴' },
    { value: 'other', label: '其他', icon: '📦' }
  ]
};

const Categories = () => {
  const { ledgerId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [form] = Form.useForm();
  const { currentLedger } = useLedgerStore();
  const { 
    incomeCategories, 
    expenseCategories, 
    setCategories,
    addCategory,
    updateCategory,
    removeCategory
  } = useCategoryStore();

  useEffect(() => {
    fetchCategories();
  }, [ledgerId]);

  const fetchCategories = async () => {
    try {
      const response = await categoryApi.getCategories(ledgerId, { isEnabled: true });
      if (response.data.success) {
        setCategories(
          response.data.data.incomeCategories || [],
          response.data.data.expenseCategories || []
        );
      }
    } catch (error) {
      console.error('Failed to fetch categories:', error);
      message.error('获取分类列表失败');
    }
  };

  const handleAdd = (type) => {
    setEditingCategory(null);
    form.resetFields();
    form.setFieldsValue({
      type: type,
      color: '#3b82f6',
      icon: type === 'income' ? 'other' : 'other',
      isEnabled: true
    });
    setModalVisible(true);
  };

  const handleEdit = (category) => {
    setEditingCategory(category);
    form.setFieldsValue({
      type: category.type,
      name: category.name,
      icon: category.icon,
      color: category.color,
      isEnabled: category.isEnabled
    });
    setModalVisible(true);
  };

  const handleDelete = async (category) => {
    try {
      setLoading(true);
      await categoryApi.deleteCategory(ledgerId, category._id);
      removeCategory(category._id, category.type);
      message.success('删除成功');
    } catch (error) {
      console.error('Failed to delete category:', error);
      message.error(error.response?.data?.message || '删除失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const data = {
        name: values.name,
        type: values.type,
        icon: values.icon,
        color: values.color
      };

      if (editingCategory) {
        await categoryApi.updateCategory(ledgerId, editingCategory._id, data);
        updateCategory(editingCategory._id, data);
        message.success('更新成功');
      } else {
        const response = await categoryApi.createCategory(ledgerId, data);
        if (response.data.success) {
          addCategory(response.data.data.category);
          message.success('创建成功');
        }
      }

      setModalVisible(false);
    } catch (error) {
      console.error('Failed to save category:', error);
      message.error(error.response?.data?.message || '保存失败');
    } finally {
      setLoading(false);
    }
  };

  const canEdit = currentLedger?.isOwner || currentLedger?.userPermission === 'admin' || currentLedger?.userPermission === 'write';

  const getIconLabel = (icon, type) => {
    const icons = categoryIcons[type] || [];
    const found = icons.find(i => i.value === icon);
    return found ? found.label : icon;
  };

  const getIconEmoji = (icon, type) => {
    const icons = categoryIcons[type] || [];
    const found = icons.find(i => i.value === icon);
    return found ? found.icon : '📝';
  };

  const renderCategoryList = (categories, type) => (
    <List
      dataSource={categories}
      grid={{ gutter: 16, xs: 2, sm: 3, md: 4, lg: 5 }}
      renderItem={(category) => (
        <List.Item>
          <Card
            size="small"
            extra={
              canEdit && !category.isSystem ? (
                <Popconfirm
                  title="确定要删除这个分类吗？"
                  description={category.transactionCount > 0 
                    ? `该分类下有 ${category.transactionCount} 条交易记录，无法删除`
                    : '删除后无法恢复'
                  }
                  onConfirm={() => handleDelete(category)}
                  okText="确定"
                  cancelText="取消"
                  disabled={category.transactionCount > 0}
                >
                  <Button type="text" danger icon={<DeleteOutlined />} size="small" />
                </Popconfirm>
              ) : null
            }
            actions={
              canEdit && !category.isSystem ? [
                <Button 
                  type="text" 
                  icon={<EditOutlined />} 
                  size="small"
                  onClick={() => handleEdit(category)}
                />
              ] : []
            }
          >
            <div style={{ textAlign: 'center' }}>
              <div
                style={{
                  width: 48,
                  height: 48,
                  borderRadius: '50%',
                  background: category.color + '20',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 8px',
                  fontSize: 24,
                  color: category.color
                }}
              >
                {getIconEmoji(category.icon, type)}
              </div>
              <Text strong style={{ display: 'block', marginBottom: 4 }}>
                {category.name}
              </Text>
              <div style={{ display: 'flex', justifyContent: 'center', gap: 8 }}>
                {category.isSystem && (
                  <Tag color="blue" size="small">系统</Tag>
                )}
                {!category.isEnabled && (
                  <Tag color="default" size="small">已禁用</Tag>
                )}
              </div>
            </div>
          </Card>
        </List.Item>
      )}
      locale={{
        emptyText: (
          <Empty description="暂无分类">
            {canEdit && (
              <Button type="primary" onClick={() => handleAdd(type)}>
                添加分类
              </Button>
            )}
          </Empty>
        )
      }}
    />
  );

  const tabs = [
    {
      key: 'expense',
      label: (
        <span>
          <ArrowDownOutlined style={{ color: '#ef4444', marginRight: 4 }} />
          支出分类 ({expenseCategories.length})
        </span>
      ),
      children: (
        <div>
          <div style={{ marginBottom: 16 }}>
            {canEdit && (
              <Button 
                type="primary" 
                icon={<PlusOutlined />}
                onClick={() => handleAdd('expense')}
              >
                添加支出分类
              </Button>
            )}
          </div>
          {renderCategoryList(expenseCategories, 'expense')}
        </div>
      )
    },
    {
      key: 'income',
      label: (
        <span>
          <ArrowUpOutlined style={{ color: '#10b981', marginRight: 4 }} />
          收入分类 ({incomeCategories.length})
        </span>
      ),
      children: (
        <div>
          <div style={{ marginBottom: 16 }}>
            {canEdit && (
              <Button 
                type="primary" 
                icon={<PlusOutlined />}
                onClick={() => handleAdd('income')}
              >
                添加收入分类
              </Button>
            )}
          </div>
          {renderCategoryList(incomeCategories, 'income')}
        </div>
      )
    }
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>
            <TagOutlined style={{ marginRight: 8 }} />
            分类管理
          </Title>
          <Text type="secondary">
            自定义收支分类，让记账更清晰
          </Text>
        </div>
      </div>

      <Card>
        <Tabs items={tabs} defaultActiveKey="expense" />
      </Card>

      <Modal
        title={editingCategory ? '编辑分类' : '添加分类'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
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
            name="type"
            label="分类类型"
            rules={[{ required: true, message: '请选择分类类型' }]}
          >
            <Radio.Group buttonStyle="solid" style={{ width: '100%' }}>
              <Radio.Button value="expense" style={{ width: '50%', textAlign: 'center' }}>
                支出
              </Radio.Button>
              <Radio.Button value="income" style={{ width: '50%', textAlign: 'center' }}>
                收入
              </Radio.Button>
            </Radio.Group>
          </Form.Item>

          <Form.Item
            name="name"
            label="分类名称"
            rules={[
              { required: true, message: '请输入分类名称' },
              { max: 50, message: '分类名称最多50个字符' }
            ]}
          >
            <Input placeholder="例如：外卖、打车、奶茶" />
          </Form.Item>

          <Form.Item
            name="icon"
            label="图标"
            rules={[{ required: true, message: '请选择图标' }]}
          >
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {(() => {
                const type = form.getFieldValue('type') || 'expense';
                const icons = categoryIcons[type] || [];
                return icons.map((icon) => (
                  <Form.Item key={icon.value} name="icon" noStyle>
                    <Radio.Button 
                      value={icon.value}
                      style={{ 
                        width: 56, 
                        height: 56, 
                        padding: 0,
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}
                    >
                      <div style={{ fontSize: 20 }}>{icon.icon}</div>
                      <div style={{ fontSize: 10 }}>{icon.label}</div>
                    </Radio.Button>
                  </Form.Item>
                ));
              })()}
            </div>
          </Form.Item>

          <Form.Item
            name="color"
            label="颜色"
            rules={[{ required: true, message: '请选择颜色' }]}
          >
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {colors.map((color) => (
                <Form.Item key={color} name="color" noStyle>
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
        </Form>
      </Modal>
    </div>
  );
};

export default Categories;
