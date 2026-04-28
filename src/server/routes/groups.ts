import { Router, Response } from 'express';
import db from '../database';
import { authMiddleware, AuthRequest } from '../middleware/auth';
import { CreateGroupRequest, Group, GroupWithDetails, GroupMemberWithUser } from '../types';

const router = Router();

router.get('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;

  db.all(
    `SELECT g.*, 
            COUNT(gm.id) as member_count,
            u.username as creator_name,
            u.avatar as creator_avatar
     FROM groups g 
     INNER JOIN group_members gm ON g.id = gm.group_id
     INNER JOIN users u ON g.creator_id = u.id
     WHERE gm.user_id = ? 
     GROUP BY g.id
     ORDER BY g.created_at DESC`,
    [userId],
    (err, groups: GroupWithDetails[]) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取用户小组失败' });
      }

      res.json({
        success: true,
        data: groups
      });
    }
  );
});

router.get('/:id', authMiddleware, (req: AuthRequest, res: Response) => {
  const groupId = parseInt(req.params.id);
  const userId = req.userId;

  if (isNaN(groupId)) {
    return res.status(400).json({ success: false, message: '无效的小组ID' });
  }

  db.get(
    `SELECT g.*, 
            u.username as creator_name,
            u.avatar as creator_avatar
     FROM groups g 
     INNER JOIN users u ON g.creator_id = u.id
     WHERE g.id = ?`,
    [groupId],
    (err, group: GroupWithDetails | undefined) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取小组信息失败' });
      }

      if (!group) {
        return res.status(404).json({ success: false, message: '小组不存在' });
      }

      db.all(
        `SELECT u.id, u.username, u.avatar, gm.role, gm.joined_at
         FROM group_members gm 
         INNER JOIN users u ON gm.user_id = u.id 
         WHERE gm.group_id = ?`,
        [groupId],
        (err, members: GroupMemberWithUser[]) => {
          if (err) {
            return res.status(500).json({ success: false, message: '获取小组成员失败' });
          }

          db.all(
            `SELECT p.*, u.username, u.avatar 
             FROM posts p 
             INNER JOIN users u ON p.user_id = u.id 
             WHERE p.group_id = ? 
             ORDER BY p.created_at DESC LIMIT 10`,
            [groupId],
            (err, posts) => {
              if (err) {
                return res.status(500).json({ success: false, message: '获取小组帖子失败' });
              }

              const isMember = members.some((m: any) => m.id === userId);
              const memberRole = members.find((m: any) => m.id === userId)?.role;

              res.json({
                success: true,
                data: {
                  ...group,
                  members,
                  posts,
                  isMember,
                  memberRole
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
  const { name, description, hobbyId, maxMembers }: CreateGroupRequest = req.body;

  if (!name || !hobbyId) {
    return res.status(400).json({ success: false, message: '请填写小组名称和选择兴趣圈' });
  }

  db.run(
    'INSERT INTO groups (name, description, hobby_id, creator_id, max_members) VALUES (?, ?, ?, ?, ?)',
    [name, description || null, hobbyId, userId, maxMembers || 100],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '创建小组失败' });
      }

      const groupId = this.lastID;

      db.run(
        'INSERT INTO group_members (group_id, user_id, role) VALUES (?, ?, ?)',
        [groupId, userId, 'admin'],
        (err) => {
          if (err) {
            return res.status(500).json({ success: false, message: '创建小组失败' });
          }

          res.status(201).json({
            success: true,
            data: {
              id: groupId,
              name,
              description,
              hobbyId,
              creatorId: userId
            }
          });
        }
      );
    }
  );
});

router.post('/:id/join', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const groupId = parseInt(req.params.id);

  if (isNaN(groupId)) {
    return res.status(400).json({ success: false, message: '无效的小组ID' });
  }

  db.get('SELECT * FROM groups WHERE id = ?', [groupId], (err, group: Group | undefined) => {
    if (err) {
      return res.status(500).json({ success: false, message: '加入小组失败' });
    }

    if (!group) {
      return res.status(404).json({ success: false, message: '小组不存在' });
    }

    db.get(
      'SELECT COUNT(*) as count FROM group_members WHERE group_id = ?',
      [groupId],
      (err, countResult: { count: number }) => {
        if (err) {
          return res.status(500).json({ success: false, message: '加入小组失败' });
        }

        if (countResult.count >= group.max_members) {
          return res.status(400).json({ success: false, message: '小组成员已满' });
        }

        db.run(
          'INSERT INTO group_members (group_id, user_id) VALUES (?, ?)',
          [groupId, userId],
          function (err) {
            if (err) {
              if (err.message.includes('UNIQUE constraint')) {
                return res.status(400).json({ success: false, message: '已加入该小组' });
              }
              return res.status(500).json({ success: false, message: '加入小组失败' });
            }

            res.status(201).json({ success: true, message: '加入成功' });
          }
        );
      }
    );
  });
});

router.post('/:id/leave', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const groupId = parseInt(req.params.id);

  if (isNaN(groupId)) {
    return res.status(400).json({ success: false, message: '无效的小组ID' });
  }

  db.get(
    'SELECT * FROM group_members WHERE group_id = ? AND user_id = ?',
    [groupId, userId],
    (err, member: { role: string } | undefined) => {
      if (err) {
        return res.status(500).json({ success: false, message: '退出小组失败' });
      }

      if (!member) {
        return res.status(404).json({ success: false, message: '未加入该小组' });
      }

      if (member.role === 'admin') {
        return res.status(400).json({ success: false, message: '组长不能退出小组，请先转让组长' });
      }

      db.run(
        'DELETE FROM group_members WHERE group_id = ? AND user_id = ?',
        [groupId, userId],
        function (err) {
          if (err) {
            return res.status(500).json({ success: false, message: '退出小组失败' });
          }

          res.json({ success: true, message: '退出成功' });
        }
      );
    }
  );
});

export default router;
