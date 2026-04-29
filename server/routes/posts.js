const express = require('express');
const router = express.Router();
const { body, validationResult, param, query } = require('express-validator');
const Post = require('../models/Post');
const auth = require('../middleware/auth');

router.get('/', auth, [
  query('userId').optional().isMongoId().withMessage('无效的用户ID'),
  query('page').optional().isInt({ min: 1 }).withMessage('页码必须大于0'),
  query('limit').optional().isInt({ min: 1, max: 50 }).withMessage('每页数量必须在1-50之间')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { userId, page = 1, limit = 10 } = req.query;
    const skip = (page - 1) * limit;

    let query = { visibility: '公开' };
    
    if (userId) {
      query.userId = userId;
      if (userId === req.user) {
        delete query.visibility;
      }
    }

    const total = await Post.countDocuments(query);
    const posts = await Post.find(query)
      .populate('userId', 'username avatar nickname')
      .populate('petId', 'name species avatar')
      .populate('comments.userId', 'username avatar nickname')
      .sort({ createdAt: -1 })
      .skip(skip)
      .limit(parseInt(limit));

    res.json({
      success: true,
      data: {
        posts,
        pagination: {
          page: parseInt(page),
          limit: parseInt(limit),
          total,
          pages: Math.ceil(total / limit)
        }
      }
    });
  } catch (error) {
    console.error('获取朋友圈列表错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.get('/my', auth, [
  query('page').optional().isInt({ min: 1 }).withMessage('页码必须大于0'),
  query('limit').optional().isInt({ min: 1, max: 50 }).withMessage('每页数量必须在1-50之间')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { page = 1, limit = 10 } = req.query;
    const skip = (page - 1) * limit;

    const total = await Post.countDocuments({ userId: req.user });
    const posts = await Post.find({ userId: req.user })
      .populate('userId', 'username avatar nickname')
      .populate('petId', 'name species avatar')
      .populate('comments.userId', 'username avatar nickname')
      .sort({ createdAt: -1 })
      .skip(skip)
      .limit(parseInt(limit));

    res.json({
      success: true,
      data: {
        posts,
        pagination: {
          page: parseInt(page),
          limit: parseInt(limit),
          total,
          pages: Math.ceil(total / limit)
        }
      }
    });
  } catch (error) {
    console.error('获取我的朋友圈错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.get('/:id', auth, [
  param('id').isMongoId().withMessage('无效的帖子ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const post = await Post.findById(req.params.id)
      .populate('userId', 'username avatar nickname')
      .populate('petId', 'name species avatar')
      .populate('comments.userId', 'username avatar nickname');
    
    if (!post) {
      return res.status(404).json({ 
        success: false, 
        message: '帖子不存在' 
      });
    }

    if (post.visibility !== '公开' && post.userId.toString() !== req.user) {
      return res.status(403).json({ 
        success: false, 
        message: '无权限查看此帖子' 
      });
    }

    res.json({
      success: true,
      data: {
        post
      }
    });
  } catch (error) {
    console.error('获取帖子详情错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/', auth, [
  body('content').notEmpty().withMessage('内容不能为空').isLength({ max: 500 }).withMessage('内容不能超过500个字符')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { content, petId, images, tags, visibility } = req.body;

    const post = new Post({
      userId: req.user,
      petId,
      content,
      images: images || [],
      tags: tags || [],
      visibility: visibility || '公开'
    });

    await post.save();
    await post.populate('userId', 'username avatar nickname');
    if (post.petId) {
      await post.populate('petId', 'name species avatar');
    }

    res.status(201).json({
      success: true,
      message: '帖子发布成功',
      data: {
        post
      }
    });
  } catch (error) {
    console.error('发布帖子错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/:id/like', auth, [
  param('id').isMongoId().withMessage('无效的帖子ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const post = await Post.findById(req.params.id);
    
    if (!post) {
      return res.status(404).json({ 
        success: false, 
        message: '帖子不存在' 
      });
    }

    const likeIndex = post.likes.indexOf(req.user);
    
    if (likeIndex > -1) {
      post.likes.splice(likeIndex, 1);
    } else {
      post.likes.push(req.user);
    }

    await post.save();

    res.json({
      success: true,
      message: likeIndex > -1 ? '取消点赞成功' : '点赞成功',
      data: {
        isLiked: likeIndex === -1,
        likeCount: post.likes.length
      }
    });
  } catch (error) {
    console.error('点赞错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.post('/:id/comment', auth, [
  param('id').isMongoId().withMessage('无效的帖子ID'),
  body('content').notEmpty().withMessage('评论内容不能为空').isLength({ max: 200 }).withMessage('评论不能超过200个字符')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const { content } = req.body;

    const post = await Post.findById(req.params.id);
    
    if (!post) {
      return res.status(404).json({ 
        success: false, 
        message: '帖子不存在' 
      });
    }

    post.comments.push({
      userId: req.user,
      content
    });

    await post.save();
    await post.populate('comments.userId', 'username avatar nickname');

    res.json({
      success: true,
      message: '评论成功',
      data: {
        comments: post.comments
      }
    });
  } catch (error) {
    console.error('评论错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

router.delete('/:id', auth, [
  param('id').isMongoId().withMessage('无效的帖子ID')
], async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ 
        success: false, 
        errors: errors.array() 
      });
    }

    const post = await Post.findOneAndDelete({ 
      _id: req.params.id, 
      userId: req.user 
    });
    
    if (!post) {
      return res.status(404).json({ 
        success: false, 
        message: '帖子不存在或无权限删除' 
      });
    }

    res.json({
      success: true,
      message: '帖子删除成功'
    });
  } catch (error) {
    console.error('删除帖子错误:', error);
    res.status(500).json({ 
      success: false, 
      message: '服务器错误，请稍后重试' 
    });
  }
});

module.exports = router;