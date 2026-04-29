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
  const [mealsForm] = Form.useForm();
  const [bowelForm] = Form.useForm();
  const [exerciseForm] = Form.useForm();

  const [tempMeals, setTempMeals] = useState([]);
  const [tempBowels, setTempBowels] = useState([]);
  const [tempExercises, setTempExercises] = useState([]);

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
    setTempMeals([]);
    setTempBowels([]);
    setTempExercises([]);
    setModalVisible(true);
  };

  const handleEdit = (record) => {
    setEditingRecord(record);
    form.setFieldsValue({
      petId: record.petId?._id || record.petId,
      recordDate: dayjs(record.recordDate),
      notes: record.notes
    });
    setTempMeals(record.meals || []);
    setTempBowels(record.bowelMovements || []);
    setTempExercises(record.exercises || []);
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

  const handleAddMeal = (values) => {
    setTempMeals([
      ...tempMeals,
      {
        ...values,
        time: values.time ? values.time.toDate() : new Date()
      }
    ]);
    mealsForm.resetFields();
  };

  const handleAddBowel = (values) => {
    setTempBowels([
      ...tempBowels,
      {
        ...values,
        time: values.time ? values.time.toDate() : new Date()
      }
    ]);
    bowelForm.resetFields();
  };

  const handleAddExercise = (values) => {
    setTempExercises([
      ...tempExercises,
      {
        ...values,
        time: values.time ? values.time.toDate() : new Date()
      }
    ]);
    exerciseForm.resetFields();
  };

  const handleSubmit = async (values) => {
    const data = {
      ...values,
      recordDate: values.recordDate ? values.recordDate.toDate() : new Date(),
      meals: tempMeals,
      bowelMovements: tempBowels,
      exercises: tempExercises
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
          <Form form={mealsForm} layout="inline" component="div">
            <Row gutter={[8, 8]}>
              <Col>
                <Form.Item name="type" rules={[{ required: true }]}>
                  <Select style={{ width: 100 }} placeholder="类型">
                    <Option value="早餐">早餐</Option>
                    <Option value="午餐">午餐</Option>
                    <Option value="晚餐">晚餐</Option>
                    <Option value="加餐">加餐</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="food" rules={[{ required: true }]}>
                  <Input style={{ width: 150 }} placeholder="食物" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="amount">
                  <Input style={{ width: 100 }} placeholder="量" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="time">
                  <TimePicker placeholder="时间" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item>
                  <Button 
                    type="primary" 
                    onClick={() => {
                      mealsForm.validateFields()
                        .then(values => {
                          handleAddMeal(values);
                        })
                        .catch(errorInfo => {
                          console.log('表单验证失败:', errorInfo);
                        });
                    }}
                  >
                    添加
                  </Button>
                </Form.Item>
              </Col>
            </Row>
          </Form>
          <div style={{ marginBottom: 16 }}>
            {tempMeals.map((meal, idx) => (
              <Tag
                key={idx}
                closable
                onClose={() => setTempMeals(tempMeals.filter((_, i) => i !== idx))}
                style={{ marginBottom: 8 }}
              >
                {meal.type}: {meal.food} {meal.amount && `(${meal.amount})`}
              </Tag>
            ))}
          </div>

          <Divider>🚽 排便记录</Divider>
          <Form form={bowelForm} layout="inline" component="div">
            <Row gutter={[8, 8]}>
              <Col>
                <Form.Item name="type" rules={[{ required: true }]}>
                  <Select style={{ width: 80 }} placeholder="类型">
                    <Option value="大便">大便</Option>
                    <Option value="小便">小便</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="quantity">
                  <Select style={{ width: 80 }} placeholder="量">
                    <Option value="少量">少量</Option>
                    <Option value="正常">正常</Option>
                    <Option value="大量">大量</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="consistency">
                  <Select style={{ width: 80 }} placeholder="状态">
                    <Option value="正常">正常</Option>
                    <Option value="软便">软便</Option>
                    <Option value="腹泻">腹泻</Option>
                    <Option value="便秘">便秘</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="time">
                  <TimePicker placeholder="时间" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item>
                  <Button 
                    type="primary" 
                    onClick={() => {
                      bowelForm.validateFields()
                        .then(values => {
                          handleAddBowel(values);
                        })
                        .catch(errorInfo => {
                          console.log('表单验证失败:', errorInfo);
                        });
                    }}
                  >
                    添加
                  </Button>
                </Form.Item>
              </Col>
            </Row>
          </Form>
          <div style={{ marginBottom: 16 }}>
            {tempBowels.map((bowel, idx) => (
              <Tag
                key={idx}
                closable
                onClose={() => setTempBowels(tempBowels.filter((_, i) => i !== idx))}
                style={{ marginBottom: 8 }}
              >
                {bowel.type} - {bowel.quantity} - {bowel.consistency}
              </Tag>
            ))}
          </div>

          <Divider>🏃 运动记录</Divider>
          <Form form={exerciseForm} layout="inline" component="div">
            <Row gutter={[8, 8]}>
              <Col>
                <Form.Item name="type">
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
                <Form.Item name="duration">
                  <InputNumber style={{ width: 100 }} placeholder="分钟" min={0} />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="location">
                  <Input style={{ width: 120 }} placeholder="地点" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="time">
                  <TimePicker placeholder="时间" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item>
                  <Button 
                    type="primary" 
                    onClick={() => {
                      exerciseForm.validateFields()
                        .then(values => {
                          handleAddExercise(values);
                        })
                        .catch(errorInfo => {
                          console.log('表单验证失败:', errorInfo);
                        });
                    }}
                  >
                    添加
                  </Button>
                </Form.Item>
              </Col>
            </Row>
          </Form>
          <div style={{ marginBottom: 16 }}>
            {tempExercises.map((exercise, idx) => (
              <Tag
                key={idx}
                closable
                onClose={() => setTempExercises(tempExercises.filter((_, i) => i !== idx))}
                style={{ marginBottom: 8 }}
              >
                {exercise.type}: {exercise.duration} 分钟
                {exercise.location && ` @ ${exercise.location}`}
              </Tag>
            ))}
          </div>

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