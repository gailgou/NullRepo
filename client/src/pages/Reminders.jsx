import React, { useState, useEffect } from 'react';
import {
  Card,
  List,
  Button,
  Modal,
  Form,
  Select,
  DatePicker,
  TimePicker,
  Input,
  Switch,
  Tag,
  message,
  Empty,
  Spin,
  Divider,
  Popconfirm,
  Tabs
} from 'antd';
import {
  PlusOutlined,
  DeleteOutlined,
  EditOutlined,
  CheckOutlined,
  MedicineBoxOutlined,
  BellOutlined
} from '@ant-design/icons';
import { reminderApi, petApi } from '../services/api';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const Reminders = () => {
  const [loading, setLoading] = useState(false);
  const [reminders, setReminders] = useState([]);
  const [pets, setPets] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingReminder, setEditingReminder] = useState(null);
  const [activeTab, setActiveTab] = useState('upcoming');
  const [form] = Form.useForm();

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [petsRes, remindersRes] = await Promise.all([
        petApi.getPets(),
        reminderApi.getReminders(activeTab === 'upcoming' ? { upcoming: 'true' } : {})
      ]);
      setPets(petsRes.data?.data?.pets || []);
      setReminders(remindersRes.data?.data?.reminders || []);
    } catch (error) {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = () => {
    setEditingReminder(null);
    form.resetFields();
    setModalVisible(true);
  };

  const handleEdit = (reminder) => {
    setEditingReminder(reminder);
    form.setFieldsValue({
      ...reminder,
      petId: reminder.petId?._id || reminder.petId,
      reminderDate: dayjs(reminder.reminderDate),
      reminderTime: reminder.reminderTime ? dayjs(reminder.reminderTime, 'HH:mm') : null
    });
    setModalVisible(true);
  };

  const handleDelete = async (id) => {
    try {
      await reminderApi.deleteReminder(id);
      message.success('提醒删除成功');
      fetchData();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleComplete = async (id) => {
    try {
      await reminderApi.updateReminder(id, { isCompleted: true });
      message.success('已标记为完成');
      fetchData();
    } catch (error) {
      message.error('操作失败');
    }
  };

  const handleSubmit = async (values) => {
    const data = {
      ...values,
      reminderDate: values.reminderDate.toDate(),
      reminderTime: values.reminderTime ? values.reminderTime.format('HH:mm') : '09:00'
    };

    try {
      if (editingReminder) {
        await reminderApi.updateReminder(editingReminder._id, data);
        message.success('提醒更新成功');
      } else {
        await reminderApi.createReminder(data);
        message.success('提醒创建成功');
      }
      setModalVisible(false);
      fetchData();
    } catch (error) {
      message.error(editingReminder ? '更新失败' : '创建失败');
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case '疫苗':
        return '💉';
      case '驱虫':
        return '🐛';
      case '体检':
        return '🏥';
      default:
        return '📋';
    }
  };

  const isUrgent = (date) => {
    const diff = dayjs(date).diff(dayjs(), 'day');
    return diff >= 0 && diff <= 3;
  };

  const tabs = [
    {
      key: 'upcoming',
      label: (
        <span>
          <BellOutlined /> 待办提醒
        </span>
      )
    },
    {
      key: 'all',
      label: (
        <span>
          <MedicineBoxOutlined /> 全部提醒
        </span>
      )
    }
  ];

  if (loading) {
    return (
      <div className="loading-container">
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h2 className="page-title">⏰ 提醒管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
          添加提醒
        </Button>
      </div>

      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab} items={tabs} />

        {reminders.length > 0 ? (
          <List
            dataSource={reminders}
            renderItem={(reminder) => {
              const urgent = isUrgent(reminder.reminderDate);
              return (
                <List.Item
                  className={urgent && !reminder.isCompleted ? 'reminder-item urgent' : 'reminder-item'}
                  actions={[
                    !reminder.isCompleted && (
                      <Button
                        key="complete"
                        type="link"
                        icon={<CheckOutlined />}
                        onClick={() => handleComplete(reminder._id)}
                      >
                        完成
                      </Button>
                    ),
                    <EditOutlined key="edit" onClick={() => handleEdit(reminder)} />,
                    <Popconfirm
                      title="确定要删除这个提醒吗？"
                      onConfirm={() => handleDelete(reminder._id)}
                      okText="确定"
                      cancelText="取消"
                    >
                      <DeleteOutlined key="delete" />
                    </Popconfirm>
                  ]}
                  style={{
                    background: reminder.isCompleted ? '#f5f5f5' : 'white',
                    opacity: reminder.isCompleted ? 0.6 : 1,
                    textDecoration: reminder.isCompleted ? 'line-through' : 'none'
                  }}
                >
                  <List.Item.Meta
                    avatar={
                      <div className={`reminder-type ${reminder.type}`}>
                        {getTypeIcon(reminder.type)}
                      </div>
                    }
                    title={
                      <div>
                        <Tag color={getTypeIcon(reminder.type) === '💉' ? 'blue' : getTypeIcon(reminder.type) === '🐛' ? 'green' : getTypeIcon(reminder.type) === '🏥' ? 'orange' : 'purple'}>
                          {reminder.type}
                        </Tag>
                        <span style={{ marginLeft: 8, fontWeight: 500 }}>
                          {reminder.title}
                        </span>
                        {reminder.isCompleted && (
                          <Tag color="success" style={{ marginLeft: 8 }}>
                            已完成
                          </Tag>
                        )}
                      </div>
                    }
                    description={
                      <div style={{ marginTop: 8 }}>
                        <div>
                          <strong>宠物：</strong>
                          {reminder.petId?.name || '未指定'}
                        </div>
                        <div>
                          <strong>日期：</strong>
                          {dayjs(reminder.reminderDate).format('YYYY-MM-DD')}
                          <span style={{ marginLeft: 16 }}>
                            <strong>时间：</strong>
                            {reminder.reminderTime}
                          </span>
                        </div>
                        {reminder.isRepeating && (
                          <div>
                            <strong>重复：</strong>
                            每 {reminder.repeatFrequency} {reminder.repeatInterval}
                          </div>
                        )}
                        {reminder.description && (
                          <div style={{ marginTop: 8, color: '#666' }}>
                            {reminder.description}
                          </div>
                        )}
                      </div>
                    }
                  />
                </List.Item>
              );
            }}
          />
        ) : (
          <Empty
            description={activeTab === 'upcoming' ? '暂无待办提醒' : '暂无提醒记录'}
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          >
            <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
              添加第一个提醒
            </Button>
          </Empty>
        )}
      </Card>

      <Modal
        title={editingReminder ? '编辑提醒' : '添加提醒'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          className="modal-content"
        >
          <Form.Item
            name="petId"
            label="选择宠物"
            rules={[{ required: true, message: '请选择宠物' }]}
          >
            <Select placeholder="请选择宠物">
              {pets.map((pet) => (
                <Option key={pet._id} value={pet._id}>
                  {pet.name}
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="type"
            label="提醒类型"
            rules={[{ required: true, message: '请选择提醒类型' }]}
          >
            <Select placeholder="请选择提醒类型">
              <Option value="疫苗">💉 疫苗接种</Option>
              <Option value="驱虫">🐛 驱虫</Option>
              <Option value="体检">🏥 体检</Option>
              <Option value="其他">📋 其他</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="title"
            label="提醒标题"
            rules={[{ required: true, message: '请输入提醒标题' }]}
          >
            <Input placeholder="例如：狂犬疫苗接种" />
          </Form.Item>

          <Form.Item name="description" label="详细描述">
            <TextArea rows={3} placeholder="添加详细描述" />
          </Form.Item>

          <Divider>提醒时间</Divider>

          <Form.Item
            name="reminderDate"
            label="提醒日期"
            rules={[{ required: true, message: '请选择提醒日期' }]}
          >
            <DatePicker style={{ width: '100%' }} placeholder="选择日期" />
          </Form.Item>

          <Form.Item name="reminderTime" label="提醒时间">
            <TimePicker style={{ width: '100%' }} placeholder="选择时间" format="HH:mm" />
          </Form.Item>

          <Divider>重复设置</Divider>

          <Form.Item
            name="isRepeating"
            label="是否重复提醒"
            valuePropName="checked"
          >
            <Switch checkedChildren="是" unCheckedChildren="否" />
          </Form.Item>

          <Form.Item
            noStyle
            shouldUpdate={(prevValues, currentValues) => prevValues.isRepeating !== currentValues.isRepeating}
          >
            {({ getFieldValue }) =>
              getFieldValue('isRepeating') ? (
                <div>
                  <Form.Item name="repeatFrequency" label="重复频率">
                    <InputNumber min={1} max={365} defaultValue={1} />
                    <span style={{ marginLeft: 8 }}>次</span>
                  </Form.Item>
                  <Form.Item name="repeatInterval" label="重复间隔">
                    <Select style={{ width: 200 }} defaultValue="月">
                      <Option value="天">天</Option>
                      <Option value="周">周</Option>
                      <Option value="月">月</Option>
                      <Option value="年">年</Option>
                    </Select>
                  </Form.Item>
                </div>
              ) : null
            }
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, marginTop: 24 }}>
            <Button type="primary" htmlType="submit" block size="large">
              {editingReminder ? '保存修改' : '添加提醒'}
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Reminders;