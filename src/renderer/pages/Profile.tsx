import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { groupAPI, hobbyAPI, eventAPI } from '../services/api';

const Profile: React.FC = () => {
  const { user, updateProfile, bindHobby, unbindHobby } = useAuth();
  const navigate = useNavigate();
  const [editing, setEditing] = useState(false);
  const [username, setUsername] = useState(user?.username || '');
  const [bio, setBio] = useState(user?.bio || '');
  const [allHobbies, setAllHobbies] = useState<any[]>([]);

  useEffect(() => {
    const loadHobbies = async () => {
      try {
        const response = await hobbyAPI.getAll();
        if (response.data.success) {
          setAllHobbies(response.data.data || []);
        }
      } catch (error) {
        console.error('加载兴趣圈失败:', error);
      }
    };

    loadHobbies();
  }, []);

  useEffect(() => {
    if (user) {
      setUsername(user.username);
      setBio(user.bio || '');
    }
  }, [user]);

  const handleSave = async () => {
    try {
      await updateProfile({ username, bio: bio || undefined });
      setEditing(false);
      alert('更新成功！');
    } catch (error: any) {
      alert(error.message || '更新失败');
    }
  };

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

  if (!user) {
    return (
      <div style={styles.loading}>请先登录</div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.profileCard}>
        <div style={styles.profileHeader}>
          <div style={styles.avatarSection}>
            <span style={styles.avatar}>{user.avatar || '👤'}</span>
          </div>
          
          <div style={styles.infoSection}>
            {editing ? (
              <div style={styles.form}>
                <div style={styles.formGroup}>
                  <label style={styles.label}>用户名</label>
                  <input
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    style={styles.input}
                  />
                </div>
                <div style={styles.formGroup}>
                  <label style={styles.label}>个人简介</label>
                  <textarea
                    value={bio}
                    onChange={(e) => setBio(e.target.value)}
                    style={styles.textarea}
                    placeholder="介绍一下自己..."
                  />
                </div>
                <div style={styles.formActions}>
                  <button onClick={() => setEditing(false)} style={styles.cancelBtn}>
                    取消
                  </button>
                  <button onClick={handleSave} style={styles.saveBtn}>
                    保存
                  </button>
                </div>
              </div>
            ) : (
              <div style={styles.info}>
                <h1 style={styles.name}>{user.username}</h1>
                <p style={styles.email}>{user.email}</p>
                <p style={styles.bio}>{user.bio || '暂无个人简介'}</p>
                <button onClick={() => setEditing(true)} style={styles.editBtn}>
                  编辑资料
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>我的兴趣圈</h2>
        
        {user.hobbies && user.hobbies.length > 0 ? (
          <div style={styles.hobbyGrid}>
            {user.hobbies.map((hobby: any) => (
              <div key={hobby.id} style={styles.hobbyCard}>
                <Link to={`/hobbies/${hobby.id}`} style={styles.hobbyLink}>
                  <span style={styles.hobbyIcon}>{hobby.icon || '🎯'}</span>
                  <span style={styles.hobbyName}>{hobby.name}</span>
                </Link>
                <button
                  onClick={() => handleUnbindHobby(hobby.id)}
                  style={styles.unbindBtn}
                >
                  解绑
                </button>
              </div>
            ))}
          </div>
        ) : (
          <div style={styles.emptyState}>
            <span style={styles.emptyIcon}>🎯</span>
            <p>还没有绑定任何兴趣圈</p>
          </div>
        )}

        <div style={styles.allHobbiesSection}>
          <h3 style={styles.subTitle}>可绑定的兴趣圈</h3>
          <div style={styles.hobbyGrid}>
            {allHobbies
              .filter((hobby) => !isUserBound(hobby.id))
              .map((hobby) => (
                <div key={hobby.id} style={styles.hobbyCard}>
                  <span style={styles.hobbyIcon}>{hobby.icon || '🎯'}</span>
                  <span style={styles.hobbyName}>{hobby.name}</span>
                  <button
                    onClick={() => handleBindHobby(hobby.id)}
                    style={styles.bindBtn}
                  >
                    绑定
                  </button>
                </div>
              ))}
          </div>
        </div>
      </div>

      <div style={styles.quickActions}>
        <h2 style={styles.sectionTitle}>快捷操作</h2>
        <div style={styles.actionGrid}>
          <Link to="/create" style={styles.actionCard}>
            <span style={styles.actionIcon}>✏️</span>
            <span style={styles.actionText}>发布动态</span>
          </Link>
          <Link to="/create-group" style={styles.actionCard}>
            <span style={styles.actionIcon}>👥</span>
            <span style={styles.actionText}>创建小组</span>
          </Link>
          <Link to="/create-event" style={styles.actionCard}>
            <span style={styles.actionIcon}>📅</span>
            <span style={styles.actionText}>发布活动</span>
          </Link>
          <Link to="/groups" style={styles.actionCard}>
            <span style={styles.actionIcon}>🏠</span>
            <span style={styles.actionText}>我的小组</span>
          </Link>
        </div>
      </div>
    </div>
  );
};

const CreateGroup: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [hobbyId, setHobbyId] = useState<number | ''>('');
  const [maxMembers, setMaxMembers] = useState('100');
  const [hobbies, setHobbies] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (user?.hobbies) {
      setHobbies(user.hobbies);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!name.trim() || !hobbyId) {
      alert('请填写小组名称并选择兴趣圈');
      return;
    }

    setLoading(true);

    try {
      const response = await groupAPI.create({
        name: name.trim(),
        description: description.trim() || undefined,
        hobbyId: parseInt(hobbyId as string),
        maxMembers: parseInt(maxMembers)
      });

      if (response.data.success) {
        alert('创建成功！');
        navigate('/groups');
      } else {
        alert(response.data.message || '创建失败');
      }
    } catch (error: any) {
      alert(error.message || '创建失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.createContainer}>
      <div style={styles.createHeader}>
        <h1 style={styles.createTitle}>创建小组</h1>
      </div>

      <form onSubmit={handleSubmit} style={styles.createForm}>
        <div style={styles.formGroup}>
          <label style={styles.formLabel}>小组名称 *</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            style={styles.formInput}
            placeholder="请输入小组名称"
            required
          />
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>选择兴趣圈 *</label>
          <select
            value={hobbyId}
            onChange={(e) => setHobbyId(e.target.value)}
            style={styles.formSelect}
            required
          >
            <option value="">请选择兴趣圈</option>
            {hobbies.map((hobby) => (
              <option key={hobby.id} value={hobby.id}>
                {hobby.icon} {hobby.name}
              </option>
            ))}
          </select>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>小组描述</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            style={styles.formTextarea}
            placeholder="介绍一下你的小组..."
          />
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>最大成员数</label>
          <input
            type="number"
            value={maxMembers}
            onChange={(e) => setMaxMembers(e.target.value)}
            style={styles.formInput}
            min="2"
            max="1000"
          />
        </div>

        <div style={styles.formActions}>
          <button
            type="button"
            onClick={() => navigate(-1)}
            style={styles.cancelBtn}
          >
            取消
          </button>
          <button
            type="submit"
            disabled={loading}
            style={{ ...styles.submitBtn, ...(loading ? styles.submitBtnLoading : {}) }}
          >
            {loading ? '创建中...' : '创建'}
          </button>
        </div>
      </form>
    </div>
  );
};

const CreateEvent: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [hobbyId, setHobbyId] = useState<number | ''>('');
  const [location, setLocation] = useState('');
  const [eventDate, setEventDate] = useState('');
  const [eventTime, setEventTime] = useState('');
  const [maxParticipants, setMaxParticipants] = useState('50');
  const [hobbies, setHobbies] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (user?.hobbies) {
      setHobbies(user.hobbies);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!title.trim() || !description.trim() || !location.trim() || !eventDate || !eventTime) {
      alert('请填写所有必填字段');
      return;
    }

    setLoading(true);

    try {
      const response = await eventAPI.create({
        title: title.trim(),
        description: description.trim(),
        hobbyId: hobbyId ? parseInt(hobbyId as string) : undefined,
        location: location.trim(),
        eventDate: `${eventDate} ${eventTime}`,
        maxParticipants: parseInt(maxParticipants)
      });

      if (response.data.success) {
        alert('发布成功！');
        navigate('/events');
      } else {
        alert(response.data.message || '发布失败');
      }
    } catch (error: any) {
      alert(error.message || '发布失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.createContainer}>
      <div style={styles.createHeader}>
        <h1 style={styles.createTitle}>发布活动</h1>
      </div>

      <form onSubmit={handleSubmit} style={styles.createForm}>
        <div style={styles.formGroup}>
          <label style={styles.formLabel}>活动标题 *</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            style={styles.formInput}
            placeholder="请输入活动标题"
            required
          />
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>选择兴趣圈（可选）</label>
          <select
            value={hobbyId}
            onChange={(e) => setHobbyId(e.target.value)}
            style={styles.formSelect}
          >
            <option value="">不选择兴趣圈</option>
            {hobbies.map((hobby) => (
              <option key={hobby.id} value={hobby.id}>
                {hobby.icon} {hobby.name}
              </option>
            ))}
          </select>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>活动地点 *</label>
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            style={styles.formInput}
            placeholder="请输入活动地点"
            required
          />
        </div>

        <div style={styles.dateTimeRow}>
          <div style={styles.formGroup}>
            <label style={styles.formLabel}>活动日期 *</label>
            <input
              type="date"
              value={eventDate}
              onChange={(e) => setEventDate(e.target.value)}
              style={styles.formInput}
              required
            />
          </div>

          <div style={styles.formGroup}>
            <label style={styles.formLabel}>活动时间 *</label>
            <input
              type="time"
              value={eventTime}
              onChange={(e) => setEventTime(e.target.value)}
              style={styles.formInput}
              required
            />
          </div>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>最大参与人数</label>
          <input
            type="number"
            value={maxParticipants}
            onChange={(e) => setMaxParticipants(e.target.value)}
            style={styles.formInput}
            min="1"
            max="1000"
          />
        </div>

        <div style={styles.formGroup}>
          <label style={styles.formLabel}>活动描述 *</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            style={styles.formTextarea}
            placeholder="详细描述你的活动..."
            required
          />
        </div>

        <div style={styles.formActions}>
          <button
            type="button"
            onClick={() => navigate(-1)}
            style={styles.cancelBtn}
          >
            取消
          </button>
          <button
            type="submit"
            disabled={loading}
            style={{ ...styles.submitBtn, ...(loading ? styles.submitBtnLoading : {}) }}
          >
            {loading ? '发布中...' : '发布'}
          </button>
        </div>
      </form>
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
  profileCard: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  profileHeader: {
    display: 'flex',
    gap: '24px',
    alignItems: 'flex-start'
  },
  avatarSection: {},
  avatar: {
    fontSize: '80px'
  },
  infoSection: {
    flex: 1
  },
  info: {},
  name: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '8px'
  },
  email: {
    color: '#666',
    marginBottom: '12px'
  },
  bio: {
    color: '#999',
    marginBottom: '16px'
  },
  editBtn: {
    padding: '8px 20px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: '16px'
  },
  formGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px'
  },
  label: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#333'
  },
  input: {
    padding: '10px 14px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px'
  },
  textarea: {
    padding: '10px 14px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px',
    minHeight: '80px',
    resize: 'vertical'
  },
  formActions: {
    display: 'flex',
    gap: '12px'
  },
  cancelBtn: {
    padding: '10px 20px',
    backgroundColor: '#f5f5f5',
    color: '#666',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  saveBtn: {
    padding: '10px 20px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  section: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  sectionTitle: {
    fontSize: '18px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '20px'
  },
  subTitle: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#666',
    marginBottom: '16px'
  },
  hobbyGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
    gap: '16px'
  },
  hobbyCard: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '16px',
    backgroundColor: '#fafafa',
    borderRadius: '8px'
  },
  hobbyLink: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    textDecoration: 'none',
    color: 'inherit',
    flex: 1
  },
  hobbyIcon: {
    fontSize: '28px'
  },
  hobbyName: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#333'
  },
  bindBtn: {
    padding: '6px 12px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '6px',
    fontSize: '12px',
    cursor: 'pointer'
  },
  unbindBtn: {
    padding: '6px 12px',
    backgroundColor: '#ff4d4f',
    color: '#fff',
    borderRadius: '6px',
    fontSize: '12px',
    cursor: 'pointer'
  },
  allHobbiesSection: {
    marginTop: '24px',
    paddingTop: '24px',
    borderTop: '1px solid #f0f0f0'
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
  quickActions: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  actionGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))',
    gap: '16px'
  },
  actionCard: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '12px',
    padding: '24px',
    backgroundColor: '#fafafa',
    borderRadius: '8px',
    textDecoration: 'none',
    color: 'inherit',
    transition: 'all 0.2s'
  },
  actionIcon: {
    fontSize: '36px'
  },
  actionText: {
    fontSize: '14px',
    color: '#333'
  },
  createContainer: {
    maxWidth: '700px',
    margin: '0 auto'
  },
  createHeader: {
    marginBottom: '24px'
  },
  createTitle: {
    fontSize: '24px',
    fontWeight: 'bold',
    color: '#333'
  },
  createForm: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
    display: 'flex',
    flexDirection: 'column',
    gap: '20px'
  },
  formLabel: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#333'
  },
  formInput: {
    padding: '12px 16px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px'
  },
  formSelect: {
    padding: '12px 16px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px',
    backgroundColor: '#fff'
  },
  formTextarea: {
    padding: '12px 16px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px',
    minHeight: '120px',
    resize: 'vertical'
  },
  dateTimeRow: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '20px'
  },
  formActions: {
    display: 'flex',
    gap: '12px',
    justifyContent: 'flex-end',
    marginTop: '8px'
  },
  submitBtn: {
    padding: '12px 24px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  submitBtnLoading: {
    backgroundColor: '#91d5ff',
    cursor: 'not-allowed'
  }
};

export { Profile, CreateGroup, CreateEvent };
