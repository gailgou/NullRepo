import React, { useState, useEffect } from 'react';
import { Card, Statistic, Row, Col, List, Tag, Empty, Spin, message } from 'antd';
import {
  TeamOutlined,
  FileTextOutlined,
  BellOutlined,
  MedicineBoxOutlined,
  CalendarOutlined,
  ClockCircleOutlined
} from '@ant-design/icons';
import { petApi, reminderApi, dailyRecordApi, medicalRecordApi } from '../services/api';
import dayjs from 'dayjs';

const Dashboard = () => {
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    petCount: 0,
    reminderCount: 0,
    recordCount: 0,
    medicalCount: 0
  });
  const [upcomingReminders, setUpcomingReminders] = useState([]);
  const [recentRecords, setRecentRecords] = useState([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const [petsRes, remindersRes, recordsRes, medicalRes] = await Promise.all([
        petApi.getPets(),
        reminderApi.getReminders({ upcoming: 'true' }),
        dailyRecordApi.getRecords(),
        medicalRecordApi.getRecords()
      ]);

      setStats({
        petCount: petsRes.data?.data?.pets?.length || 0,
        reminderCount: remindersRes.data?.data?.reminders?.length || 0,
        recordCount: recordsRes.data?.data?.records?.length || 0,
        medicalCount: medicalRes.data?.data?.records?.length || 0
      });

      setUpcomingReminders(remindersRes.data?.data?.reminders?.slice(0, 5) || []);
      setRecentRecords(recordsRes.data?.data?.records?.slice(0, 5) || []);
    } catch (error) {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const getTypeColor = (type) => {
    const colors = {
      '疫苗': 'blue',
      '驱虫': 'green',
      '体检': 'orange',
      '其他': 'purple'
    };
    return colors[type] || 'default';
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
      <Row gutter={[24, 24]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="我的宠物"
              value={stats.petCount}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="待办提醒"
              value={stats.reminderCount}
              prefix={<BellOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="日常记录"
              value={stats.recordCount}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="就医记录"
              value={stats.medicalCount}
              prefix={<MedicineBoxOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="即将到期的提醒" extra={<Tag color="blue">待办事项</Tag>}>
            {upcomingReminders.length > 0 ? (
              <List
                dataSource={upcomingReminders}
                renderItem={(item) => (
                  <List.Item
                    actions={[
                      <Tag key="type" color={getTypeColor(item.type)}>
                        {item.type}
                      </Tag>
                    ]}
                  >
                    <List.Item.Meta
                      avatar={
                        <div
                          className={`reminder-type ${item.type}`}
                          style={{ width: 40, height: 40 }}
                        >
                          {item.type === '疫苗' ? '💉' : item.type === '驱虫' ? '🐛' : item.type === '体检' ? '🏥' : '📋'}
                        </div>
                      }
                      title={item.title}
                      description={
                        <div>
                          <CalendarOutlined style={{ marginRight: 8 }} />
                          {dayjs(item.reminderDate).format('YYYY-MM-DD')}
                          <ClockCircleOutlined style={{ marginLeft: 16, marginRight: 8 }} />
                          {item.reminderTime}
                          {item.petId && (
                            <span style={{ marginLeft: 16, color: '#666' }}>
                              🐾 {item.petId?.name}
                            </span>
                          )}
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Empty description="暂无待办提醒" />
            )}
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="最近的日常记录" extra={<Tag color="green">记录</Tag>}>
            {recentRecords.length > 0 ? (
              <List
                dataSource={recentRecords}
                renderItem={(item) => (
                  <List.Item>
                    <List.Item.Meta
                      title={
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                          <span>{item.petId?.name || '未命名宠物'}</span>
                          <span style={{ color: '#999', fontSize: 12 }}>
                            {dayjs(item.recordDate).format('YYYY-MM-DD')}
                          </span>
                        </div>
                      }
                      description={
                        <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
                          {item.meals?.length > 0 && (
                            <Tag>🍽️ 饮食: {item.meals.length} 次</Tag>
                          )}
                          {item.bowelMovements?.length > 0 && (
                            <Tag>🚽 排便: {item.bowelMovements.length} 次</Tag>
                          )}
                          {item.exercises?.length > 0 && (
                            <Tag>🏃 运动: {item.exercises.length} 次</Tag>
                          )}
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            ) : (
              <Empty description="暂无日常记录" />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;