import React, { useState, useEffect } from 'react';
import {
  Card,
  List,
  Button,
  Modal,
  Form,
  Input,
  Select,
  DatePicker,
  InputNumber,
  Switch,
  message,
  Popconfirm,
  Empty,
  Spin,
  Avatar
} from 'antd';
import {
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  TeamOutlined,
  UserOutlined
} from '@ant-design/icons';
import { petApi } from '../services/api';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const Pets = () => {
  const [loading, setLoading] = useState(false);
  const [pets, setPets] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingPet, setEditingPet] = useState(null);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchPets();
  }, []);

  const fetchPets = async () => {
    setLoading(true);
    try {
      const response = await petApi.getPets();
      setPets(response.data?.data?.pets || []);
    } catch (error) {
      message.error('获取宠物列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = () => {
    setEditingPet(null);
    form.resetFields();
    setModalVisible(true);
  };

  const handleEdit = (pet) => {
    setEditingPet(pet);
    form.setFieldsValue({
      ...pet,
      birthDate: pet.birthDate ? dayjs(pet.birthDate) : null
    });
    setModalVisible(true);
  };

  const handleDelete = async (id) => {
    try {
      await petApi.deletePet(id);
      message.success('宠物删除成功');
      fetchPets();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleSubmit = async (values) => {
    try {
      if (editingPet) {
        await petApi.updatePet(editingPet._id, values);
        message.success('宠物信息更新成功');
      } else {
        await petApi.createPet(values);
        message.success('宠物添加成功');
      }
      setModalVisible(false);
      fetchPets();
    } catch (error) {
      message.error(editingPet ? '更新失败' : '添加失败');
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
        <h2 className="page-title">🐾 我的宠物</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
          添加宠物
        </Button>
      </div>

      {pets.length > 0 ? (
        <List
          grid={{ gutter: 24, xs: 1, sm: 2, md: 2, lg: 3, xl: 3 }}
          dataSource={pets}
          renderItem={(pet) => (
            <List.Item>
              <Card
                hoverable
                className="pet-card"
                actions={[
                  <EditOutlined key="edit" onClick={() => handleEdit(pet)} />,
                  <Popconfirm
                    title="确定要删除这个宠物吗？"
                    onConfirm={() => handleDelete(pet._id)}
                    okText="确定"
                    cancelText="取消"
                  >
                    <DeleteOutlined key="delete" />
                  </Popconfirm>
                ]}
              >
                <Card.Meta
                  avatar={
                    pet.avatar ? (
                      <img src={pet.avatar} alt={pet.name} className="pet-avatar" />
                    ) : (
                      <Avatar
                        size={80}
                        icon={<TeamOutlined />}
                        style={{ backgroundColor: '#1890ff' }}
                      />
                    )
                  }
                  title={
                    <div>
                      <span style={{ fontSize: 18, fontWeight: 600 }}>{pet.name}</span>
                      <span style={{ marginLeft: 8 }}>
                        {pet.gender === '公' ? '♂' : pet.gender === '母' ? '♀' : ''}
                      </span>
                    </div>
                  }
                  description={
                    <div style={{ marginTop: 8 }}>
                      <div>
                        <strong>种类：</strong>
                        {pet.species}
                        {pet.breed && ` (${pet.breed})`}
                      </div>
                      {pet.birthDate && (
                        <div>
                          <strong>生日：</strong>
                          {dayjs(pet.birthDate).format('YYYY-MM-DD')}
                        </div>
                      )}
                      {pet.weight && (
                        <div>
                          <strong>体重：</strong>
                          {pet.weight} kg
                        </div>
                      )}
                      <div>
                        <strong>绝育：</strong>
                        {pet.isNeutered ? '已绝育' : '未绝育'}
                      </div>
                      {pet.description && (
                        <div style={{ marginTop: 8, color: '#666' }}>
                          {pet.description}
                        </div>
                      )}
                    </div>
                  }
                />
              </Card>
            </List.Item>
          )}
        />
      ) : (
        <Empty
          description="还没有添加宠物"
          image={Empty.PRESENTED_IMAGE_SIMPLE}
        >
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            添加第一个宠物
          </Button>
        </Empty>
      )}

      <Modal
        title={editingPet ? '编辑宠物信息' : '添加新宠物'}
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
            name="name"
            label="宠物名称"
            rules={[{ required: true, message: '请输入宠物名称' }]}
          >
            <Input placeholder="请输入宠物名称" />
          </Form.Item>

          <Form.Item
            name="species"
            label="宠物种类"
            rules={[{ required: true, message: '请选择宠物种类' }]}
          >
            <Select placeholder="请选择宠物种类">
              <Option value="狗">🐕 狗</Option>
              <Option value="猫">🐱 猫</Option>
              <Option value="鸟">🐦 鸟</Option>
              <Option value="兔子">🐰 兔子</Option>
              <Option value="仓鼠">🐹 仓鼠</Option>
              <Option value="其他">🦜 其他</Option>
            </Select>
          </Form.Item>

          <Form.Item name="breed" label="品种">
            <Input placeholder="例如：金毛、布偶等" />
          </Form.Item>

          <Form.Item name="gender" label="性别">
            <Select placeholder="请选择性别">
              <Option value="公">♂ 公</Option>
              <Option value="母">♀ 母</Option>
              <Option value="未知">未知</Option>
            </Select>
          </Form.Item>

          <Form.Item name="birthDate" label="出生日期">
            <DatePicker style={{ width: '100%' }} placeholder="选择出生日期" />
          </Form.Item>

          <Form.Item name="weight" label="体重 (kg)">
            <InputNumber
              style={{ width: '100%' }}
              min={0}
              max={200}
              step={0.1}
              placeholder="请输入体重"
            />
          </Form.Item>

          <Form.Item name="isNeutered" label="是否绝育" valuePropName="checked">
            <Switch checkedChildren="是" unCheckedChildren="否" />
          </Form.Item>

          <Form.Item name="avatar" label="头像URL">
            <Input placeholder="请输入头像图片URL（可选）" />
          </Form.Item>

          <Form.Item name="description" label="描述">
            <TextArea rows={3} placeholder="添加一些关于宠物的描述" />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0 }}>
            <Button type="primary" htmlType="submit" block size="large">
              {editingPet ? '保存修改' : '添加宠物'}
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Pets;