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
  InputNumber,
  Row,
  Col,
  Tag,
  message,
  Empty,
  Spin,
  Divider,
  Popconfirm
} from 'antd';
import { PlusOutlined, DeleteOutlined, EditOutlined } from '@ant-design/icons';
import { dailyRecordApi, petApi } from '../services/api';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const DailyRecords = () => {
  const [loading, setLoading] = useState(false);
  const [records, setRecords] = useState([]);
  const [pets, setPets] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [selectedPet, setSelectedPet] = useState(null);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchData();
  }, [selectedPet]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [petsRes, recordsRes] = await Promise.all([
        petApi.getPets(),
        dailyRecordApi.getRecords(selectedPet ? { petId: selectedPet } : {})
      ]);
      setPets(petsRes.data?.data?.pets || []);
      setRecords(recordsRes.data?.data?.records || []);
    } catch (error) {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = () => {
    setEditingRecord(null);
    form.resetFields();
    setModalVisible(true);
  };

  const handleEdit = (record) => {
    setEditingRecord(record);
    const formData = {
      petId: record.petId?._id || record.petId,
      recordDate: dayjs(record.recordDate),
      notes: record.notes
    };
    
    if (record.meals?.length > 0) {
      formData.mealType = record.meals[0].type;
      formData.mealFood = record.meals[0].food;
      formData.mealAmount = record.meals[0].amount;
      formData.mealTime = record.meals[0].time ? dayjs(record.meals[0].time) : null;
    }
    
    if (record.bowelMovements?.length > 0) {
      formData.bowelType = record.bowelMovements[0].type;
      formData.bowelQuantity = record.bowelMovements[0].quantity;
      formData.bowelConsistency = record.bowelMovements[0].consistency;
      formData.bowelTime = record.bowelMovements[0].time ? dayjs(record.bowelMovements[0].time) : null;
    }
    
    if (record.exercises?.length > 0) {
      formData.exerciseType = record.exercises[0].type;
      formData.exerciseDuration = record.exercises[0].duration;
      formData.exerciseLocation = record.exercises[0].location;
      formData.exerciseTime = record.exercises[0].time ? dayjs(record.exercises[0].time) : null;
    }
    
    form.setFieldsValue(formData);
    setModalVisible(true);
  };

  const handleDelete = async (id) => {
    try {
      await dailyRecordApi.deleteRecord(id);
      message.success('记录删除成功');
      fetchData();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleSubmit = async (values) => {
    const meals = [];
    const bowelMovements = [];
    const exercises = [];

    if (values.mealType && values.mealFood) {
      meals.push({
        type: values.mealType,
        food: values.mealFood,
        amount: values.mealAmount,
        time: values.mealTime ? values.mealTime.toDate() : new Date()
      });
    }

    if (values.bowelType) {
      bowelMovements.push({
        type: values.bowelType,
        quantity: values.bowelQuantity,
        consistency: values.bowelConsistency,
        time: values.bowelTime ? values.bowelTime.toDate() : new Date()
      });
    }

    if (values.exerciseType || values.exerciseDuration) {
      exercises.push({
        type: values.exerciseType,
        duration: values.exerciseDuration,
        location: values.exerciseLocation,
        time: values.exerciseTime ? values.exerciseTime.toDate() : new Date()
      });
    }

    const data = {
      petId: values.petId,
      recordDate: values.recordDate ? values.recordDate.toDate() : new Date(),
      meals,
      bowelMovements,
      exercises,
      notes: values.notes
    };

    try {
      if (editingRecord) {
        await dailyRecordApi.updateRecord(editingRecord._id, data);
        message.success('记录更新成功');
      } else {
        await dailyRecordApi.createRecord(data);
        message.success('记录添加成功');
      }
      setModalVisible(false);
      fetchData();
    } catch (error) {
      message.error(editingRecord ? '更新失败' : '添加失败');
    }
  };

  const getPetName = (petId) => {
    const pet = pets.find((p) => p._id === petId || p._id === petId?._id);
    return pet?.name || '未知宠物';
  };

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
        <h2 className="page-title">📋 日常记录</h2>
        <div style={{ display: 'flex', gap: 16 }}>
          <Select
            style={{ width: 200 }}
            placeholder="选择宠物"
            allowClear
            value={selectedPet || undefined}
            onChange={(value) => setSelectedPet(value)}
          >
            {pets.map((pet) => (
              <Option key={pet._id} value={pet._id}>
                {pet.name}
              </Option>
            ))}
          </Select>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加记录
          </Button>
        </div>
      </div>

      {records.length > 0 ? (
        <List
          dataSource={records}
          renderItem={(record) => (
            <List.Item
              actions={[
                <EditOutlined key="edit" onClick={() => handleEdit(record)} />,
                <Popconfirm
                  title="确定要删除这条记录吗？"
                  onConfirm={() => handleDelete(record._id)}
                  okText="确定"
                  cancelText="取消"
                >
                  <DeleteOutlined key="delete" />
                </Popconfirm>
              ]}
            >
              <Card style={{ width: '100%' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
                  <div>
                    <strong style={{ fontSize: 16 }}>
                      🐾 {getPetName(record.petId)}
                    </strong>
                  </div>
                  <Tag color="blue">
                    {dayjs(record.recordDate).format('YYYY-MM-DD')}
                  </Tag>
                </div>

                <Row gutter={[24, 16]}>
                  <Col xs={24} sm={8}>
                    <div>
                      <strong style={{ color: '#1890ff' }}>🍽️ 饮食记录</strong>
                      {record.meals?.length > 0 ? (
                        <div style={{ marginTop: 8 }}>
                          {record.meals.map((meal, idx) => (
                            <div key={idx} style={{ padding: 8, background: '#f5f5f5', borderRadius: 4, marginBottom: 4 }}>
                              <Tag>{meal.type}</Tag> {meal.food}
                              {meal.amount && ` (${meal.amount})`}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div style={{ marginTop: 8, color: '#999' }}>暂无记录</div>
                      )}
                    </div>
                  </Col>

                  <Col xs={24} sm={8}>
                    <div>
                      <strong style={{ color: '#52c41a' }}>🚽 排便记录</strong>
                      {record.bowelMovements?.length > 0 ? (
                        <div style={{ marginTop: 8 }}>
                          {record.bowelMovements.map((bowel, idx) => (
                            <div key={idx} style={{ padding: 8, background: '#f5f5f5', borderRadius: 4, marginBottom: 4 }}>
                              <Tag>{bowel.type}</Tag> {bowel.quantity} - {bowel.consistency}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div style={{ marginTop: 8, color: '#999' }}>暂无记录</div>
                      )}
                    </div>
                  </Col>

                  <Col xs={24} sm={8}>
                    <div>
                      <strong style={{ color: '#fa8c16' }}>🏃 运动记录</strong>
                      {record.exercises?.length > 0 ? (
                        <div style={{ marginTop: 8 }}>
                          {record.exercises.map((exercise, idx) => (
                            <div key={idx} style={{ padding: 8, background: '#f5f5f5', borderRadius: 4, marginBottom: 4 }}>
                              <Tag>{exercise.type}</Tag> {exercise.duration} 分钟
                              {exercise.location && ` @ ${exercise.location}`}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div style={{ marginTop: 8, color: '#999' }}>暂无记录</div>
                      )}
                    </div>
                  </Col>
                </Row>

                {record.notes && (
                  <div style={{ marginTop: 16, padding: 12, background: '#fffbe6', borderRadius: 4 }}>
                    <strong>备注：</strong>
                    {record.notes}
                  </div>
                )}
              </Card>
            </List.Item>
          )}
        />
      ) : (
        <Empty
          description="还没有日常记录"
          image={Empty.PRESENTED_IMAGE_SIMPLE}
        >
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加第一条记录
          </Button>
        </Empty>
      )}

      <Modal
        title={editingRecord ? '编辑日常记录' : '添加日常记录'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={800}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          className="modal-content"
        >
          <Row gutter={16}>
            <Col span={12}>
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
            </Col>
            <Col span={12}>
              <Form.Item name="recordDate" label="记录日期">
                <DatePicker style={{ width: '100%' }} placeholder="选择日期" />
              </Form.Item>
            </Col>
          </Row>

          <Divider>🍽️ 饮食记录</Divider>
          <Row gutter={[8, 8]}>
            <Col>
              <Form.Item name="mealType" label="类型">
                <Select style={{ width: 100 }} placeholder="类型">
                  <Option value="早餐">早餐</Option>
                  <Option value="午餐">午餐</Option>
                  <Option value="晚餐">晚餐</Option>
                  <Option value="加餐">加餐</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="mealFood" label="食物">
                <Input style={{ width: 150 }} placeholder="食物" />
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="mealAmount" label="量">
                <Input style={{ width: 100 }} placeholder="量" />
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="mealTime" label="时间">
                <TimePicker placeholder="时间" />
              </Form.Item>
            </Col>
          </Row>

          <Divider>🚽 排便记录</Divider>
          <Row gutter={[8, 8]}>
            <Col>
              <Form.Item name="bowelType" label="类型">
                <Select style={{ width: 80 }} placeholder="类型">
                  <Option value="大便">大便</Option>
                  <Option value="小便">小便</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="bowelQuantity" label="量">
                <Select style={{ width: 80 }} placeholder="量">
                  <Option value="少量">少量</Option>
                  <Option value="正常">正常</Option>
                  <Option value="大量">大量</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="bowelConsistency" label="状态">
                <Select style={{ width: 80 }} placeholder="状态">
                  <Option value="正常">正常</Option>
                  <Option value="软便">软便</Option>
                  <Option value="腹泻">腹泻</Option>
                  <Option value="便秘">便秘</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="bowelTime" label="时间">
                <TimePicker placeholder="时间" />
              </Form.Item>
            </Col>
          </Row>

          <Divider>🏃 运动记录</Divider>
          <Row gutter={[8, 8]}>
            <Col>
              <Form.Item name="exerciseType" label="类型">
                <Select style={{ width: 100 }} placeholder="类型">
                  <Option value="散步">散步</Option>
                  <Option value="跑步">跑步</Option>
                  <Option value="玩耍">玩耍</Option>
                  <Option value="训练">训练</Option>
                  <Option value="其他">其他</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="exerciseDuration" label="时长(分钟)">
                <InputNumber style={{ width: 100 }} placeholder="分钟" min={0} />
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="exerciseLocation" label="地点">
                <Input style={{ width: 120 }} placeholder="地点" />
              </Form.Item>
            </Col>
            <Col>
              <Form.Item name="exerciseTime" label="时间">
                <TimePicker placeholder="时间" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="notes" label="备注">
            <TextArea rows={3} placeholder="添加备注信息" />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, marginTop: 24 }}>
            <Button type="primary" htmlType="submit" block size="large">
              {editingRecord ? '保存修改' : '添加记录'}
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default DailyRecords;