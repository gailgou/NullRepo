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
  Select, 
  DatePicker, 
  InputNumber,
  Radio,
  message,
  Popconfirm,
  Empty,
  Statistic,
  Row,
  Col,
  Tabs,
  Spin,
  Space,
  Divider,
  Typography
} from 'antd';
import { 
  PlusOutlined, 
  EditOutlined, 
  DeleteOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
  SearchOutlined
} from '@ant-design/icons';
import { useLedgerStore, useCategoryStore } from '../store';
import { transactionApi, categoryApi, ledgerApi } from '../services/api';
import dayjs from 'dayjs';

const { Title, Text } = Typography;
const { RangePicker } = DatePicker;
const { TextArea } = Input;
const { Option } = Select;

const Transactions = () => {
  const { ledgerId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [transactions, setTransactions] = useState([]);
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });
  const [summary, setSummary] = useState(null);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingTransaction, setEditingTransaction] = useState(null);
  const [filters, setFilters] = useState({
    type: undefined,
    startDate: undefined,
    endDate: undefined,
    keyword: undefined
  });
  const [form] = Form.useForm();
  const { currentLedger } = useLedgerStore();
  const { incomeCategories, expenseCategories, setCategories } = useCategoryStore();

  useEffect(() => {
    fetchCategories();
    fetchTransactions();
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
    }
  };

  const fetchTransactions = async (page = 1, pageSize = 20) => {
    setLoading(true);
    try {
      const params = {
        page,
        limit: pageSize,
        ...filters
      };

      const response = await transactionApi.getTransactions(ledgerId, params);
      if (response.data.success) {
        setTransactions(response.data.data.transactions || []);
        setPagination({
          current: response.data.data.pagination.page,
          pageSize: response.data.data.pagination.limit,
          total: response.data.data.pagination.totalCount
        });
        setSummary(response.data.data.summary);
      }
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
      message.error('获取记账记录失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = () => {
    fetchTransactions(1, pagination.pageSize);
  };

  const handleReset = () => {
    setFilters({
      type: undefined,
      startDate: undefined,
      endDate: undefined,
      keyword: undefined
    });
    fetchTransactions(1, pagination.pageSize);
  };

  const handleAdd = () => {
    setEditingTransaction(null);
    form.resetFields();
    form.setFieldsValue({
      type: 'expense',
      transactionDate: dayjs(),
      amount: undefined
    });
    setModalVisible(true);
  };

  const handleEdit = (transaction) => {
    setEditingTransaction(transaction);
    form.setFieldsValue({
      type: transaction.type,
      categoryId: transaction.categoryId?._id,
      amount: transaction.amount,
      transactionDate: dayjs(transaction.transactionDate),
      description: transaction.description,
      remark: transaction.remark,
      location: transaction.location
    });
    setModalVisible(true);
  };

  const handleDelete = async (transactionId) => {
    try {
      setLoading(true);
      await transactionApi.deleteTransaction(ledgerId, transactionId);
      message.success('删除成功');
      fetchTransactions(pagination.current, pagination.pageSize);
    } catch (error) {
      console.error('Failed to delete transaction:', error);
      message.error('删除失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      const data = {
        type: values.type,
        categoryId: values.categoryId,
        amount: values.amount,
        transactionDate: values.transactionDate.toISOString(),
        description: values.description || '',
        remark: values.remark || '',
        location: values.location || ''
      };

      if (editingTransaction) {
        await transactionApi.updateTransaction(ledgerId, editingTransaction._id, data);
        message.success('更新成功');
      } else {
        await transactionApi.createTransaction(ledgerId, data);
        message.success('记账成功');
      }

      setModalVisible(false);
      fetchTransactions(pagination.current, pagination.pageSize);
    } catch (error) {
      console.error('Failed to save transaction:', error);
      message.error(error.response?.data?.message || '保存失败');
    } finally {
      setLoading(false);
    }
  };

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

  const canEdit = currentLedger?.isOwner || currentLedger?.userPermission === 'admin' || currentLedger?.userPermission === 'write';

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <Title level={3} style={{ margin: 0 }}>记账记录</Title>
          <Text type="secondary">
            共 {pagination.total} 条记录
          </Text>
        </div>
        {canEdit && (
          <Button 
            type="primary" 
            icon={<PlusOutlined />}
            size="large"
            onClick={handleAdd}
          >
            记一笔
          </Button>
        )}
      </div>

      {summary && (
        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="总收入"
                value={summary.income || 0}
                precision={2}
                prefix={<ArrowUpOutlined style={{ color: '#10b981' }} />}
                valueStyle={{ color: '#10b981', fontSize: 18 }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="总支出"
                value={summary.expense || 0}
                precision={2}
                prefix={<ArrowDownOutlined style={{ color: '#ef4444' }} />}
                valueStyle={{ color: '#ef4444', fontSize: 18 }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="结余"
                value={summary.balance || 0}
                precision={2}
                valueStyle={{ 
                  color: summary.balance >= 0 ? '#3b82f6' : '#ef4444',
                  fontSize: 18
                }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="笔数"
                value={summary.count || 0}
                suffix="笔"
                valueStyle={{ fontSize: 18 }}
              />
            </Card>
          </Col>
        </Row>
      )}

      <Card style={{ marginBottom: 16 }}>
        <Form layout="inline">
          <Form.Item label="类型">
            <Select
              value={filters.type}
              onChange={(value) => setFilters({ ...filters, type: value })}
              allowClear
              style={{ width: 120 }}
            >
              <Option value="income">收入</Option>
              <Option value="expense">支出</Option>
            </Select>
          </Form.Item>
          <Form.Item label="日期">
            <RangePicker
              value={filters.startDate && filters.endDate ? [dayjs(filters.startDate), dayjs(filters.endDate)] : null}
              onChange={(dates) => {
                if (dates) {
                  setFilters({
                    ...filters,
                    startDate: dates[0]?.format('YYYY-MM-DD'),
                    endDate: dates[1]?.format('YYYY-MM-DD')
                  });
                } else {
                  setFilters({
                    ...filters,
                    startDate: undefined,
                    endDate: undefined
                  });
                }
              }}
            />
          </Form.Item>
          <Form.Item label="搜索">
            <Input
              placeholder="描述、备注..."
              value={filters.keyword}
              onChange={(e) => setFilters({ ...filters, keyword: e.target.value })}
              style={{ width: 200 }}
              prefix={<SearchOutlined />}
            />
          </Form.Item>
          <Form.Item>
            <Space>
              <Button type="primary" onClick={handleSearch}>
                查询
              </Button>
              <Button onClick={handleReset}>
                重置
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>

      <Spin spinning={loading}>
        <List
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
            onChange: (page, pageSize) => fetchTransactions(page, pageSize)
          }}
          dataSource={transactions}
          renderItem={(transaction) => (
            <List.Item
              actions={
                canEdit ? [
                  <Button 
                    type="text" 
                    icon={<EditOutlined />}
                    onClick={() => handleEdit(transaction)}
                  >
                    编辑
                  </Button>,
                  <Popconfirm
                    title="确定要删除这条记录吗？"
                    onConfirm={() => handleDelete(transaction._id)}
                    okText="确定"
                    cancelText="取消"
                  >
                    <Button 
                      type="text" 
                      danger
                      icon={<DeleteOutlined />}
                    >
                      删除
                    </Button>
                  </Popconfirm>
                ] : []
              }
            >
              <List.Item.Meta
                avatar={
                  <div style={{ fontSize: 32 }}>
                    {getCategoryIcon(transaction.categoryId)}
                  </div>
                }
                title={
                  <div style={{ display: 'flex', alignItems: 'center' }}>
                    <span style={{ marginRight: 12 }}>
                      {transaction.description || transaction.categoryId?.name}
                    </span>
                    <Tag color={transaction.type === 'income' ? 'green' : 'red'}>
                      {transaction.type === 'income' ? '收入' : '支出'}
                    </Tag>
                  </div>
                }
                description={
                  <div>
                    <Text type="secondary">
                      {transaction.categoryId?.name}
                      {transaction.remark && ` · ${transaction.remark}`}
                    </Text>
                    <div style={{ marginTop: 4 }}>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        {dayjs(transaction.transactionDate).format('YYYY-MM-DD HH:mm')}
                        {transaction.location && ` · ${transaction.location}`}
                      </Text>
                    </div>
                  </div>
                }
              />
              <Text 
                strong 
                style={{ 
                  fontSize: 20,
                  color: transaction.type === 'income' ? '#10b981' : '#ef4444'
                }}
              >
                {transaction.type === 'income' ? '+' : '-'}{transaction.amount.toFixed(2)}
              </Text>
            </List.Item>
          )}
          locale={{
            emptyText: (
              <Empty description="暂无记账记录">
                {canEdit && (
                  <Button type="primary" onClick={handleAdd}>
                    记第一笔
                  </Button>
                )}
              </Empty>
            )
          }}
        />
      </Spin>

      <Modal
        title={editingTransaction ? '编辑记账' : '记一笔'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        confirmLoading={loading}
        okText="保存"
        cancelText="取消"
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
        >
          <Form.Item
            name="type"
            label="收支类型"
            rules={[{ required: true, message: '请选择收支类型' }]}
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
            name="categoryId"
            label="分类"
            rules={[{ required: true, message: '请选择分类' }]}
          >
            <Select placeholder="请选择分类">
              {form.getFieldValue('type') === 'income' ? (
                incomeCategories.map((cat) => (
                  <Option key={cat._id} value={cat._id}>
                    {getCategoryIcon(cat)} {cat.name}
                  </Option>
                ))
              ) : (
                expenseCategories.map((cat) => (
                  <Option key={cat._id} value={cat._id}>
                    {getCategoryIcon(cat)} {cat.name}
                  </Option>
                ))
              )}
            </Select>
          </Form.Item>

          <Form.Item
            name="amount"
            label="金额"
            rules={[
              { required: true, message: '请输入金额' },
              { type: 'number', min: 0.01, message: '金额必须大于0' }
            ]}
          >
            <InputNumber
              min={0.01}
              precision={2}
              placeholder="请输入金额"
              style={{ width: '100%' }}
              size="large"
              prefix="¥"
            />
          </Form.Item>

          <Form.Item
            name="transactionDate"
            label="日期"
            rules={[{ required: true, message: '请选择日期' }]}
          >
            <DatePicker
              showTime
              format="YYYY-MM-DD HH:mm"
              style={{ width: '100%' }}
            />
          </Form.Item>

          <Form.Item
            name="description"
            label="描述"
          >
            <Input placeholder="简要描述这笔收支" maxLength={500} />
          </Form.Item>

          <Form.Item
            name="remark"
            label="备注"
          >
            <TextArea
              rows={2}
              placeholder="添加详细备注（可选）"
              maxLength={200}
              showCount
            />
          </Form.Item>

          <Form.Item
            name="location"
            label="地点"
          >
            <Input placeholder="地点（可选）" maxLength={200} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Transactions;
