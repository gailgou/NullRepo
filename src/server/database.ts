import sqlite3 from 'sqlite3';
import path from 'path';
import bcrypt from 'bcryptjs';

const dbPath = path.join(process.cwd(), 'data', 'hobby.db');

const db = new sqlite3.Database(dbPath);

export const initDatabase = () => {
  return new Promise<void>((resolve, reject) => {
    db.serialize(() => {
      db.run(`
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE,
          email TEXT NOT NULL UNIQUE,
          password TEXT NOT NULL,
          avatar TEXT,
          bio TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS hobbies (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL UNIQUE,
          description TEXT,
          icon TEXT,
          color TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS user_hobbies (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          hobby_id INTEGER NOT NULL,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (hobby_id) REFERENCES hobbies (id),
          UNIQUE(user_id, hobby_id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS groups (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          description TEXT,
          hobby_id INTEGER NOT NULL,
          creator_id INTEGER NOT NULL,
          max_members INTEGER DEFAULT 100,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (hobby_id) REFERENCES hobbies (id),
          FOREIGN KEY (creator_id) REFERENCES users (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS group_members (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          group_id INTEGER NOT NULL,
          user_id INTEGER NOT NULL,
          role TEXT DEFAULT 'member',
          joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (group_id) REFERENCES groups (id),
          FOREIGN KEY (user_id) REFERENCES users (id),
          UNIQUE(group_id, user_id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS posts (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          content TEXT NOT NULL,
          user_id INTEGER NOT NULL,
          hobby_id INTEGER,
          group_id INTEGER,
          images TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (hobby_id) REFERENCES hobbies (id),
          FOREIGN KEY (group_id) REFERENCES groups (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS topics (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          content TEXT NOT NULL,
          user_id INTEGER NOT NULL,
          hobby_id INTEGER,
          group_id INTEGER,
          views INTEGER DEFAULT 0,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (hobby_id) REFERENCES hobbies (id),
          FOREIGN KEY (group_id) REFERENCES groups (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS topic_replies (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          topic_id INTEGER NOT NULL,
          user_id INTEGER NOT NULL,
          content TEXT NOT NULL,
          parent_id INTEGER,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (topic_id) REFERENCES topics (id),
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (parent_id) REFERENCES topic_replies (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          description TEXT NOT NULL,
          user_id INTEGER NOT NULL,
          hobby_id INTEGER,
          group_id INTEGER,
          location TEXT NOT NULL,
          event_date DATETIME NOT NULL,
          max_participants INTEGER DEFAULT 50,
          current_participants INTEGER DEFAULT 0,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (hobby_id) REFERENCES hobbies (id),
          FOREIGN KEY (group_id) REFERENCES groups (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS event_registrations (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          event_id INTEGER NOT NULL,
          user_id INTEGER NOT NULL,
          status TEXT DEFAULT 'registered',
          registered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (event_id) REFERENCES events (id),
          FOREIGN KEY (user_id) REFERENCES users (id),
          UNIQUE(event_id, user_id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS comments (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          content TEXT NOT NULL,
          user_id INTEGER NOT NULL,
          post_id INTEGER,
          topic_id INTEGER,
          event_id INTEGER,
          parent_id INTEGER,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (post_id) REFERENCES posts (id),
          FOREIGN KEY (topic_id) REFERENCES topics (id),
          FOREIGN KEY (event_id) REFERENCES events (id),
          FOREIGN KEY (parent_id) REFERENCES comments (id)
        )
      `);

      db.run(`
        CREATE TABLE IF NOT EXISTS likes (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          post_id INTEGER,
          comment_id INTEGER,
          topic_id INTEGER,
          event_id INTEGER,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users (id),
          FOREIGN KEY (post_id) REFERENCES posts (id),
          FOREIGN KEY (comment_id) REFERENCES comments (id),
          FOREIGN KEY (topic_id) REFERENCES topics (id),
          FOREIGN KEY (event_id) REFERENCES events (id)
        )
      `);

      resolve();
    });
  });
};

export const seedTestData = async () => {
  const checkTableEmpty = (tableName: string): Promise<boolean> => {
    return new Promise((resolve, reject) => {
      db.get(`SELECT COUNT(*) as count FROM ${tableName}`, (err: any, row: { count: number }) => {
        if (err) reject(err);
        else resolve(row.count === 0);
      });
    });
  };

  const hobbiesEmpty = await checkTableEmpty('hobbies');
  const usersEmpty = await checkTableEmpty('users');
  
  if (!hobbiesEmpty && !usersEmpty) {
    console.log('测试数据已存在，跳过初始化');
    return;
  }

  const hobbies = [
    { name: '摄影', description: '用镜头记录生活中的美好瞬间', icon: '📷', color: '#FF6B6B' },
    { name: '绘画', description: '用画笔创造艺术世界', icon: '🎨', color: '#4ECDC4' },
    { name: '音乐', description: '用音符表达情感', icon: '🎵', color: '#45B7D1' },
    { name: '读书', description: '在书中寻找智慧', icon: '📚', color: '#96CEB4' },
    { name: '运动', description: '锻炼身体，享受运动快乐', icon: '⚽', color: '#FFEAA7' },
    { name: '烹饪', description: '制作美味佳肴', icon: '🍳', color: '#DDA0DD' },
    { name: '旅行', description: '探索世界的美好', icon: '✈️', color: '#98D8C8' },
    { name: '游戏', description: '虚拟世界的冒险', icon: '🎮', color: '#F7DC6F' }
  ];

  const users = [
    { username: '小明', email: 'xiaoming@example.com', password: '123456', avatar: '👨', bio: '热爱摄影和旅行' },
    { username: '小红', email: 'xiaohong@example.com', password: '123456', avatar: '👩', bio: '喜欢绘画和音乐' },
    { username: '小刚', email: 'xiaogang@example.com', password: '123456', avatar: '🧑', bio: '运动爱好者，喜欢踢足球' },
    { username: '小美', email: 'xiaomei@example.com', password: '123456', avatar: '👧', bio: '读书和烹饪是我的最爱' },
    { username: '阿强', email: 'aqiang@example.com', password: '123456', avatar: '👱', bio: '游戏玩家，喜欢探索新游戏' }
  ];

  const insertHobby = (hobby: typeof hobbies[0]) => {
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT OR IGNORE INTO hobbies (name, description, icon, color) VALUES (?, ?, ?, ?)',
        [hobby.name, hobby.description, hobby.icon, hobby.color],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  const insertUser = async (user: typeof users[0]) => {
    const hashedPassword = await bcrypt.hash(user.password, 10);
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT OR IGNORE INTO users (username, email, password, avatar, bio) VALUES (?, ?, ?, ?, ?)',
        [user.username, user.email, hashedPassword, user.avatar, user.bio],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  const hobbyIds: number[] = [];
  const userIds: number[] = [];

  for (const hobby of hobbies) {
    const id = await insertHobby(hobby);
    hobbyIds.push(id);
  }

  for (const user of users) {
    const id = await insertUser(user);
    userIds.push(id);
  }

  const bindUserHobby = (userId: number, hobbyId: number) => {
    return new Promise<void>((resolve, reject) => {
      db.run(
        'INSERT OR IGNORE INTO user_hobbies (user_id, hobby_id) VALUES (?, ?)',
        [userId, hobbyId],
        (err) => {
          if (err) reject(err);
          else resolve();
        }
      );
    });
  };

  await bindUserHobby(userIds[0], hobbyIds[0]);
  await bindUserHobby(userIds[0], hobbyIds[6]);
  await bindUserHobby(userIds[1], hobbyIds[1]);
  await bindUserHobby(userIds[1], hobbyIds[2]);
  await bindUserHobby(userIds[2], hobbyIds[4]);
  await bindUserHobby(userIds[3], hobbyIds[3]);
  await bindUserHobby(userIds[3], hobbyIds[5]);
  await bindUserHobby(userIds[4], hobbyIds[7]);

  const createGroup = (name: string, description: string, hobbyId: number, creatorId: number) => {
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT INTO groups (name, description, hobby_id, creator_id) VALUES (?, ?, ?, ?)',
        [name, description, hobbyId, creatorId],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  const joinGroup = (groupId: number, userId: number, role: string = 'member') => {
    return new Promise<void>((resolve, reject) => {
      db.run(
        'INSERT INTO group_members (group_id, user_id, role) VALUES (?, ?, ?)',
        [groupId, userId, role],
        (err) => {
          if (err) reject(err);
          else resolve();
        }
      );
    });
  };

  const photographyGroup = await createGroup('风光摄影爱好者', '分享风光摄影作品和技巧', hobbyIds[0], userIds[0]);
  const paintingGroup = await createGroup('水彩画交流', '水彩画爱好者的聚集地', hobbyIds[1], userIds[1]);
  const footballGroup = await createGroup('周末足球局', '每周一起踢足球', hobbyIds[4], userIds[2]);
  const bookClub = await createGroup('文学读书会', '每月共读一本好书', hobbyIds[3], userIds[3]);
  const gamingGroup = await createGroup('RPG游戏公会', '角色扮演游戏爱好者', hobbyIds[7], userIds[4]);

  await joinGroup(photographyGroup, userIds[0], 'admin');
  await joinGroup(photographyGroup, userIds[1], 'member');
  await joinGroup(paintingGroup, userIds[1], 'admin');
  await joinGroup(paintingGroup, userIds[3], 'member');
  await joinGroup(footballGroup, userIds[2], 'admin');
  await joinGroup(footballGroup, userIds[0], 'member');
  await joinGroup(footballGroup, userIds[4], 'member');
  await joinGroup(bookClub, userIds[3], 'admin');
  await joinGroup(bookClub, userIds[1], 'member');
  await joinGroup(gamingGroup, userIds[4], 'admin');
  await joinGroup(gamingGroup, userIds[2], 'member');

  const createPost = (title: string, content: string, userId: number, hobbyId: number, groupId?: number) => {
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT INTO posts (title, content, user_id, hobby_id, group_id) VALUES (?, ?, ?, ?, ?)',
        [title, content, userId, hobbyId, groupId || null],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  await createPost(
    '周末拍摄的日落照片',
    '周末去海边拍了一组日落，真的太美了！光线变化很快，需要不停调整参数。分享几张我最喜欢的，大家觉得怎么样？',
    userIds[0],
    hobbyIds[0],
    photographyGroup
  );

  await createPost(
    '我的第一幅水彩画',
    '刚开始学习水彩画，这是我的第一幅作品。虽然还有很多不足，但感觉画水彩真的很治愈。大家有什么学习建议吗？',
    userIds[1],
    hobbyIds[1],
    paintingGroup
  );

  await createPost(
    '本周日足球活动预告',
    '本周日下午3点，在城市公园足球场有一场友谊赛。已经有8人报名，还可以再来几个。想参加的私信我！',
    userIds[2],
    hobbyIds[4],
    footballGroup
  );

  await createPost(
    '《百年孤独》读后感',
    '刚读完马尔克斯的《百年孤独》，这本书真的太震撼了。魔幻现实主义的写法让整个故事充满了神秘感。推荐给所有喜欢文学的朋友！',
    userIds[3],
    hobbyIds[3],
    bookClub
  );

  await createPost(
    '最近在玩的RPG游戏推荐',
    '最近沉迷《博德之门3》，这游戏真的太好玩了！自由度极高，剧情也很棒。有没有同好一起交流一下？你们都选择了什么路线？',
    userIds[4],
    hobbyIds[7],
    gamingGroup
  );

  const createTopic = (title: string, content: string, userId: number, hobbyId: number, groupId?: number) => {
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT INTO topics (title, content, user_id, hobby_id, group_id) VALUES (?, ?, ?, ?, ?)',
        [title, content, userId, hobbyId, groupId || null],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  await createTopic(
    '新手入门相机推荐？',
    '想开始学习摄影，预算5000左右，有没有什么好的相机推荐？主要想拍风景和人像。',
    userIds[1],
    hobbyIds[0],
    photographyGroup
  );

  await createTopic(
    '水彩画入门需要准备什么材料？',
    '想开始学习水彩画，不知道需要买什么材料。画笔、颜料、纸张有什么推荐吗？预算有限。',
    userIds[3],
    hobbyIds[1],
    paintingGroup
  );

  await createTopic(
    '大家平时都在哪里踢球？',
    '想找一些固定的踢球场地，最好是周末有人一起踢的。大家都常去哪些场地？',
    userIds[4],
    hobbyIds[4],
    footballGroup
  );

  const createEvent = (
    title: string,
    description: string,
    userId: number,
    hobbyId: number,
    location: string,
    eventDate: string,
    groupId?: number
  ) => {
    return new Promise<number>((resolve, reject) => {
      db.run(
        'INSERT INTO events (title, description, user_id, hobby_id, group_id, location, event_date, max_participants) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        [title, description, userId, hobbyId, groupId || null, location, eventDate, 20],
        function (err) {
          if (err) reject(err);
          else resolve(this.lastID);
        }
      );
    });
  };

  const nextWeek = new Date();
  nextWeek.setDate(nextWeek.getDate() + 7);

  const event1 = await createEvent(
    '周末海边摄影采风',
    '周末一起去海边拍摄日出和日落，适合摄影爱好者参加。请自带相机和三脚架。',
    userIds[0],
    hobbyIds[0],
    '青岛石老人海水浴场',
    nextWeek.toISOString().split('T')[0] + ' 05:00:00',
    photographyGroup
  );

  const event2 = await createEvent(
    '水彩画线下交流会',
    '欢迎水彩画爱好者参加，我们将一起交流绘画技巧，现场还有示范教学。',
    userIds[1],
    hobbyIds[1],
    '市图书馆三楼活动室',
    nextWeek.toISOString().split('T')[0] + ' 14:00:00',
    paintingGroup
  );

  const event3 = await createEvent(
    '周末足球友谊赛',
    '和隔壁小区球队的友谊赛，欢迎喜欢足球的朋友报名参加或到场加油。',
    userIds[2],
    hobbyIds[4],
    '城市公园足球场',
    nextWeek.toISOString().split('T')[0] + ' 15:00:00',
    footballGroup
  );

  const registerEvent = (eventId: number, userId: number) => {
    return new Promise<void>((resolve, reject) => {
      db.run(
        'INSERT INTO event_registrations (event_id, user_id) VALUES (?, ?)',
        [eventId, userId],
        (err) => {
          if (err) reject(err);
          else resolve();
        }
      );
    });
  };

  await registerEvent(event1, userIds[0]);
  await registerEvent(event1, userIds[1]);
  await registerEvent(event2, userIds[1]);
  await registerEvent(event2, userIds[3]);
  await registerEvent(event3, userIds[2]);
  await registerEvent(event3, userIds[0]);
  await registerEvent(event3, userIds[4]);

  console.log('测试数据初始化完成！');
};

export default db;
