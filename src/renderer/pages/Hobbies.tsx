import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { hobbyAPI, postAPI, groupAPI } from '../services/api';

const Hobbies: React.FC = () => {
  const [hobbies, setHobbies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const { user, bindHobby, unbindHobby } = useAuth();

  useEffect(() => {
    const loadHobbies = async () => {
      try {
        const response = await hobbyAPI.getAll();
        if (response.data.success) {
          setHobbies(response.data.data || []);
        }
      } catch (error) {
        console.error('加载兴趣圈失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadHobbies();
  }, []);

  const handleBindHobby = async (hobbyId: number) => {
    try {
      await bindHobby(hobbyId);
      alert('绑定成功！');
    } catch (error: any) {
      alert(error.message || '绑定失败');
    }
  };

  const handleUnbindHobby = async (hobbyId: number) => {
    try {
      await unbindHobby(hobbyId);
      alert('解绑成功！');
    } catch (error: any) {
      alert(error.message || '解绑失败');
    }
  };

  const isUserBound = (hobbyId: number) => {
    return user?.hobbies?.some((h: any) => h.id === hobbyId) || false;
  };

  if (loading) {
    return (
      <div style={styles.loading}>加载中...</div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>兴趣圈</h1>
        <p style={styles.subtitle}>发现你的兴趣，加入志同道合的圈子</p>
      </div>

      <div style={styles.grid}>
        {hobbies.map((hobby) => (
          <div
            key={hobby.id}
            style={{
              ...styles.card,
              borderColor: hobby.color || '#e8e8e8'
            }}
          >
            <div style={styles.cardHeader}>
              <span style={styles.hobbyIcon}>{hobby.icon || '🎯'}</span>
              <h3 style={styles.hobbyName}>{hobby.name}</h3>
            </div>
            
            <p style={styles.hobbyDesc}>
              {hobby.description || '暂无描述'}
            </p>

            <div style={styles.cardActions}>
              <Link 
                to={`/hobbies/${hobby.id}`}
                style={styles.viewBtn}
              >
                查看详情
              </Link>
              
              {isUserBound(hobby.id) ? (
                <button
                  onClick={() => handleUnbindHobby(hobby.id)}
                  style={styles.unbindBtn}
                >
                  已绑定
                </button>
              ) : (
                <button
                  onClick={() => handleBindHobby(hobby.id)}
                  style={styles.bindBtn}
                >
                  绑定兴趣
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const HobbyDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user, bindHobby, unbindHobby } = useAuth();
  const [hobby, setHobby] = useState<any>(null);
  const [posts, setPosts] = useState<any[]>([]);
  const [groups, setGroups] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<'posts' | 'groups'>('posts');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    
    const loadData = async () => {
      try {
        const [hobbyRes, postsRes, groupsRes] = await Promise.all([
          hobbyAPI.getById(parseInt(id)),
          postAPI.getAll({ hobbyId: parseInt(id), limit: 10 }),
          hobbyAPI.getGroups(parseInt(id))
        ]);

        if (hobbyRes.data.success) {
          setHobby(hobbyRes.data.data);
        }
        if (postsRes.data.success) {
          setPosts(postsRes.data.data.posts || []);
        }
        if (groupsRes.data.success) {
          setGroups(groupsRes.data.data || []);
        }
      } catch (error) {
        console.error('加载兴趣圈详情失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [id]);

  const handleBindHobby = async () => {
    if (!id) return;
    try {
      await bindHobby(parseInt(id));
      alert('绑定成功！');
      // 重新加载数据更新状态
      const response = await hobbyAPI.getById(parseInt(id));
      if (response.data.success) {
        setHobby(response.data.data);
      }
    } catch (error: any) {
      alert(error.message || '绑定失败');
    }
  };

  const handleUnbindHobby = async () => {
    if (!id) return;
    try {
      await unbindHobby(parseInt(id));
      alert('解绑成功！');
      // 重新加载数据更新状态
      const response = await hobbyAPI.getById(parseInt(id));
      if (response.data.success) {
        setHobby(response.data.data);
      }
    } catch (error: any) {
      alert(error.message || '解绑失败');
    }
  };

  const isUserBound = () => {
    return user?.hobbies?.some((h: any) => h.id === parseInt(id || '0')) || false;
  };

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  if (!hobby) {
    return <div style={styles.error}>兴趣圈不存在</div>;
  }

  return (
    <div style={styles.detailContainer}>
      <button onClick={() => navigate(-1)} style={styles.backBtn}>
        ← 返回
      </button>

      <div style={styles.detailHeader}>
        <div style={styles.detailHeaderLeft}>
          <span style={styles.detailIcon}>{hobby.icon || '🎯'}</span>
          <div>
            <h1 style={styles.detailTitle}>{hobby.name}</h1>
            <p style={styles.detailDesc}>{hobby.description}</p>
          </div>
        </div>
        
        {isUserBound() ? (
          <button onClick={handleUnbindHobby} style={styles.unbindBtn}>
            已绑定
          </button>
        ) : (
          <button onClick={handleBindHobby} style={styles.bindBtn}>
            绑定兴趣
          </button>
        )}
      </div>

      {hobby.members && hobby.members.length > 0 && (
        <div style={styles.membersSection}>
          <h3 style={styles.sectionTitle}>活跃成员</h3>
          <div style={styles.members}>
            {hobby.members.map((member: any) => (
              <div key={member.id} style={styles.member}>
                <span style={styles.memberAvatar}>{member.avatar || '👤'}</span>
                <span style={styles.memberName}>{member.username}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={styles.tabs}>
        <button
          style={{ ...styles.tab, ...(activeTab === 'posts' ? styles.activeTab : {}) }}
          onClick={() => setActiveTab('posts')}
        >
          动态 ({posts.length})
        </button>
        <button
          style={{ ...styles.tab, ...(activeTab === 'groups' ? styles.activeTab : {}) }}
          onClick={() => setActiveTab('groups')}
        >
          小组 ({groups.length})
        </button>
      </div>

      {activeTab === 'posts' && (
        <div style={styles.postsSection}>
          {posts.length === 0 ? (
            <div style={styles.emptyState}>
              <span style={styles.emptyIcon}>📝</span>
              <p>暂无动态</p>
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
                      <div style={styles.postTime}>
                        {new Date(post.created_at).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                  <h3 style={styles.postTitle}>{post.title}</h3>
                  <p style={styles.postContent}>
                    {post.content.length > 100 ? post.content.substring(0, 100) + '...' : post.content}
                  </p>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'groups' && (
        <div style={styles.groupsSection}>
          {groups.length === 0 ? (
            <div style={styles.emptyState}>
              <span style={styles.emptyIcon}>👥</span>
              <p>暂无小组，快来创建第一个吧！</p>
            </div>
          ) : (
            <div style={styles.groupList}>
              {groups.map((group: any) => (
                <Link 
                  key={group.id} 
                  to={`/groups/${group.id}`}
                  style={styles.groupCard}
                >
                  <div style={styles.groupHeader}>
                    <h3 style={styles.groupName}>{group.name}</h3>
                    <span style={styles.groupMembers}>{group.member_count || 0}人</span>
                  </div>
                  <p style={styles.groupDesc}>
                    {group.description || '暂无描述'}
                  </p>
                  <div style={styles.groupCreator}>
                    <span style={styles.groupCreatorAvatar}>
                      {group.creator_avatar || '👤'}
                    </span>
                    <span>创建者: {group.creator_name}</span>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}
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
    textAlign: 'center',
    marginBottom: '24px'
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
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
    gap: '20px'
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    border: '2px solid',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    transition: 'all 0.2s'
  },
  cardHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    marginBottom: '16px'
  },
  hobbyIcon: {
    fontSize: '40px'
  },
  hobbyName: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#333'
  },
  hobbyDesc: {
    color: '#666',
    fontSize: '14px',
    lineHeight: '1.6',
    marginBottom: '20px'
  },
  cardActions: {
    display: 'flex',
    gap: '12px'
  },
  viewBtn: {
    flex: 1,
    padding: '10px 16px',
    backgroundColor: '#f5f5f5',
    color: '#333',
    borderRadius: '8px',
    textDecoration: 'none',
    textAlign: 'center',
    fontSize: '14px'
  },
  bindBtn: {
    flex: 1,
    padding: '10px 16px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  unbindBtn: {
    flex: 1,
    padding: '10px 16px',
    backgroundColor: '#52c41a',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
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
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  detailHeaderLeft: {
    display: 'flex',
    gap: '20px'
  },
  detailIcon: {
    fontSize: '60px'
  },
  detailTitle: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '8px'
  },
  detailDesc: {
    color: '#666'
  },
  membersSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  sectionTitle: {
    fontSize: '16px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '16px'
  },
  members: {
    display: 'flex',
    gap: '16px',
    flexWrap: 'wrap'
  },
  member: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px'
  },
  memberAvatar: {
    fontSize: '36px'
  },
  memberName: {
    fontSize: '13px',
    color: '#666'
  },
  tabs: {
    display: 'flex',
    gap: '8px',
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '12px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  tab: {
    padding: '10px 24px',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer',
    transition: 'all 0.2s',
    color: '#666'
  },
  activeTab: {
    backgroundColor: '#1890ff',
    color: '#fff'
  },
  postsSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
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
    padding: '16px',
    backgroundColor: '#fafafa',
    borderRadius: '8px',
    textDecoration: 'none',
    color: 'inherit'
  },
  postHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    marginBottom: '12px'
  },
  postAvatar: {
    fontSize: '32px'
  },
  postAuthor: {
    fontWeight: '500',
    color: '#333',
    marginBottom: '4px'
  },
  postTime: {
    fontSize: '12px',
    color: '#999'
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
    lineHeight: '1.6'
  },
  groupsSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  groupList: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
    gap: '16px'
  },
  groupCard: {
    padding: '20px',
    backgroundColor: '#fafafa',
    borderRadius: '8px',
    textDecoration: 'none',
    color: 'inherit'
  },
  groupHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '12px'
  },
  groupName: {
    fontSize: '16px',
    fontWeight: 'bold',
    color: '#333'
  },
  groupMembers: {
    fontSize: '13px',
    color: '#1890ff'
  },
  groupDesc: {
    fontSize: '14px',
    color: '#666',
    marginBottom: '12px'
  },
  groupCreator: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    fontSize: '13px',
    color: '#999'
  },
  groupCreatorAvatar: {
    fontSize: '20px'
  }
};

export { Hobbies, HobbyDetail };
