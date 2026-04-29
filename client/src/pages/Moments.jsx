import React, { useState, useEffect } from 'react';
import {
  Card,
  List,
  Button,
  Modal,
  Form,
  Select,
  Input,
  Tag,
  message,
  Empty,
  Spin,
  Avatar,
  InputNumber,
  Divider,
  Image,
  Tabs,
  Upload,
  Progress
} from 'antd';
import {
  PlusOutlined,
  HeartOutlined,
  HeartFilled,
  MessageOutlined,
  DeleteOutlined,
  UserOutlined,
  ShareAltOutlined,
  UploadOutlined,
  LoadingOutlined
} from '@ant-design/icons';
import { postApi, petApi, uploadApi } from '../services/api';
import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';
import 'dayjs/locale/zh-cn';

dayjs.extend(relativeTime);
dayjs.locale('zh-cn');

const { Option } = Select;
const { TextArea } = Input;

const Moments = () => {
  const [loading, setLoading] = useState(false);
  const [posts, setPosts] = useState([]);
  const [pets, setPets] = useState([]);
  const [modalVisible, setModalVisible] = useState(false);
  const [activeTab, setActiveTab] = useState('all');
  const [form] = Form.useForm();
  const [commentInputs, setCommentInputs] = useState({});
  const [tempImages, setTempImages] = useState([]);
  const [tempTags, setTempTags] = useState([]);
  const [tagInput, setTagInput] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [petsRes, postsRes] = await Promise.all([
        petApi.getPets(),
        activeTab === 'my' ? postApi.getMyPosts() : postApi.getPosts()
      ]);
      setPets(petsRes.data?.data?.pets || []);
      setPosts(postsRes.data?.data?.posts || []);
    } catch (error) {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = () => {
    form.resetFields();
    setTempImages([]);
    setTempTags([]);
    setUploadProgress(0);
    setModalVisible(true);
  };

  const handleSubmit = async (values) => {
    const data = {
      ...values,
      images: tempImages,
      tags: tempTags
    };

    try {
      await postApi.createPost(data);
      message.success('帖子发布成功');
      setModalVisible(false);
      fetchData();
    } catch (error) {
      message.error('发布失败');
    }
  };

  const handleLike = async (postId) => {
    try {
      const response = await postApi.likePost(postId);
      if (response.data.success) {
        setPosts(posts.map(post => {
          if (post._id === postId) {
            const { isLiked, likeCount } = response.data.data;
            return {
              ...post,
              likes: isLiked ? [...new Set([...post.likes, 'current-user'])] : post.likes.filter(id => id !== 'current-user'),
              _likeCount: likeCount
            };
          }
          return post;
        }));
      }
    } catch (error) {
      message.error('操作失败');
    }
  };

  const handleComment = async (postId) => {
    const content = commentInputs[postId];
    if (!content?.trim()) {
      message.warning('请输入评论内容');
      return;
    }

    try {
      const response = await postApi.commentPost(postId, { content });
      if (response.data.success) {
        setPosts(posts.map(post => {
          if (post._id === postId) {
            return {
              ...post,
              comments: response.data.data.comments
            };
          }
          return post;
        }));
        setCommentInputs({ ...commentInputs, [postId]: '' });
        message.success('评论成功');
      }
    } catch (error) {
      message.error('评论失败');
    }
  };

  const handleDelete = async (postId) => {
    try {
      await postApi.deletePost(postId);
      message.success('帖子删除成功');
      fetchData();
    } catch (error) {
      message.error('删除失败');
    }
  };

  const handleImageUpload = async (options) => {
    const { file, onSuccess, onError } = options;
    
    setUploading(true);
    setUploadProgress(0);
    
    try {
      const response = await uploadApi.uploadImage(file, (percent) => {
        setUploadProgress(percent);
      });
      
      if (response.data.success) {
        const imageUrl = response.data.data.url;
        if (tempImages.length < 9) {
          setTempImages([...tempImages, imageUrl]);
        } else {
          message.warning('最多只能上传9张图片');
        }
        message.success('图片上传成功');
        onSuccess('ok');
      } else {
        throw new Error(response.data.message);
      }
    } catch (error) {
      message.error(error.response?.data?.message || '图片上传失败');
      onError(error);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const uploadProps = {
    name: 'images',
    customRequest: handleImageUpload,
    showUploadList: false,
    accept: 'image/*',
    multiple: true,
    beforeUpload: (file, fileList) => {
      const isImage = file.type.startsWith('image/');
      if (!isImage) {
        message.error('只能上传图片文件！');
        return false;
      }
      const isLt5M = file.size / 1024 / 1024 < 5;
      if (!isLt5M) {
        message.error('图片大小不能超过 5MB！');
        return false;
      }
      if (tempImages.length + fileList.length > 9) {
        message.warning('最多只能上传9张图片');
        return false;
      }
      return true;
    }
  };

  const handleAddTag = (e) => {
    if (e.key === 'Enter' && tagInput.trim()) {
      e.preventDefault();
      if (!tempTags.includes(tagInput.trim())) {
        setTempTags([...tempTags, tagInput.trim()]);
      }
      setTagInput('');
    }
  };

  const tabs = [
    {
      key: 'all',
      label: (
        <span>
          <ShareAltOutlined /> 全部动态
        </span>
      )
    },
    {
      key: 'my',
      label: (
        <span>
          <UserOutlined /> 我的动态
        </span>
      )
    }
  ];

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
        <h2 className="page-title">🌐 宠物朋友圈</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
          发布动态
        </Button>
      </div>

      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab} items={tabs} />

        {posts.length > 0 ? (
          <List
            dataSource={posts}
            renderItem={(post) => {
              const isLiked = post.likes?.length > 0;
              const likeCount = post._likeCount || post.likes?.length || 0;
              const commentCount = post.comments?.length || 0;

              return (
                <List.Item>
                  <Card className="post-card">
                    <div className="post-header">
                      <Avatar
                        size={40}
                        icon={<UserOutlined />}
                        src={post.userId?.avatar}
                        className="post-user-avatar"
                      />
                      <div style={{ flex: 1 }}>
                        <div style={{ fontWeight: 500, color: '#333' }}>
                          {post.userId?.nickname || post.userId?.username}
                        </div>
                        <div style={{ fontSize: 12, color: '#999' }}>
                          {dayjs(post.createdAt).fromNow()}
                          {post.petId && (
                            <Tag style={{ marginLeft: 8 }} color="blue">
                              🐾 {post.petId.name}
                            </Tag>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="post-content">{post.content}</div>

                    {post.images?.length > 0 && (
                      <div className="post-images">
                        {post.images.slice(0, 9).map((img, idx) => (
                          <Image
                            key={idx}
                            src={img}
                            className="post-image"
                            style={{ width: post.images.length === 1 ? '100%' : '200px', height: post.images.length === 1 ? 'auto' : '200px', maxWidth: post.images.length === 1 ? '400px' : '200px' }}
                            preview
                          />
                        ))}
                      </div>
                    )}

                    {post.tags?.length > 0 && (
                      <div className="tags-container" style={{ marginBottom: 12 }}>
                        {post.tags.map((tag, idx) => (
                          <Tag key={idx}>#{tag}</Tag>
                        ))}
                      </div>
                    )}

                    <div className="post-actions">
                      <div
                        className={`post-action ${isLiked ? 'active' : ''}`}
                        onClick={() => handleLike(post._id)}
                      >
                        {isLiked ? <HeartFilled style={{ color: '#ff4d4f' }} /> : <HeartOutlined />}
                        <span>{likeCount}</span>
                      </div>
                      <div className="post-action">
                        <MessageOutlined />
                        <span>{commentCount}</span>
                      </div>
                    </div>

                    {post.comments?.length > 0 && (
                      <div className="comment-section">
                        {post.comments.map((comment, idx) => (
                          <div key={idx} className="comment-item">
                            <Avatar
                              size={32}
                              icon={<UserOutlined />}
                              src={comment.userId?.avatar}
                              className="comment-avatar"
                            />
                            <div className="comment-content">
                              <span className="comment-username">
                                {comment.userId?.nickname || comment.userId?.username}
                              </span>
                              <span>{comment.content}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    <div className="comment-input-section">
                      <Input
                        placeholder="写评论..."
                        value={commentInputs[post._id] || ''}
                        onChange={(e) => setCommentInputs({ ...commentInputs, [post._id]: e.target.value })}
                        onPressEnter={() => handleComment(post._id)}
                      />
                      <Button type="primary" onClick={() => handleComment(post._id)}>
                        发送
                      </Button>
                    </div>

                    {activeTab === 'my' && (
                      <div style={{ marginTop: 12, textAlign: 'right' }}>
                        <Button
                          type="text"
                          danger
                          icon={<DeleteOutlined />}
                          onClick={() => handleDelete(post._id)}
                        >
                          删除
                        </Button>
                      </div>
                    )}
                  </Card>
                </List.Item>
              );
            }}
          />
        ) : (
          <Empty
            description={activeTab === 'my' ? '还没有发布过动态' : '暂无动态'}
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          >
            <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
              发布第一条动态
            </Button>
          </Empty>
        )}
      </Card>

      <Modal
        title="发布新动态"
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
            name="petId"
            label="关联宠物 (可选)"
          >
            <Select placeholder="选择要关联的宠物" allowClear>
              {pets.map((pet) => (
                <Option key={pet._id} value={pet._id}>
                  🐾 {pet.name} ({pet.species})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="content"
            label="说点什么..."
            rules={[{ required: true, message: '请输入内容' }, { max: 500, message: '内容不能超过500个字符' }]}
          >
            <TextArea
              rows={4}
              placeholder="分享你家宠物的精彩瞬间..."
              maxLength={500}
              showCount
            />
          </Form.Item>

          <Form.Item label="添加图片">
            <div className="image-upload-container">
              {tempImages.map((img, idx) => (
                <div key={idx} className="image-preview">
                  <img src={img} alt={`preview-${idx}`} />
                  <div
                    className="remove-btn"
                    onClick={() => setTempImages(tempImages.filter((_, i) => i !== idx))}
                  >
                    ×
                  </div>
                </div>
              ))}
              {tempImages.length < 9 && (
                <Upload {...uploadProps}>
                  <div
                    style={{
                      width: 100,
                      height: 100,
                      border: '2px dashed #d9d9d9',
                      borderRadius: 8,
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      cursor: 'pointer',
                      transition: 'border-color 0.3s'
                    }}
                  >
                    {uploading ? (
                      <div style={{ textAlign: 'center' }}>
                        <LoadingOutlined style={{ fontSize: 24, color: '#1890ff' }} />
                        <div style={{ fontSize: 12, color: '#999', marginTop: 4 }}>
                          {uploadProgress}%
                        </div>
                      </div>
                    ) : (
                      <div style={{ textAlign: 'center' }}>
                        <UploadOutlined style={{ fontSize: 24, color: '#999' }} />
                        <div style={{ fontSize: 12, color: '#999', marginTop: 4 }}>
                          上传图片
                        </div>
                        <div style={{ fontSize: 10, color: '#bfbfbf' }}>
                          {tempImages.length}/9
                        </div>
                      </div>
                    )}
                  </div>
                </Upload>
              )}
            </div>
            {uploading && uploadProgress > 0 && (
              <div style={{ width: 200, marginTop: 8 }}>
                <Progress percent={uploadProgress} size="small" />
              </div>
            )}
            <div style={{ fontSize: 12, color: '#999', marginTop: 8 }}>
              支持 JPG、PNG、GIF 格式，单张图片不超过 5MB，最多上传 9 张
            </div>
          </Form.Item>

          <Form.Item label="标签">
            <Input
              placeholder="输入标签后按回车添加"
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              onKeyDown={handleAddTag}
              style={{ marginBottom: 8 }}
            />
            <div className="tags-container">
              {tempTags.map((tag, idx) => (
                <span key={idx} className="tag-item">
                  #{tag}
                  <span
                    className="tag-close"
                    onClick={() => setTempTags(tempTags.filter((_, i) => i !== idx))}
                  >
                    ×
                  </span>
                </span>
              ))}
            </div>
          </Form.Item>

          <Form.Item
            name="visibility"
            label="可见范围"
            initialValue="公开"
          >
            <Select>
              <Option value="公开">🌍 公开</Option>
              <Option value="好友可见">👥 好友可见</Option>
              <Option value="仅自己可见">🔒 仅自己可见</Option>
            </Select>
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, marginTop: 24 }}>
            <Button type="primary" htmlType="submit" block size="large">
              发布动态
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Moments;