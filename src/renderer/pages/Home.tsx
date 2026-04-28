import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { postAPI, hobbyAPI, eventAPI } from '../services/api';

const Home: React.FC = () => {
  const { user } = useAuth();
  const [posts, setPosts] = useState<any[]>([]);
  const [hobbies, setHobbies] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      try {
        const [postsRes, hobbiesRes, eventsRes] = await Promise.all([
          postAPI.getAll({ limit: 10 }),
          hobbyAPI.getAll(),
          eventAPI.getAll({ limit: 5 })
        ]);

        if (postsRes.data.success) {
          setPosts(postsRes.data.data.posts || []);
        }
        if (hobbiesRes.data.success) {
          setHobbies(hobbiesRes.data.data || []);
        }
        if (eventsRes.data.success) {
          setEvents(eventsRes.data.data.events || []);
        }
      } catch (error) {
        console.error('加载数据失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return (
      <div style={styles.loading}>
        <div style={styles.loadingText}>加载中...</div>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.welcome}>
        <div style={styles.welcomeLeft}>
          <h1 style={styles.welcomeTitle}>
            欢迎回来，{user?.username}！
          </h1>
          <p style={styles.welcomeDesc}>
            发现新的兴趣，认识志同道合的朋友
          </p>
        </div>
        <div style={styles.welcomeIcons}>
          <span style={styles.welcomeIcon}>🎨</span>
          <span style={styles.welcomeIcon}>📷</span>
          <span style={styles.welcomeIcon}>🎵</span>
          <span style={styles.welcomeIcon}>📚</span>
        </div>
      </div>

      <div style={styles.content}>
        <div style={styles.mainContent}>
          <div style={styles.section}>
            <div style={styles.sectionHeader}>
              <h2 style={styles.sectionTitle}>最新动态</h2>
              <Link to="/create" style={styles.viewAll}>发布动态</Link>
            </div>
            
            {posts.length === 0 ? (
              <div style={styles.emptyState}>
                <span style={styles.emptyIcon}>📝</span>
                <p>还没有动态，去发布第一条吧！</p>
              </div>
            ) : (
              <div style={styles.postList}>
                {posts.map((post) => (
                  <Link 
                    key={post.id} 
                    to={`/posts/${post.id}`}
                    style={styles.postCard}
                  >
                    <div style={styles.postHeader}>
                      <span style={styles.postAvatar}>{post.avatar || '👤'}</span>
                      <div>
                        <div style={styles.postAuthor}>{post.username}</div>
                        <div style={styles.postMeta}>
                          {post.hobby_name && <span style={styles.postHobby}>#{post.hobby_name}</span>}
                          <span style={styles.postTime}>
                            {new Date(post.created_at).toLocaleDateString()}
                          </span>
                        </div>
                      </div>
                    </div>
                    <h3 style={styles.postTitle}>{post.title}</h3>
                    <p style={styles.postContent}>
                      {post.content.length > 150 ? post.content.substring(0, 150) + '...' : post.content}
                    </p>
                    <div style={styles.postFooter}>
                      <span style={styles.postStat}>💬 {post.comment_count || 0}</span>
                      <span style={styles.postStat}>❤️ {post.like_count || 0}</span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>

        <div style={styles.sidebar}>
          <div style={styles.sidebarCard}>
            <h3 style={styles.sidebarTitle}>兴趣圈</h3>
            <div style={styles.hobbyGrid}>
              {hobbies.map((hobby) => (
                <Link
                  key={hobby.id}
                  to={`/hobbies/${hobby.id}`}
                  style={{
                    ...styles.hobbyItem,
                    backgroundColor: hobby.color ? hobby.color + '20' : '#f5f5f5'
                  }}
                >
                  <span style={styles.hobbyIcon}>{hobby.icon || '🎯'}</span>
                  <span style={styles.hobbyName}>{hobby.name}</span>
                </Link>
              ))}
            </div>
            <Link to="/hobbies" style={styles.sidebarLink}>查看全部兴趣圈 →</Link>
          </div>

          <div style={styles.sidebarCard}>
            <h3 style={styles.sidebarTitle}>近期活动</h3>
            {events.length === 0 ? (
              <div style={styles.emptyState}>
                <span style={styles.emptyIcon}>📅</span>
                <p>暂无活动</p>
              </div>
            ) : (
              <div style={styles.eventList}>
                {events.map((event) => (
                  <Link
                    key={event.id}
                    to={`/events/${event.id}`}
                    style={styles.eventItem}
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
                      <div style={styles.eventTitle}>{event.title}</div>
                      <div style={styles.eventLocation}>
                        📍 {event.location}
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            )}
            <Link to="/events" style={styles.sidebarLink}>查看全部活动 →</Link>
          </div>
        </div>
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
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    height: '400px'
  },
  loadingText: {
    fontSize: '18px',
    color: '#666'
  },
  welcome: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '32px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    borderRadius: '16px',
    color: '#fff'
  },
  welcomeLeft: {
    flex: 1
  },
  welcomeTitle: {
    fontSize: '28px',
    fontWeight: 'bold',
    marginBottom: '8px'
  },
  welcomeDesc: {
    fontSize: '16px',
    opacity: 0.9
  },
  welcomeIcons: {
    display: 'flex',
    gap: '16px'
  },
  welcomeIcon: {
    fontSize: '40px',
    opacity: 0.8
  },
  content: {
    display: 'grid',
    gridTemplateColumns: '1fr 320px',
    gap: '24px'
  },
  mainContent: {
    display: 'flex',
    flexDirection: 'column',
    gap: '24px'
  },
  section: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '20px'
  },
  sectionTitle: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#333'
  },
  viewAll: {
    color: '#1890ff',
    textDecoration: 'none',
    fontSize: '14px'
  },
  emptyState: {
    textAlign: 'center',
    padding: '40px',
    color: '#999'
  },
  emptyIcon: {
    fontSize: '48px',
    display: 'block',
    marginBottom: '12px'
  },
  postList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '16px'
  },
  postCard: {
    padding: '20px',
    backgroundColor: '#fafafa',
    borderRadius: '12px',
    textDecoration: 'none',
    color: 'inherit',
    transition: 'all 0.2s'
  },
  postHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    marginBottom: '12px'
  },
  postAvatar: {
    fontSize: '36px'
  },
  postAuthor: {
    fontWeight: '500',
    color: '#333',
    marginBottom: '4px'
  },
  postMeta: {
    display: 'flex',
    gap: '12px',
    alignItems: 'center'
  },
  postHobby: {
    color: '#1890ff',
    fontSize: '12px'
  },
  postTime: {
    color: '#999',
    fontSize: '12px'
  },
  postTitle: {
    fontSize: '16px',
    fontWeight: '500',
    color: '#333',
    marginBottom: '8px'
  },
  postContent: {
    fontSize: '14px',
    color: '#666',
    lineHeight: '1.6',
    marginBottom: '12px'
  },
  postFooter: {
    display: 'flex',
    gap: '20px'
  },
  postStat: {
    fontSize: '13px',
    color: '#999'
  },
  sidebar: {
    display: 'flex',
    flexDirection: 'column',
    gap: '24px'
  },
  sidebarCard: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  sidebarTitle: {
    fontSize: '16px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '16px'
  },
  hobbyGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(2, 1fr)',
    gap: '12px'
  },
  hobbyItem: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px',
    padding: '16px',
    borderRadius: '8px',
    textDecoration: 'none',
    color: 'inherit',
    transition: 'all 0.2s'
  },
  hobbyIcon: {
    fontSize: '28px'
  },
  hobbyName: {
    fontSize: '13px',
    color: '#333'
  },
  sidebarLink: {
    display: 'block',
    marginTop: '16px',
    paddingTop: '16px',
    borderTop: '1px solid #f0f0f0',
    color: '#1890ff',
    textDecoration: 'none',
    fontSize: '13px',
    textAlign: 'center'
  },
  eventList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '12px'
  },
  eventItem: {
    display: 'flex',
    gap: '12px',
    padding: '12px',
    backgroundColor: '#fafafa',
    borderRadius: '8px',
    textDecoration: 'none',
    color: 'inherit'
  },
  eventDate: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    width: '50px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    padding: '8px'
  },
  eventMonth: {
    fontSize: '10px'
  },
  eventDay: {
    fontSize: '18px',
    fontWeight: 'bold'
  },
  eventInfo: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'center',
    gap: '4px'
  },
  eventTitle: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#333'
  },
  eventLocation: {
    fontSize: '12px',
    color: '#999'
  }
};

export default Home;
