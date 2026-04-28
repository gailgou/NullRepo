import { Router, Response } from 'express';
import db from '../database';
import { authMiddleware, AuthRequest } from '../middleware/auth';
import { CreateTopicRequest } from '../types';

const router = Router();

router.get('/', (req: AuthRequest, res: Response) => {
  const page = parseInt(req.query.page as string) || 1;
  const limit = parseInt(req.query.limit as string) || 10;
  const offset = (page - 1) * limit;
  const hobbyId = req.query.hobbyId ? parseInt(req.query.hobbyId as string) : null;
  const groupId = req.query.groupId ? parseInt(req.query.groupId as string) : null;

  let query = `
    SELECT t.*, u.username, u.avatar, 
           h.name as hobby_name, g.name as group_name,
           (SELECT COUNT(*) FROM topic_replies WHERE topic_id = t.id) as reply_count
    FROM topics t 
    INNER JOIN users u ON t.user_id = u.id 
    LEFT JOIN hobbies h ON t.hobby_id = h.id
    LEFT JOIN groups g ON t.group_id = g.id
  `;

  const conditions: string[] = [];
  const values: any[] = [];

  if (hobbyId) {
    conditions.push('t.hobby_id = ?');
    values.push(hobbyId);
  }
  if (groupId) {
    conditions.push('t.group_id = ?');
    values.push(groupId);
  }

  if (conditions.length > 0) {
    query += ' WHERE ' + conditions.join(' AND ');
  }

  query += ' ORDER BY t.updated_at DESC LIMIT ? OFFSET ?';
  values.push(limit, offset);

  db.all(query, values, (err, topics) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取话题列表失败' });
    }

    let countQuery = 'SELECT COUNT(*) as total FROM topics WHERE 1=1';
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
        return res.status(500).json({ success: false, message: '获取话题总数失败' });
      }

      res.json({
        success: true,
        data: {
          topics,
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
  const topicId = parseInt(req.params.id);
  const userId = req.userId;

  if (isNaN(topicId)) {
    return res.status(400).json({ success: false, message: '无效的话题ID' });
  }

  db.run(
    'UPDATE topics SET views = views + 1 WHERE id = ?',
    [topicId],
    (err) => {
      if (err) {
        console.error('更新浏览量失败', err);
      }
    }
  );

  db.get(
    `SELECT t.*, u.username, u.avatar, 
            h.name as hobby_name, g.name as group_name
     FROM topics t 
     INNER JOIN users u ON t.user_id = u.id 
     LEFT JOIN hobbies h ON t.hobby_id = h.id
     LEFT JOIN groups g ON t.group_id = g.id
     WHERE t.id = ?`,
    [topicId],
    (err, topic) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取话题详情失败' });
      }

      if (!topic) {
        return res.status(404).json({ success: false, message: '话题不存在' });
      }

      db.all(
        `SELECT tr.*, u.username, u.avatar 
         FROM topic_replies tr 
         INNER JOIN users u ON tr.user_id = u.id 
         WHERE tr.topic_id = ? 
         ORDER BY tr.created_at ASC`,
        [topicId],
        (err, replies) => {
          if (err) {
            return res.status(500).json({ success: false, message: '获取回复失败' });
          }

          res.json({
            success: true,
            data: {
              ...topic,
              replies
            }
          });
        }
      );
    }
  );
});

router.post('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const { title, content, hobbyId, groupId }: CreateTopicRequest = req.body;

  if (!title || !content) {
    return res.status(400).json({ success: false, message: '请填写话题标题和内容' });
  }

  db.run(
    'INSERT INTO topics (title, content, user_id, hobby_id, group_id) VALUES (?, ?, ?, ?, ?)',
    [title, content, userId, hobbyId || null, groupId || null],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '发起话题失败' });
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

router.post('/:id/reply', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const topicId = parseInt(req.params.id);
  const { content, parentId } = req.body;

  if (isNaN(topicId)) {
    return res.status(400).json({ success: false, message: '无效的话题ID' });
  }

  if (!content) {
    return res.status(400).json({ success: false, message: '请填写回复内容' });
  }

  db.get('SELECT * FROM topics WHERE id = ?', [topicId], (err, topic) => {
    if (err) {
      return res.status(500).json({ success: false, message: '回复失败' });
    }

    if (!topic) {
      return res.status(404).json({ success: false, message: '话题不存在' });
    }

    db.run(
      'INSERT INTO topic_replies (topic_id, user_id, content, parent_id) VALUES (?, ?, ?, ?)',
      [topicId, userId, content, parentId || null],
      function (err) {
        if (err) {
          return res.status(500).json({ success: false, message: '回复失败' });
        }

        db.run(
          'UPDATE topics SET updated_at = CURRENT_TIMESTAMP WHERE id = ?',
          [topicId]
        );

        res.status(201).json({
          success: true,
          data: {
            id: this.lastID,
            topicId,
            userId,
            content,
            parentId
          }
        });
      }
    );
  });
});

export default router;
