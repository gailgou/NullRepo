import React, { useEffect, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { groupAPI } from '../services/api';

const Groups: React.FC = () => {
  const { user } = useAuth();
  const [groups, setGroups] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadGroups = async () => {
      try {
        const response = await groupAPI.getAll();
        if (response.data.success) {
          setGroups(response.data.data || []);
        }
      } catch (error) {
        console.error('加载小组失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadGroups();
  }, []);

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>我的小组</h1>
          <p style={styles.subtitle}>加入兴趣小组，认识更多志同道合的朋友</p>
        </div>
        <Link to="/create-group" style={styles.createBtn}>
          + 创建小组
        </Link>
      </div>

      {groups.length === 0 ? (
        <div style={styles.emptyState}>
          <span style={styles.emptyIcon}>👥</span>
          <p>还没有加入任何小组</p>
          <Link to="/hobbies" style={styles.joinLink}>
            去兴趣圈看看
          </Link>
        </div>
      ) : (
        <div style={styles.groupGrid}>
          {groups.map((group) => (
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
  );
};

const GroupDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [group, setGroup] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'info' | 'posts' | 'members'>('info');

  useEffect(() => {
    if (!id) return;
    
    const loadGroup = async () => {
      try {
        const response = await groupAPI.getById(parseInt(id));
        if (response.data.success) {
          setGroup(response.data.data);
        }
      } catch (error) {
        console.error('加载小组详情失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadGroup();
  }, [id]);

  const handleJoin = async () => {
    if (!id) return;
    try {
      await groupAPI.join(parseInt(id));
      alert('加入成功！');
      // 重新加载数据
      const response = await groupAPI.getById(parseInt(id));
      if (response.data.success) {
        setGroup(response.data.data);
      }
    } catch (error: any) {
      alert(error.message || '加入失败');
    }
  };

  const handleLeave = async () => {
    if (!id) return;
    try {
      await groupAPI.leave(parseInt(id));
      alert('退出成功！');
      navigate('/groups');
    } catch (error: any) {
      alert(error.message || '退出失败');
    }
  };

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  if (!group) {
    return <div style={styles.error}>小组不存在</div>;
  }

  return (
    <div style={styles.detailContainer}>
      <button onClick={() => navigate(-1)} style={styles.backBtn}>
        ← 返回
      </button>

      <div style={styles.detailHeader}>
        <div>
          <h1 style={styles.detailTitle}>{group.name}</h1>
          <p style={styles.detailDesc}>{group.description}</p>
        </div>
        <div style={styles.detailActions}>
          {group.isMember ? (
            <button onClick={handleLeave} style={styles.leaveBtn}>
              退出小组
            </button>
          ) : (
            <button onClick={handleJoin} style={styles.joinBtn}>
              加入小组
            </button>
          )}
        </div>
      </div>

      <div style={styles.tabs}>
        <button
          style={{ ...styles.tab, ...(activeTab === 'info' ? styles.activeTab : {}) }}
          onClick={() => setActiveTab('info')}
        >
          小组信息
        </button>
        <button
          style={{ ...styles.tab, ...(activeTab === 'posts' ? styles.activeTab : {}) }}
          onClick={() => setActiveTab('posts')}
        >
          小组动态
        </button>
        <button
          style={{ ...styles.tab, ...(activeTab === 'members' ? styles.activeTab : {}) }}
          onClick={() => setActiveTab('members')}
        >
          成员列表
        </button>
      </div>

      {activeTab === 'info' && (
        <div style={styles.infoSection}>
          <div style={styles.infoItem}>
            <span style={styles.infoLabel}>创建者</span>
            <span style={styles.infoValue}>
              {group.creator_avatar || '👤'} {group.creator_name}
            </span>
          </div>
          <div style={styles.infoItem}>
            <span style={styles.infoLabel}>成员数</span>
            <span style={styles.infoValue}>
              {group.members?.length || 0} / {group.max_members}
            </span>
          </div>
          <div style={styles.infoItem}>
            <span style={styles.infoLabel}>创建时间</span>
            <span style={styles.infoValue}>
              {new Date(group.created_at).toLocaleDateString()}
            </span>
          </div>
        </div>
      )}

      {activeTab === 'posts' && (
        <div style={styles.postsSection}>
          {group.posts && group.posts.length > 0 ? (
            <div style={styles.postList}>
              {group.posts.map((post: any) => (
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
          ) : (
            <div style={styles.emptyState}>
              <span style={styles.emptyIcon}>📝</span>
              <p>暂无动态</p>
            </div>
          )}
        </div>
      )}

      {activeTab === 'members' && (
        <div style={styles.membersSection}>
          {group.members && group.members.length > 0 ? (
            <div style={styles.memberGrid}>
              {group.members.map((member: any) => (
                <div key={member.id} style={styles.memberCard}>
                  <span style={styles.memberAvatar}>{member.avatar || '👤'}</span>
                  <div style={styles.memberInfo}>
                    <span style={styles.memberName}>{member.username}</span>
                    <span style={styles.memberRole}>
                      {member.role === 'admin' ? '👑 组长' : '成员'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div style={styles.emptyState}>
              <span style={styles.emptyIcon}>👥</span>
              <p>暂无成员</p>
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
  joinLink: {
    color: '#1890ff',
    textDecoration: 'none',
    fontSize: '14px'
  },
  groupGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
    gap: '20px'
  },
  groupCard: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    textDecoration: 'none',
    color: 'inherit',
    transition: 'all 0.2s'
  },
  groupHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '12px'
  },
  groupName: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#333'
  },
  groupMembers: {
    fontSize: '14px',
    color: '#1890ff'
  },
  groupDesc: {
    color: '#666',
    fontSize: '14px',
    lineHeight: '1.6',
    marginBottom: '16px'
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
  detailTitle: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '8px'
  },
  detailDesc: {
    color: '#666'
  },
  detailActions: {
    display: 'flex',
    gap: '12px'
  },
  joinBtn: {
    padding: '12px 24px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  leaveBtn: {
    padding: '12px 24px',
    backgroundColor: '#ff4d4f',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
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
  infoSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    display: 'flex',
    flexDirection: 'column',
    gap: '20px'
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
  postsSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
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
  membersSection: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  memberGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
    gap: '16px'
  },
  memberCard: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '16px',
    backgroundColor: '#fafafa',
    borderRadius: '8px'
  },
  memberAvatar: {
    fontSize: '36px'
  },
  memberInfo: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px'
  },
  memberName: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#333'
  },
  memberRole: {
    fontSize: '12px',
    color: '#1890ff'
  }
};

export { Groups, GroupDetail };
