import { Router, Response } from 'express';
import db from '../database';
import { authMiddleware, AuthRequest } from '../middleware/auth';
import { Hobby } from '../types';

const router = Router();

router.get('/', (req: AuthRequest, res: Response) => {
  db.all('SELECT * FROM hobbies ORDER BY name', (err, rows: Hobby[]) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取兴趣圈列表失败' });
    }

    res.json({
      success: true,
      data: rows
    });
  });
});

router.get('/:id', (req: AuthRequest, res: Response) => {
  const id = parseInt(req.params.id);

  if (isNaN(id)) {
    return res.status(400).json({ success: false, message: '无效的兴趣圈ID' });
  }

  db.get('SELECT * FROM hobbies WHERE id = ?', [id], (err, row: Hobby | undefined) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取兴趣圈信息失败' });
    }

    if (!row) {
      return res.status(404).json({ success: false, message: '兴趣圈不存在' });
    }

    db.all(
      `SELECT u.id, u.username, u.avatar FROM users u 
       INNER JOIN user_hobbies uh ON u.id = uh.user_id 
       WHERE uh.hobby_id = ? LIMIT 10`,
      [id],
      (err, members) => {
        if (err) {
          return res.status(500).json({ success: false, message: '获取兴趣圈成员失败' });
        }

        db.all(
          `SELECT p.*, u.username, u.avatar FROM posts p 
           INNER JOIN users u ON p.user_id = u.id 
           WHERE p.hobby_id = ? ORDER BY p.created_at DESC LIMIT 10`,
          [id],
          (err, posts) => {
            if (err) {
              return res.status(500).json({ success: false, message: '获取兴趣圈帖子失败' });
            }

            db.all(
              `SELECT * FROM groups WHERE hobby_id = ?`,
              [id],
              (err, groups) => {
                if (err) {
                  return res.status(500).json({ success: false, message: '获取兴趣圈小组失败' });
                }

                res.json({
                  success: true,
                  data: {
                    ...row,
                    members,
                    posts,
                    groups
                  }
                });
              }
            );
          }
        );
      }
    );
  });
});

router.post('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const { name, description, icon, color } = req.body;

  if (!name) {
    return res.status(400).json({ success: false, message: '请输入兴趣圈名称' });
  }

  db.run(
    'INSERT INTO hobbies (name, description, icon, color) VALUES (?, ?, ?, ?)',
    [name, description || null, icon || null, color || null],
    function (err) {
      if (err) {
        if (err.message.includes('UNIQUE constraint')) {
          return res.status(400).json({ success: false, message: '兴趣圈名称已存在' });
        }
        return res.status(500).json({ success: false, message: '创建兴趣圈失败' });
      }

      res.status(201).json({
        success: true,
        data: {
          id: this.lastID,
          name,
          description,
          icon,
          color
        }
      });
    }
  );
});

router.get('/:id/groups', (req: AuthRequest, res: Response) => {
  const hobbyId = parseInt(req.params.id);

  if (isNaN(hobbyId)) {
    return res.status(400).json({ success: false, message: '无效的兴趣圈ID' });
  }

  db.all(
    `SELECT g.*, 
            COUNT(gm.id) as member_count,
            u.username as creator_name,
            u.avatar as creator_avatar
     FROM groups g 
     LEFT JOIN group_members gm ON g.id = gm.group_id
     INNER JOIN users u ON g.creator_id = u.id
     WHERE g.hobby_id = ? 
     GROUP BY g.id
     ORDER BY member_count DESC`,
    [hobbyId],
    (err, groups) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取兴趣圈小组失败' });
      }

      res.json({
        success: true,
        data: groups
      });
    }
  );
});

router.get('/:id/posts', (req: AuthRequest, res: Response) => {
  const hobbyId = parseInt(req.params.id);
  const page = parseInt(req.query.page as string) || 1;
  const limit = parseInt(req.query.limit as string) || 10;
  const offset = (page - 1) * limit;

  if (isNaN(hobbyId)) {
    return res.status(400).json({ success: false, message: '无效的兴趣圈ID' });
  }

  db.all(
    `SELECT p.*, u.username, u.avatar 
     FROM posts p 
     INNER JOIN users u ON p.user_id = u.id 
     WHERE p.hobby_id = ? AND p.group_id IS NULL
     ORDER BY p.created_at DESC 
     LIMIT ? OFFSET ?`,
    [hobbyId, limit, offset],
    (err, posts) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取兴趣圈帖子失败' });
      }

      db.get(
        'SELECT COUNT(*) as total FROM posts WHERE hobby_id = ? AND group_id IS NULL',
        [hobbyId],
        (err, countResult: { total: number }) => {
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
        }
      );
    }
  );
});

export default router;
