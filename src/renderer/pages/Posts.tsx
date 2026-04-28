import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { postAPI } from '../services/api';

const PostDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [post, setPost] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [commentText, setCommentText] = useState('');

  useEffect(() => {
    if (!id) return;
    
    const loadPost = async () => {
      try {
        const response = await postAPI.getById(parseInt(id));
        if (response.data.success) {
          setPost(response.data.data);
        }
      } catch (error) {
        console.error('加载帖子详情失败:', error);
      } finally {
        setLoading(false);
      }
    };

    loadPost();
  }, [id]);

  const handleLike = async () => {
    if (!id || !post) return;
    try {
      if (post.isLiked) {
        await postAPI.unlike(parseInt(id));
        setPost({ ...post, isLiked: false, like_count: (post.like_count || 0) - 1 });
      } else {
        await postAPI.like(parseInt(id));
        setPost({ ...post, isLiked: true, like_count: (post.like_count || 0) + 1 });
      }
    } catch (error: any) {
      alert(error.message || '操作失败');
    }
  };

  const handleComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id || !commentText.trim()) return;

    try {
      const response = await postAPI.comment(parseInt(id), { content: commentText });
      if (response.data.success) {
        setCommentText('');
        // 重新加载帖子以获取最新评论
        const postResponse = await postAPI.getById(parseInt(id));
        if (postResponse.data.success) {
          setPost(postResponse.data.data);
        }
      }
    } catch (error: any) {
      alert(error.message || '评论失败');
    }
  };

  if (loading) {
    return <div style={styles.loading}>加载中...</div>;
  }

  if (!post) {
    return <div style={styles.error}>帖子不存在</div>;
  }

  return (
    <div style={styles.container}>
      <button onClick={() => navigate(-1)} style={styles.backBtn}>
        ← 返回
      </button>

      <div style={styles.postCard}>
        <div style={styles.postHeader}>
          <div style={styles.authorInfo}>
            <span style={styles.authorAvatar}>{post.avatar || '👤'}</span>
            <div>
              <div style={styles.authorName}>{post.username}</div>
              <div style={styles.postMeta}>
                {post.hobby_name && <span style={styles.postHobby}>#{post.hobby_name}</span>}
                <span style={styles.postTime}>
                  {new Date(post.created_at).toLocaleString()}
                </span>
              </div>
            </div>
          </div>
        </div>

        <h1 style={styles.postTitle}>{post.title}</h1>
        <div style={styles.postContent}>
          {post.content}
        </div>

        <div style={styles.postActions}>
          <button 
            onClick={handleLike} 
            style={{ 
              ...styles.actionBtn, 
              ...(post.isLiked ? styles.likedBtn : {}) 
            }}
          >
            <span>{post.isLiked ? '❤️' : '🤍'}</span>
            <span>{post.like_count || 0}</span>
          </button>
          <button style={styles.actionBtn}>
            <span>💬</span>
            <span>{post.comment_count || 0}</span>
          </button>
        </div>
      </div>

      <div style={styles.commentsSection}>
        <h3 style={styles.sectionTitle}>评论 ({post.comments?.length || 0})</h3>

        <form onSubmit={handleComment} style={styles.commentForm}>
          <textarea
            value={commentText}
            onChange={(e) => setCommentText(e.target.value)}
            style={styles.commentInput}
            placeholder="写下你的评论..."
            required
          />
          <button type="submit" style={styles.commentBtn}>
            发布评论
          </button>
        </form>

        {post.comments && post.comments.length > 0 ? (
          <div style={styles.commentList}>
            {post.comments.map((comment: any) => (
              <div key={comment.id} style={styles.commentItem}>
                <span style={styles.commentAvatar}>{comment.avatar || '👤'}</span>
                <div style={styles.commentContent}>
                  <div style={styles.commentHeader}>
                    <span style={styles.commentAuthor}>{comment.username}</span>
                    <span style={styles.commentTime}>
                      {new Date(comment.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p style={styles.commentText}>{comment.content}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div style={styles.emptyState}>
            <span style={styles.emptyIcon}>💬</span>
            <p>暂无评论，快来发表第一条评论吧！</p>
          </div>
        )}
      </div>
    </div>
  );
};

const CreatePost: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [hobbyId, setHobbyId] = useState<number | ''>('');
  const [hobbies, setHobbies] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // 加载用户的兴趣圈
    if (user?.hobbies) {
      setHobbies(user.hobbies);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!title.trim() || !content.trim()) {
      alert('请填写标题和内容');
      return;
    }

    setLoading(true);

    try {
      const response = await postAPI.create({
        title: title.trim(),
        content: content.trim(),
        hobbyId: hobbyId ? parseInt(hobbyId as string) : undefined
      });

      if (response.data.success) {
        alert('发布成功！');
        navigate('/');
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
        <h1 style={styles.createTitle}>发布动态</h1>
      </div>

      <form onSubmit={handleSubmit} style={styles.createForm}>
        <div style={styles.formGroup}>
          <label style={styles.formLabel}>标题</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            style={styles.formInput}
            placeholder="请输入标题"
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
          <label style={styles.formLabel}>内容</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            style={styles.formTextarea}
            placeholder="分享你的想法..."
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
  error: {
    textAlign: 'center',
    padding: '40px',
    color: '#ff4d4f'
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
  postCard: {
    backgroundColor: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  postHeader: {
    marginBottom: '20px'
  },
  authorInfo: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },
  authorAvatar: {
    fontSize: '40px'
  },
  authorName: {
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
    fontSize: '22px',
    fontWeight: 'bold',
    color: '#333',
    marginBottom: '16px'
  },
  postContent: {
    fontSize: '15px',
    color: '#666',
    lineHeight: '1.8',
    marginBottom: '20px'
  },
  postActions: {
    display: 'flex',
    gap: '16px',
    paddingTop: '16px',
    borderTop: '1px solid #f0f0f0'
  },
  actionBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '8px 16px',
    backgroundColor: '#f5f5f5',
    borderRadius: '8px',
    fontSize: '14px',
    color: '#666',
    cursor: 'pointer'
  },
  likedBtn: {
    backgroundColor: '#fff1f0',
    color: '#ff4d4f'
  },
  commentsSection: {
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
  commentForm: {
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
    marginBottom: '24px',
    paddingBottom: '24px',
    borderBottom: '1px solid #f0f0f0'
  },
  commentInput: {
    padding: '12px 16px',
    border: '2px solid #e8e8e8',
    borderRadius: '8px',
    fontSize: '14px',
    minHeight: '80px',
    resize: 'vertical'
  },
  commentBtn: {
    alignSelf: 'flex-end',
    padding: '10px 24px',
    backgroundColor: '#1890ff',
    color: '#fff',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
  },
  commentList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '16px'
  },
  commentItem: {
    display: 'flex',
    gap: '12px'
  },
  commentAvatar: {
    fontSize: '32px'
  },
  commentContent: {
    flex: 1
  },
  commentHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '4px'
  },
  commentAuthor: {
    fontWeight: '500',
    color: '#333',
    fontSize: '14px'
  },
  commentTime: {
    color: '#999',
    fontSize: '12px'
  },
  commentText: {
    color: '#666',
    fontSize: '14px',
    lineHeight: '1.6'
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
  createContainer: {
    maxWidth: '800px',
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
  formGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px'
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
    minHeight: '200px',
    resize: 'vertical'
  },
  formActions: {
    display: 'flex',
    gap: '12px',
    justifyContent: 'flex-end',
    marginTop: '8px'
  },
  cancelBtn: {
    padding: '12px 24px',
    backgroundColor: '#f5f5f5',
    color: '#666',
    borderRadius: '8px',
    fontSize: '14px',
    cursor: 'pointer'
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

export { PostDetail, CreatePost };
