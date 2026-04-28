import { Router, Response } from 'express';
import bcrypt from 'bcryptjs';
import db from '../database';
import { generateToken, AuthRequest, authMiddleware } from '../middleware/auth';
import { User, RegisterRequest, LoginRequest } from '../types';

const router = Router();

router.post('/register', async (req: AuthRequest, res: Response) => {
  try {
    const { username, email, password }: RegisterRequest = req.body;

    if (!username || !email || !password) {
      return res.status(400).json({ success: false, message: '请填写所有必填字段' });
    }

    const hashedPassword = await bcrypt.hash(password, 10);

    db.run(
      'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
      [username, email, hashedPassword],
      function (err) {
        if (err) {
          if (err.message.includes('UNIQUE constraint')) {
            return res.status(400).json({ success: false, message: '用户名或邮箱已存在' });
          }
          return res.status(500).json({ success: false, message: '注册失败' });
        }

        const token = generateToken(this.lastID);
        res.status(201).json({
          success: true,
          data: {
            userId: this.lastID,
            username,
            email,
            token
          }
        });
      }
    );
  } catch (error) {
    res.status(500).json({ success: false, message: '服务器错误' });
  }
});

router.post('/login', (req: AuthRequest, res: Response) => {
  try {
    const { email, password }: LoginRequest = req.body;

    if (!email || !password) {
      return res.status(400).json({ success: false, message: '请填写邮箱和密码' });
    }

    db.get('SELECT * FROM users WHERE email = ?', [email], async (err, row: User | undefined) => {
      if (err) {
        return res.status(500).json({ success: false, message: '登录失败' });
      }

      if (!row) {
        return res.status(401).json({ success: false, message: '邮箱或密码错误' });
      }

      const isPasswordValid = await bcrypt.compare(password, row.password);

      if (!isPasswordValid) {
        return res.status(401).json({ success: false, message: '邮箱或密码错误' });
      }

      const token = generateToken(row.id);

      res.json({
        success: true,
        data: {
          userId: row.id,
          username: row.username,
          email: row.email,
          avatar: row.avatar,
          bio: row.bio,
          token
        }
      });
    });
  } catch (error) {
    res.status(500).json({ success: false, message: '服务器错误' });
  }
});

router.get('/profile', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;

  db.get('SELECT id, username, email, avatar, bio, created_at FROM users WHERE id = ?', [userId], (err, row: User | undefined) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取用户信息失败' });
    }

    if (!row) {
      return res.status(404).json({ success: false, message: '用户不存在' });
    }

    db.all(
      `SELECT h.* FROM hobbies h 
       INNER JOIN user_hobbies uh ON h.id = uh.hobby_id 
       WHERE uh.user_id = ?`,
      [userId],
      (err, hobbies) => {
        if (err) {
          return res.status(500).json({ success: false, message: '获取用户兴趣失败' });
        }

        res.json({
          success: true,
          data: {
            ...row,
            hobbies
          }
        });
      }
    );
  });
});

router.put('/profile', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const { username, avatar, bio } = req.body;

  const updates: string[] = [];
  const values: any[] = [];

  if (username) {
    updates.push('username = ?');
    values.push(username);
  }
  if (avatar !== undefined) {
    updates.push('avatar = ?');
    values.push(avatar);
  }
  if (bio !== undefined) {
    updates.push('bio = ?');
    values.push(bio);
  }

  if (updates.length === 0) {
    return res.status(400).json({ success: false, message: '没有需要更新的字段' });
  }

  updates.push('updated_at = CURRENT_TIMESTAMP');
  values.push(userId);

  db.run(
    `UPDATE users SET ${updates.join(', ')} WHERE id = ?`,
    values,
    function (err) {
      if (err) {
        if (err.message.includes('UNIQUE constraint')) {
          return res.status(400).json({ success: false, message: '用户名已存在' });
        }
        return res.status(500).json({ success: false, message: '更新用户信息失败' });
      }

      res.json({ success: true, message: '更新成功' });
    }
  );
});

router.post('/bind-hobby', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const { hobbyId } = req.body;

  if (!hobbyId) {
    return res.status(400).json({ success: false, message: '请选择兴趣圈' });
  }

  db.get('SELECT * FROM hobbies WHERE id = ?', [hobbyId], (err, hobby) => {
    if (err) {
      return res.status(500).json({ success: false, message: '绑定兴趣圈失败' });
    }

    if (!hobby) {
      return res.status(404).json({ success: false, message: '兴趣圈不存在' });
    }

    db.run(
      'INSERT INTO user_hobbies (user_id, hobby_id) VALUES (?, ?)',
      [userId, hobbyId],
      function (err) {
        if (err) {
          if (err.message.includes('UNIQUE constraint')) {
            return res.status(400).json({ success: false, message: '已绑定该兴趣圈' });
          }
          return res.status(500).json({ success: false, message: '绑定兴趣圈失败' });
        }

        res.status(201).json({ success: true, message: '绑定成功' });
      }
    );
  });
});

router.delete('/unbind-hobby/:hobbyId', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const hobbyId = parseInt(req.params.hobbyId);

  if (isNaN(hobbyId)) {
    return res.status(400).json({ success: false, message: '无效的兴趣圈ID' });
  }

  db.run(
    'DELETE FROM user_hobbies WHERE user_id = ? AND hobby_id = ?',
    [userId, hobbyId],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '解绑兴趣圈失败' });
      }

      if (this.changes === 0) {
        return res.status(404).json({ success: false, message: '未绑定该兴趣圈' });
      }

      res.json({ success: true, message: '解绑成功' });
    }
  );
});

export default router;
