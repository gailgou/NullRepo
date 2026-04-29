import React, { useState, useEffect } from 'react';
import {
  Card,
  Form,
  Input,
  Button,
  Avatar,
  message,
  Spin,
  Divider,
  Statistic,
  Row,
  Col,
  Tag
} from 'antd';
import { UserOutlined, TeamOutlined, FileTextOutlined, ShareAltOutlined } from '@ant-design/icons';
import { authApi, petApi, dailyRecordApi, postApi } from '../services/api';
import useAuthStore from '../store/authStore';

const { TextArea } = Input;

const Profile = () => {
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState({
    petCount: 0,
    recordCount: 0,
    postCount: 0
  });
  const { user, updateUser } = useAuthStore();
  const [form] = Form.useForm();

  useEffect(() => {
    fetchData();
    if (user) {
      form.setFieldsValue({
        nickname: user.nickname || '',
        avatar: user.avatar || '',
        bio: user.bio || ''
      });
    }
  }, [user]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [petsRes, recordsRes, postsRes] = await Promise.all([
        petApi.getPets(),
        dailyRecordApi.getRecords(),
        postApi.getMyPosts()
      ]);

      setStats({
        petCount: petsRes.data?.data?.pets?.length || 0,
        recordCount: recordsRes.data?.data?.records?.length || 0,
        postCount: postsRes.data?.data?.posts?.length || 0
      });
    } catch (error) {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (values) => {
    setLoading(true);
    try {
      const response = await authApi.updateProfile(values);
      if (response.data.success) {
        const updatedUser = response.data.data.user;
        updateUser(updatedUser);
        message.success('个人信息更新成功');
      }
    } catch (error) {
      message.error('更新失败');
    } finally {
      setLoading(false);
    }
  };

  if (loading && !stats.petCount) {
    return (
      <div className="loading-container">
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h2 className="page-title">👤 个人中心</h2>
      </div>

      <Row gutter={[24, 24]}>
        <Col xs={24} lg={8}>
          <Card>
            <div style={{ textAlign: 'center', marginBottom: 24 }}>
              <Avatar
                size={100}
                icon={<UserOutlined />}
                src={user?.avatar}
                style={{ marginBottom: 16 }}
              />
              <h2 style={{ marginBottom: 8 }}>
                {user?.nickname || user?.username}
              </h2>
              <Tag color="blue">@{user?.username}</Tag>
              {user?.email && (
                <div style={{ marginTop: 8, color: '#666' }}>
                  📧 {user?.email}
                </div>
              )}
            </div>

            <Divider>数据统计</Divider>

            <Row gutter={[16, 16]}>
              <Col span={8}>
                <Statistic
                  title="宠物"
                  value={stats.petCount}
                  prefix={<TeamOutlined />}
                  valueStyle={{ fontSize: 24, color: '#1890ff' }}
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="记录"
                  value={stats.recordCount}
                  prefix={<FileTextOutlined />}
                  valueStyle={{ fontSize: 24, color: '#52c41a' }}
                />
              </Col>
              <Col span={8}>
                <Statistic
                  title="动态"
                  value={stats.postCount}
                  prefix={<ShareAltOutlined />}
                  valueStyle={{ fontSize: 24, color: '#fa8c16' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          <Card title="编辑个人信息">
            <Form
              form={form}
              layout="vertical"
              onFinish={handleSubmit}
            >
              <Form.Item
                name="nickname"
                label="昵称"
              >
                <Input placeholder="设置一个昵称" />
              </Form.Item>

              <Form.Item
                name="avatar"
                label="头像URL"
              >
                <Input placeholder="输入头像图片URL" />
              </Form.Item>

              <Form.Item
                name="bio"
                label="个人简介"
              >
                <TextArea
                  rows={4}
                  placeholder="介绍一下自己..."
                  maxLength={200}
                  showCount
                />
              </Form.Item>

              <Form.Item style={{ marginBottom: 0 }}>
                <Button type="primary" htmlType="submit" loading={loading} size="large">
                  保存修改
                </Button>
              </Form.Item>
            </Form>
          </Card>

          <Card title="账号信息" style={{ marginTop: 24 }}>
            <Row gutter={[16, 16]}>
              <Col xs={24} sm={12}>
                <div style={{ padding: 16, background: '#f5f5f5', borderRadius: 8 }}>
                  <div style={{ color: '#666', marginBottom: 4 }}>用户名</div>
                  <div style={{ fontWeight: 500 }}>{user?.username}</div>
                </div>
              </Col>
              <Col xs={24} sm={12}>
                <div style={{ padding: 16, background: '#f5f5f5', borderRadius: 8 }}>
                  <div style={{ color: '#666', marginBottom: 4 }}>邮箱地址</div>
                  <div style={{ fontWeight: 500 }}>{user?.email}</div>
                </div>
              </Col>
            </Row>

            <Divider />

            <div style={{ color: '#999', fontSize: 13 }}>
              <p>💡 提示：</p>
              <ul style={{ paddingLeft: 20 }}>
                <li>用户名和邮箱地址无法修改</li>
                <li>如果需要修改密码，请联系管理员</li>
                <li>您的所有数据仅对您自己可见</li>
              </ul>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Profile;