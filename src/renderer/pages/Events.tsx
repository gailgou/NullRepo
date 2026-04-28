import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { eventAPI } from '../services/api';

const Events: React.FC = () => {
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadEvents = async () => {
      try {
        const response = await eventAPI.getAll();
        if (response.data.success) {
          setEvents(response.data.data.events || []);
        }
      } catch (error) {
        console.error('加载活动失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadEvents();
  }, []);

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>线下活动</h1>
          <p style={styles.subtitle}>发现精彩活动，认识志同道合的朋友</p>
        </div>
        <Link to="/create-event" style={styles.createBtn}>
          + 发布活动
        </Link>
      </div>

      {events.length === 0 ? (
        <div style={styles.emptyState}>
          <span style={styles.emptyIcon}>📅</span>
          <p>暂无活动，快来发布第一个吧！</p>
        </div>
      ) : (
        <div style={styles.eventList}>
          {events.map((event) => (
            <Link 
              key={event.id} 
              to={`/events/${event.id}`}
              style={styles.eventCard}
            >
              <div style={styles.eventDate}>
                <span style={styles.eventMonth}>
                  {new Date(event.event_date).toLocaleDateString('zh-CN', { month: 'short' })}
                </span>
                <span style={styles.eventDay}>
                  {new Date(event.event_date).getDate()}
                </span>
              </div>
              
              <div style={styles.eventInfo}>
                <h3 style={styles.eventTitle}>{event.title}</h3>
                <p style={styles.eventDesc}>
                  {event.description.length > 80 ? event.description.substring(0, 80) + '...' : event.description}
                </p>
                <div style={styles.eventMeta}>
                  <span style={styles.eventLocation}>📍 {event.location}</span>
                  <span style={styles.eventParticipants}>
                    👥 {event.current_participants || 0}/{event.max_participants}
                  </span>
                </div>
              </div>

              <div style={styles.eventCreator}>
                <span style={styles.creatorAvatar}>{event.avatar || '👤'}</span>
                <span style={styles.creatorName}>{event.username}</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

const EventDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [event, setEvent] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    
    const loadEvent = async () => {
      try {
        const response = await eventAPI.getById(parseInt(id));
        if (response.data.success) {
          setEvent(response.data.data);
        }
      } catch (error) {
        console.error('加载活动详情失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadEvent();
  }, [id]);

  const handleRegister = async () => {
    if (!id) return;
    try {
      await eventAPI.register(parseInt(id));
      alert('报名成功！');
      // 重新加载数据
      const response = await eventAPI.getById(parseInt(id));
      if (response.data.success) {
        setEvent(response.data.data);
      }
    } catch (error: any) {
      alert(error.message || '报名失败');
    }
  };

  const handleCancel = async () => {
    if (!id) return;
    try {
      await eventAPI.cancel(parseInt(id));
      alert('取消报名成功！');
      // 重新加载数据
      const response = await eventAPI.getById(parseInt(id));
      if (response.data.success) {
        setEvent(response.data.data);
      }
    } catch (error: any) {
      alert(error.message || '取消报名失败');
    }
  };

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  if (!event) {
    return <div style={styles.error}>活动不存在</div>;
  }

  const isFull = (event.current_participants || 0) >= event.max_participants;

  return (
    <div style={styles.detailContainer}>
      <button onClick={() => navigate(-1)} style={styles.backBtn}>
        ← 返回
      </button>

      <div style={styles.detailHeader}>
        <div style={styles.detailDate}>
          <span style={styles.detailMonth}>
            {new Date(event.event_date).toLocaleDateString('zh-CN', { month: 'short' })}
          </span>
          <span style={styles.detailDay}>
            {new Date(event.event_date).getDate()}
          </span>
        </div>
        
        <div style={styles.detailInfo}>
          <h1 style={styles.detailTitle}>{event.title}</h1>
          <div style={styles.detailMeta}>
            <span style={styles.detailLocation}>📍 {event.location}</span>
            <span style={styles.detailTime}>
              ⏰ {new Date(event.event_date).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
        </div>
      </div>

      <div style={styles.contentSection}>
        <h3 style={styles.sectionTitle}>活动介绍</h3>
        <p style={styles.contentText}>{event.description}</p>
      </div>

      <div style={styles.infoSection}>
        <div style={styles.infoItem}>
          <span style={styles.infoLabel}>主办方</span>
          <span style={styles.infoValue}>
            {event.avatar || '👤'} {event.username}
          </span>
        </div>
        <div style={styles.infoItem}>
          <span style={styles.infoLabel}>活动名额</span>
          <span style={styles.infoValue}>
            {event.current_participants || 0} / {event.max_participants} 人
            {isFull && <span style={styles.fullTag}>(已满)</span>}
          </span>
        </div>
      </div>

      {event.registrations && event.registrations.length > 0 && (
        <div style={styles.registrationsSection}>
          <h3 style={styles.sectionTitle}>已报名 ({event.registrations.length})</h3>
          <div style={styles.participants}>
            {event.registrations.map((reg: any) => (
              <div key={reg.id} style={styles.participant}>
                <span style={styles.participantAvatar}>{reg.avatar || '👤'}</span>
                <span style={styles.participantName}>{reg.username}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={styles.actionSection}>
        {event.isRegistered ? (
          <button onClick={handleCancel} style={styles.cancelBtn}>
            取消报名
          </button>
        ) : isFull ? (
          <button disabled style={styles.fullBtn}>
            名额已满
          </button>
        ) : (
          <button onClick={handleRegister} style={styles.registerBtn}>
            立即报名
          </button>
        )}
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    gap: '24px'
  },
  loading: {
    textAlign: 'center',
    padding: '40px',
    color: '#666'
  },
  error: {
    textAlign: 'center',
    padding: '40px',
    color: '#ff4d4f'
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center'
  },
  title: {
    fontSize: '28px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '8px'
  },
  subtitle: {
    color: '#666'
  },
  createBtn: {
    padding: '12px 24px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    textDecoration: 'none',
    fontSize: '14px',
    fontWeight: '500'
  },
  emptyState: {
    textAlign: 'center',
    padding: '60px',
    backgroundColor: '#fff',
    borderRadius: '12px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  emptyIcon: {
    fontSize: '64px',
    display: 'block',
    marginBottom: '16px'
  },
  eventList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '16px'
  },
  eventCard: {
    display: 'flex',
    gap: '20px',
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    textDecoration: 'none',
    color: 'inherit',
    transition: 'all 0.2s'
  },
  eventDate: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    width: '80px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '12px',
    flexShrink: 0
  },
  eventMonth: {
    fontSize: '12px',
    marginBottom: '4px'
  },
  eventDay: {
    fontSize: '28px',
    fontWeight: 'bold'
  },
  eventInfo: {
    flex: 1
  },
  eventTitle: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '8px'
  },
  eventDesc: {
    color: '#666',
    fontSize: '14px',
    lineHeight: '1.6',
    marginBottom: '12px'
  },
  eventMeta: {
    display: 'flex',
    gap: '20px',
    fontSize: '13px',
    color: '#999'
  },
  eventLocation: {},
  eventParticipants: {},
  eventCreator: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px'
  },
  creatorAvatar: {
    fontSize: '36px'
  },
  creatorName: {
    fontSize: '13px',
    color: '#666'
  },
  detailContainer: {
    display: 'flex',
    flexDirection: 'column',
    gap: '24px'
  },
  backBtn: {
    alignSelf: 'flex-start',
    padding: '8px 16px',
    backgroundColor: '#f5f5f5',
    color: '#666',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  detailHeader: {
    display: 'flex',
    gap: '24px',
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  detailDate: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    width: '100px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '12px',
    flexShrink: 0
  },
  detailMonth: {
    fontSize: '14px',
    marginBottom: '4px'
  },
  detailDay: {
    fontSize: '36px',
    fontWeight: 'bold'
  },
  detailInfo: {
    flex: 1
  },
  detailTitle: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '12px'
  },
  detailMeta: {
    display: 'flex',
    gap: '24px'
  },
  detailLocation: {
    color: '#666'
  },
  detailTime: {
    color: '#666'
  },
  contentSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  sectionTitle: {
    fontSize: '16px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '16px'
  },
  contentText: {
    color: '#666',
    fontSize: '15px',
    lineHeight: '1.8'
  },
  infoSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    display: 'flex',
    flexDirection: 'column',
    gap: '16px'
  },
  infoItem: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '12px 0',
    borderBottom: '1px solid #f0f0f0'
  },
  infoLabel: {
    color: '#666',
    fontSize: '14px'
  },
  infoValue: {
    color: '#333',
    fontSize: '14px',
    fontWeight: '500'
  },
  fullTag: {
    marginLeft: '8px',
    color: '#ff4d4f'
  },
  registrationsSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  participants: {
    display: 'flex',
    gap: '20px',
    flexWrap: 'wrap'
  },
  participant: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px'
  },
  participantAvatar: {
    fontSize: '40px'
  },
  participantName: {
    fontSize: '13px',
    color: '#666'
  },
  actionSection: {
    display: 'flex',
    justifyContent: 'center'
  },
  registerBtn: {
    padding: '14px 48px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '16px',
    fontWeight: '500',
    cursor: 'pointer'
  },
  cancelBtn: {
    padding: '14px 48px',
    backgroundColor: '#ff4d4f',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '16px',
    fontWeight: '500',
    cursor: 'pointer'
  },
  fullBtn: {
    padding: '14px 48px',
    backgroundColor: '#d9d9d9',
    color: '#999',
    borderRadius: '8px',
    fontSize: '16px',
    fontWeight: '500',
    cursor: 'not-allowed'
  }
};

export { Events, EventDetail };
