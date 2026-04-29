import React, { useState, useEffect } from 'react';
import {
  Card,
  List,
  Button,
  Modal,
  Form,
  Select,
  DatePicker,
  Input,
  InputNumber,
  Row,
  Col,
  Tag,
  message,
  Empty,
  Spin,
  Divider,
  Popconfirm,
  Timeline,
  Collapse
} from 'antd';
import { PlusOutlined, DeleteOutlined, EditOutlined, MedicineBoxOutlined } from '@ant-design/icons';
import { medicalRecordApi, petApi } from '../services/api';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;
const { Panel } = Collapse;

const MedicalRecords = () => {
  const [loading, setLoading] = useState(false);
  const [records, setRecords] = useState([]);
  const [pets, setPets] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [selectedPet, setSelectedPet] = useState(null);
  const [form] = Form.useForm();
  const [medicationsForm] = Form.useForm();
  const [labResultsForm] = Form.useForm();

  const [tempMedications, setTempMedications] = useState([]);
  const [tempLabResults, setTempLabResults] = useState([]);

  useEffect(() => {
    fetchData();
  }, [selectedPet]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [petsRes, recordsRes] = await Promise.all([
        petApi.getPets(),
        medicalRecordApi.getRecords(selectedPet ? { petId: selectedPet } : {})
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
    setTempMedications([]);
    setTempLabResults([]);
    setModalVisible(true);
  };

  const handleEdit = (record) => {
    setEditingRecord(record);
    form.setFieldsValue({
      ...record,
      petId: record.petId?._id || record.petId,
      visitDate: dayjs(record.visitDate),
      nextVisitDate: record.nextVisitDate ? dayjs(record.nextVisitDate) : null
    });
    setTempMedications(record.medications || []);
    setTempLabResults(record.labResults || []);
    setModalVisible(true);
  };

  const handleDelete = async (id) => {
    try {
      await medicalRecordApi.deleteRecord(id);
      message.success('记录删除成功');
      fetchData();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleAddMedication = (values) => {
    setTempMedications([...tempMedications, values]);
    medicationsForm.resetFields();
  };

  const handleAddLabResult = (values) => {
    setTempLabResults([...tempLabResults, values]);
    labResultsForm.resetFields();
  };

  const handleSubmit = async (values) => {
    const data = {
      ...values,
      visitDate: values.visitDate.toDate(),
      nextVisitDate: values.nextVisitDate ? values.nextVisitDate.toDate() : null,
      medications: tempMedications,
      labResults: tempLabResults
    };

    try {
      if (editingRecord) {
        await medicalRecordApi.updateRecord(editingRecord._id, data);
        message.success('记录更新成功');
      } else {
        await medicalRecordApi.createRecord(data);
        message.success('记录添加成功');
      }
      setModalVisible(false);
      fetchData();
    } catch (error) {
      message.error(editingRecord ? '更新失败' : '添加失败');
    }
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
        <h2 className="page-title">🏥 就医记录</h2>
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
        <Collapse defaultActiveKey={['0']}>
          {records.map((record, idx) => (
            <Panel
              key={idx}
              header={
                <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', paddingRight: 24 }}>
                  <div>
                    <MedicineBoxOutlined style={{ marginRight: 8, color: '#fa8c16' }} />
                    <strong style={{ fontSize: 16 }}>{record.petId?.name || '未知宠物'}</strong>
                    <Tag style={{ marginLeft: 12 }} color={
                      record.visitType === '手术' ? 'red' :
                      record.visitType === '急诊' ? 'orange' :
                      record.visitType === '疫苗接种' ? 'green' : 'blue'
                    }>
                      {record.visitType}
                    </Tag>
                  </div>
                  <div>
                    <Tag>{dayjs(record.visitDate).format('YYYY-MM-DD')}</Tag>
                    {record.hospital && <Tag color="purple">🏥 {record.hospital}</Tag>}
                  </div>
                </div>
              }
              extra={
                <div onClick={(e) => e.stopPropagation()}>
                  <EditOutlined style={{ marginRight: 12 }} onClick={() => handleEdit(record)} />
                  <Popconfirm
                    title="确定要删除这条记录吗？"
                    onConfirm={() => handleDelete(record._id)}
                    okText="确定"
                    cancelText="取消"
                  >
                    <DeleteOutlined />
                  </Popconfirm>
                </div>
              }
            >
              <Timeline mode="left" className="timeline-custom">
                {record.symptoms && (
                  <Timeline.Item color="blue">
                    <div>
                      <strong style={{ color: '#1890ff' }}>症状描述</strong>
                      <div style={{ marginTop: 8, padding: 12, background: '#f5f5f5', borderRadius: 4 }}>
                        {record.symptoms}
                      </div>
                    </div>
                  </Timeline.Item>
                )}
                {record.diagnosis && (
                  <Timeline.Item color="red">
                    <div>
                      <strong style={{ color: '#ff4d4f' }}>诊断结果</strong>
                      <div style={{ marginTop: 8, padding: 12, background: '#fff2f0', borderRadius: 4 }}>
                        {record.diagnosis}
                      </div>
                    </div>
                  </Timeline.Item>
                )}
                {record.treatment && (
                  <Timeline.Item color="green">
                    <div>
                      <strong style={{ color: '#52c41a' }}>治疗方案</strong>
                      <div style={{ marginTop: 8, padding: 12, background: '#f6ffed', borderRadius: 4 }}>
                        {record.treatment}
                      </div>
                    </div>
                  </Timeline.Item>
                )}
                {record.medications?.length > 0 && (
                  <Timeline.Item color="purple">
                    <div>
                      <strong style={{ color: '#722ed1' }}>用药记录</strong>
                      <div style={{ marginTop: 8 }}>
                        {record.medications.map((med, mIdx) => (
                          <div key={mIdx} style={{ padding: 8, background: '#f9f0ff', borderRadius: 4, marginBottom: 4 }}>
                            <strong>💊 {med.name}</strong>
                            {med.dosage && ` - 剂量: ${med.dosage}`}
                            {med.frequency && ` - 频率: ${med.frequency}`}
                            {med.duration && ` - 持续: ${med.duration}`}
                          </div>
                        ))}
                      </div>
                    </div>
                  </Timeline.Item>
                )}
                {record.labResults?.length > 0 && (
                  <Timeline.Item color="orange">
                    <div>
                      <strong style={{ color: '#fa8c16' }}>检查结果</strong>
                      <div style={{ marginTop: 8 }}>
                        {record.labResults.map((lab, lIdx) => (
                          <div key={lIdx} style={{ padding: 8, background: '#fff7e6', borderRadius: 4, marginBottom: 4 }}>
                            <strong>🔬 {lab.name}</strong>
                            {lab.result && ` - 结果: ${lab.result}`}
                            {lab.referenceRange && ` (参考范围: ${lab.referenceRange})`}
                            {lab.notes && <div style={{ color: '#666', marginTop: 4 }}>{lab.notes}</div>}
                          </div>
                        ))}
                      </div>
                    </div>
                  </Timeline.Item>
                )}
              </Timeline>

              <Divider />

              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
                {record.doctor && (
                  <Tag>👨‍⚕️ 医生: {record.doctor}</Tag>
                )}
                {record.cost > 0 && (
                  <Tag color="red">💰 费用: ¥{record.cost}</Tag>
                )}
                {record.nextVisitDate && (
                  <Tag color="orange">📅 下次复诊: {dayjs(record.nextVisitDate).format('YYYY-MM-DD')}</Tag>
                )}
              </div>

              {record.notes && (
                <div style={{ marginTop: 16, padding: 12, background: '#fffbe6', borderRadius: 4 }}>
                  <strong>备注：</strong>
                  {record.notes}
                </div>
              )}
            </Panel>
          ))}
        </Collapse>
      ) : (
        <Empty
          description="还没有就医记录"
          image={Empty.PRESENTED_IMAGE_SIMPLE}
        >
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加第一条记录
          </Button>
        </Empty>
      )}

      <Modal
        title={editingRecord ? '编辑就医记录' : '添加就医记录'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={700}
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
              <Form.Item
                name="visitDate"
                label="就诊日期"
                rules={[{ required: true, message: '请选择就诊日期' }]}
              >
                <DatePicker style={{ width: '100%' }} placeholder="选择日期" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="hospital" label="医院">
                <Input placeholder="就诊医院名称" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="doctor" label="医生">
                <Input placeholder="主治医生" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="visitType" label="就诊类型">
            <Select placeholder="请选择就诊类型">
              <Option value="常规检查">常规检查</Option>
              <Option value="治疗">治疗</Option>
              <Option value="手术">手术</Option>
              <Option value="疫苗接种">疫苗接种</Option>
              <Option value="急诊">急诊</Option>
              <Option value="其他">其他</Option>
            </Select>
          </Form.Item>

          <Form.Item name="symptoms" label="症状描述">
            <TextArea rows={2} placeholder="描述宠物的症状" />
          </Form.Item>

          <Form.Item name="diagnosis" label="诊断结果">
            <TextArea rows={2} placeholder="医生的诊断结果" />
          </Form.Item>

          <Form.Item name="treatment" label="治疗方案">
            <TextArea rows={2} placeholder="治疗方案和建议" />
          </Form.Item>

          <Divider>💊 用药记录</Divider>
          <Form form={medicationsForm} layout="inline" component="div">
            <Row gutter={[8, 8]}>
              <Col>
                <Form.Item name="name" rules={[{ required: true }]}>
                  <Input style={{ width: 120 }} placeholder="药品名称" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="dosage">
                  <Input style={{ width: 80 }} placeholder="剂量" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="frequency">
                  <Input style={{ width: 100 }} placeholder="服用频率" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="duration">
                  <Input style={{ width: 80 }} placeholder="持续时间" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item>
                  <Button 
                    type="primary" 
                    size="small"
                    onClick={() => {
                      medicationsForm.validateFields()
                        .then(values => {
                          handleAddMedication(values);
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
            {tempMedications.map((med, idx) => (
              <Tag
                key={idx}
                closable
                onClose={() => setTempMedications(tempMedications.filter((_, i) => i !== idx))}
                style={{ marginBottom: 8 }}
              >
                {med.name} {med.dosage && `(${med.dosage})`}
              </Tag>
            ))}
          </div>

          <Divider>🔬 检查结果</Divider>
          <Form form={labResultsForm} layout="inline" component="div">
            <Row gutter={[8, 8]}>
              <Col>
                <Form.Item name="name" rules={[{ required: true }]}>
                  <Input style={{ width: 100 }} placeholder="检查项目" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="result">
                  <Input style={{ width: 100 }} placeholder="结果" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item name="referenceRange">
                  <Input style={{ width: 100 }} placeholder="参考范围" />
                </Form.Item>
              </Col>
              <Col>
                <Form.Item>
                  <Button 
                    type="primary" 
                    size="small"
                    onClick={() => {
                      labResultsForm.validateFields()
                        .then(values => {
                          handleAddLabResult(values);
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
            {tempLabResults.map((lab, idx) => (
              <Tag
                key={idx}
                closable
                onClose={() => setTempLabResults(tempLabResults.filter((_, i) => i !== idx))}
                style={{ marginBottom: 8 }}
              >
                {lab.name}: {lab.result}
              </Tag>
            ))}
          </div>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item name="cost" label="费用 (¥)">
                <InputNumber style={{ width: '100%' }} min={0} precision={2} placeholder="总费用" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="nextVisitDate" label="下次复诊日期">
                <DatePicker style={{ width: '100%' }} placeholder="选择日期" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item name="notes" label="备注">
            <TextArea rows={2} placeholder="其他备注信息" />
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

export default MedicalRecords;