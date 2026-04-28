import { Router, Response } from 'express';
import db from '../database';
import { authMiddleware, AuthRequest } from '../middleware/auth';
import { CreateEventRequest } from '../types';

const router = Router();

router.get('/', (req: AuthRequest, res: Response) => {
  const page = parseInt(req.query.page as string) || 1;
  const limit = parseInt(req.query.limit as string) || 10;
  const offset = (page - 1) * limit;
  const hobbyId = req.query.hobbyId ? parseInt(req.query.hobbyId as string) : null;
  const groupId = req.query.groupId ? parseInt(req.query.groupId as string) : null;

  let query = `
    SELECT e.*, u.username, u.avatar, 
           h.name as hobby_name, g.name as group_name
    FROM events e 
    INNER JOIN users u ON e.user_id = u.id 
    LEFT JOIN hobbies h ON e.hobby_id = h.id
    LEFT JOIN groups g ON e.group_id = g.id
    WHERE e.event_date >= DATE('now')
  `;

  const conditions: string[] = [];
  const values: any[] = [];

  if (hobbyId) {
    conditions.push('e.hobby_id = ?');
    values.push(hobbyId);
  }
  if (groupId) {
    conditions.push('e.group_id = ?');
    values.push(groupId);
  }

  if (conditions.length > 0) {
    query += ' AND ' + conditions.join(' AND ');
  }

  query += ' ORDER BY e.event_date ASC LIMIT ? OFFSET ?';
  values.push(limit, offset);

  db.all(query, values, (err, events) => {
    if (err) {
      return res.status(500).json({ success: false, message: '获取活动列表失败' });
    }

    let countQuery = 'SELECT COUNT(*) as total FROM events WHERE event_date >= DATE(\'now\')';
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
        return res.status(500).json({ success: false, message: '获取活动总数失败' });
      }

      res.json({
        success: true,
        data: {
          events,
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
  const eventId = parseInt(req.params.id);
  const userId = req.userId;

  if (isNaN(eventId)) {
    return res.status(400).json({ success: false, message: '无效的活动ID' });
  }

  db.get(
    `SELECT e.*, u.username, u.avatar, 
            h.name as hobby_name, g.name as group_name
     FROM events e 
     INNER JOIN users u ON e.user_id = u.id 
     LEFT JOIN hobbies h ON e.hobby_id = h.id
     LEFT JOIN groups g ON e.group_id = g.id
     WHERE e.id = ?`,
    [eventId],
    (err, event) => {
      if (err) {
        return res.status(500).json({ success: false, message: '获取活动详情失败' });
      }

      if (!event) {
        return res.status(404).json({ success: false, message: '活动不存在' });
      }

      db.all(
        `SELECT u.id, u.username, u.avatar, er.status, er.registered_at
         FROM event_registrations er 
         INNER JOIN users u ON er.user_id = u.id 
         WHERE er.event_id = ?`,
        [eventId],
        (err, registrations: any[]) => {
          if (err) {
            return res.status(500).json({ success: false, message: '获取报名信息失败' });
          }

          const isRegistered = registrations.some((r: any) => r.id === userId);
          const registration = registrations.find((r: any) => r.id === userId);

          res.json({
            success: true,
            data: {
              ...event,
              registrations,
              isRegistered,
              registrationStatus: registration?.status
            }
          });
        }
      );
    }
  );
});

router.post('/', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const { title, description, hobbyId, groupId, location, eventDate, maxParticipants }: CreateEventRequest = req.body;

  if (!title || !description || !location || !eventDate) {
    return res.status(400).json({ success: false, message: '请填写所有必填字段' });
  }

  db.run(
    `INSERT INTO events 
     (title, description, user_id, hobby_id, group_id, location, event_date, max_participants) 
     VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
    [title, description, userId, hobbyId || null, groupId || null, location, eventDate, maxParticipants || 50],
    function (err) {
      if (err) {
        return res.status(500).json({ success: false, message: '发布活动失败' });
      }

      res.status(201).json({
        success: true,
        data: {
          id: this.lastID,
          title,
          description,
          userId,
          hobbyId,
          groupId,
          location,
          eventDate
        }
      });
    }
  );
});

router.post('/:id/register', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const eventId = parseInt(req.params.id);

  if (isNaN(eventId)) {
    return res.status(400).json({ success: false, message: '无效的活动ID' });
  }

  db.get('SELECT * FROM events WHERE id = ?', [eventId], (err, event: any) => {
    if (err) {
      return res.status(500).json({ success: false, message: '报名失败' });
    }

    if (!event) {
      return res.status(404).json({ success: false, message: '活动不存在' });
    }

    const eventDate = new Date(event.event_date);
    const now = new Date();
    if (eventDate < now) {
      return res.status(400).json({ success: false, message: '活动已结束' });
    }

    db.get(
      'SELECT COUNT(*) as count FROM event_registrations WHERE event_id = ?',
      [eventId],
      (err, countResult: { count: number }) => {
        if (err) {
          return res.status(500).json({ success: false, message: '报名失败' });
        }

        if (countResult.count >= event.max_participants) {
          return res.status(400).json({ success: false, message: '活动名额已满' });
        }

        db.run(
          'INSERT INTO event_registrations (event_id, user_id) VALUES (?, ?)',
          [eventId, userId],
          function (err) {
            if (err) {
              if (err.message.includes('UNIQUE constraint')) {
                return res.status(400).json({ success: false, message: '已报名该活动' });
              }
              return res.status(500).json({ success: false, message: '报名失败' });
            }

            db.run(
              'UPDATE events SET current_participants = current_participants + 1 WHERE id = ?',
              [eventId]
            );

            res.status(201).json({ success: true, message: '报名成功' });
          }
        );
      }
    );
  });
});

router.post('/:id/cancel', authMiddleware, (req: AuthRequest, res: Response) => {
  const userId = req.userId;
  const eventId = parseInt(req.params.id);

  if (isNaN(eventId)) {
    return res.status(400).json({ success: false, message: '无效的活动ID' });
  }

  db.get(
    'SELECT * FROM event_registrations WHERE event_id = ? AND user_id = ?',
    [eventId, userId],
    (err, registration) => {
      if (err) {
        return res.status(500).json({ success: false, message: '取消报名失败' });
      }

      if (!registration) {
        return res.status(404).json({ success: false, message: '未报名该活动' });
      }

      db.run(
        'DELETE FROM event_registrations WHERE event_id = ? AND user_id = ?',
        [eventId, userId],
        function (err) {
          if (err) {
            return res.status(500).json({ success: false, message: '取消报名失败' });
          }

          db.run(
            'UPDATE events SET current_participants = current_participants - 1 WHERE id = ?',
            [eventId]
          );

          res.json({ success: true, message: '取消报名成功' });
        }
      );
    }
  );
});

export default router;
