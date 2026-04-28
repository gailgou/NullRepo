import { Router, Response } from 'express';
import db from '../database';
import { authMiddleware, AuthRequest } from '../middleware/auth';
import { CreatePostRequest, CreateTopicRequest } from '../types';

const router = Router();

router.get('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const page = parseInt(req.query.page as string) || 1;
  const limit = parseInt(req.query.limit as string) || 10;
  const offset = (page - 1) * limit;
  const hobbyId = req.query.hobbyId ? parseInt(req.query.hobbyId as string) : null;
  const groupId = req.query.groupId ? parseInt(req.query.groupId as string) : null;

  let query = `
    SELECT p.*, u.username, u.avatar, 
           h.name as hobby_name, g.name as group_name,
           (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
           (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count
    FROM posts p 
    INNER JOIN users u ON p.user_id = u.id 
    LEFT JOIN hobbies h ON p.hobby_id = h.id
    LEFT JOIN groups g ON p.group_id = g.id
  `;

  const conditions: string[] = [];
  const values: any[] = [];

  if (hobbyId) {
    conditions.push('p.hobby_id = ?');
    values.push(hobbyId);
  }
  if (groupId) {
    conditions.push('p.group_id = ?');
    values.push(groupId);
  }

  if (conditions.length > 0) {
    query += ' WHERE ' + conditions.join(' AND ');
  }

  query += ' ORDER BY p.created_at DESC LIMIT ? OFFSET ?';
  values.push(limit, offset);

  db.all(query, values, (err, posts) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取帖子列表失败' });
    }

    let countQuery = 'SELECT COUNT(*) as total FROM posts WHERE 1=1';
    const countValues: any[] = [];

    if (hobbyId) {
      countQuery += ' AND hobby_id = ?';
      countValues.push(hobbyId);
    }
    if (groupId) {
      countQuery += ' AND group_id = ?';
      countValues.push(groupId);
    }

    db.get(countQuery, countValues, (err, countResult: { total: number }) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取帖子总数失败' });
      }

      res.json({
        success: true,
        data: {
          posts,
          pagination: {
            page,
            limit,
            total: countResult.total,
            totalPages: Math.ceil(countResult.total / limit)
          }
        }
      });
    });
  });
});

router.get('/:id', authMiddleware, (req: AuthRequest, res: Response) => {
  const postId = parseInt(req.params.id);
  const userId = req.userId;

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  db.get(
    `SELECT p.*, u.username, u.avatar, 
            h.name as hobby_name, g.name as group_name,
            (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count,
            (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count
     FROM posts p 
     INNER JOIN users u ON p.user_id = u.id 
     LEFT JOIN hobbies h ON p.hobby_id = h.id
     LEFT JOIN groups g ON p.group_id = g.id
     WHERE p.id = ?`,
    [postId],
    (err, post) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取帖子详情失败' });
      }

      if (!post) {
        return res.status(404).json({ success: false, message: '帖子不存在' });
      }

      db.get(
        'SELECT * FROM likes WHERE post_id = ? AND user_id = ?',
        [postId, userId],
        (err, userLike) => {
          db.all(
            `SELECT c.*, u.username, u.avatar 
             FROM comments c 
             INNER JOIN users u ON c.user_id = u.id 
             WHERE c.post_id = ? 
             ORDER BY c.created_at DESC`,
            [postId],
            (err, comments) => {
              if (err) {
                return res.status(500).json({ success: false, message: '获取评论失败' });
              }

              res.json({
                success: true,
                data: {
                  ...post,
                  isLiked: !!userLike,
                  comments
                }
              });
            }
          );
        }
      );
    }
  );
});

router.post('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const { title, content, hobbyId, groupId, images }: CreatePostRequest = req.body;

  if (!title || !content) {
    return res.status(400).json({ success: false, message: '请填写帖子标题和内容' });
  }

  db.run(
    'INSERT INTO posts (title, content, user_id, hobby_id, group_id, images) VALUES (?, ?, ?, ?, ?, ?)',
    [title, content, userId, hobbyId || null, groupId || null, images || null],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '发布帖子失败' });
      }

      res.status(201).json({
        success: true,
        data: {
          id: this.lastID,
          title,
          content,
          userId,
          hobbyId,
          groupId
        }
      });
    }
  );
});

router.put('/:id', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const postId = parseInt(req.params.id);
  const { title, content, images } = req.body;

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  db.get('SELECT * FROM posts WHERE id = ?', [postId], (err, post: any) => {
    if (err) {
      return res.status(500).json({ success: false, message: '更新帖子失败' });
    }

    if (!post) {
      return res.status(404).json({ success: false, message: '帖子不存在' });
    }

    if (post.user_id !== userId) {
      return res.status(403).json({ success: false, message: '无权编辑此帖子' });
    }

    const updates: string[] = ['updated_at = CURRENT_TIMESTAMP'];
    const values: any[] = [];

    if (title) {
      updates.push('title = ?');
      values.push(title);
    }
    if (content) {
      updates.push('content = ?');
      values.push(content);
    }
    if (images !== undefined) {
      updates.push('images = ?');
      values.push(images);
    }

    values.push(postId);

    db.run(
      `UPDATE posts SET ${updates.join(', ')} WHERE id = ?`,
      values,
      function (err) {
        if (err) {
          return res.status(500).json({ success: false, message: '更新帖子失败' });
        }

        res.json({ success: true, message: '更新成功' });
      }
    );
  });
});

router.delete('/:id', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const postId = parseInt(req.params.id);

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  db.get('SELECT * FROM posts WHERE id = ?', [postId], (err, post: any) => {
    if (err) {
      return res.status(500).json({ success: false, message: '删除帖子失败' });
    }

    if (!post) {
      return res.status(404).json({ success: false, message: '帖子不存在' });
    }

    if (post.user_id !== userId) {
      return res.status(403).json({ success: false, message: '无权删除此帖子' });
    }

    db.serialize(() => {
      db.run('DELETE FROM likes WHERE post_id = ?', [postId]);
      db.run('DELETE FROM comments WHERE post_id = ?', [postId]);
      db.run('DELETE FROM posts WHERE id = ?', [postId], function (err) {
        if (err) {
          return res.status(500).json({ success: false, message: '删除帖子失败' });
        }

        res.json({ success: true, message: '删除成功' });
      });
    });
  });
});

router.post('/:id/like', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const postId = parseInt(req.params.id);

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  db.get('SELECT * FROM posts WHERE id = ?', [postId], (err, post) => {
    if (err) {
      return res.status(500).json({ success: false, message: '点赞失败' });
    }

    if (!post) {
      return res.status(404).json({ success: false, message: '帖子不存在' });
    }

    db.run(
      'INSERT INTO likes (user_id, post_id) VALUES (?, ?)',
      [userId, postId],
      function (err) {
        if (err) {
          if (err.message.includes('UNIQUE constraint')) {
            return res.status(400).json({ success: false, message: '已点赞' });
          }
          return res.status(500).json({ success: false, message: '点赞失败' });
        }

        res.status(201).json({ success: true, message: '点赞成功' });
      }
    );
  });
});

router.post('/:id/unlike', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const postId = parseInt(req.params.id);

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  db.run(
    'DELETE FROM likes WHERE user_id = ? AND post_id = ?',
    [userId, postId],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '取消点赞失败' });
      }

      if (this.changes === 0) {
        return res.status(404).json({ success: false, message: '未点赞' });
      }

      res.json({ success: true, message: '取消点赞成功' });
    }
  );
});

router.post('/:id/comment', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const postId = parseInt(req.params.id);
  const { content, parentId } = req.body;

  if (isNaN(postId)) {
    return res.status(400).json({ success: false, message: '无效的帖子ID' });
  }

  if (!content) {
    return res.status(400).json({ success: false, message: '请填写评论内容' });
  }

  db.get('SELECT * FROM posts WHERE id = ?', [postId], (err, post) => {
    if (err) {
      return res.status(500).json({ success: false, message: '评论失败' });
    }

    if (!post) {
      return res.status(404).json({ success: false, message: '帖子不存在' });
    }

    db.run(
      'INSERT INTO comments (content, user_id, post_id, parent_id) VALUES (?, ?, ?, ?)',
      [content, userId, postId, parentId || null],
      function (err) {
        if (err) {
          return res.status(500).json({ success: false, message: '评论失败' });
        }

        res.status(201).json({
          success: true,
          data: {
            id: this.lastID,
            content,
            userId,
            postId,
            parentId
          }
        });
      }
    );
  });
});

export default router;
