import express, { Application } from 'express';
import path from 'path';
import fs from 'fs';
import { initDatabase, seedTestData } from './database';
import usersRouter from './routes/users';
import hobbiesRouter from './routes/hobbies';
import groupsRouter from './routes/groups';
import postsRouter from './routes/posts';
import topicsRouter from './routes/topics';
import eventsRouter from './routes/events';

const app: Application = express();
const PORT = process.env.PORT || 3001;

app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept, Authorization');
  
  if (req.method === 'OPTIONS') {
    res.sendStatus(200);
  } else {
    next();
  }
});

app.get('/api/health', (req, res) => {
  res.json({ success: true, message: 'API服务正常运行' });
});

app.use('/api/users', usersRouter);
app.use('/api/hobbies', hobbiesRouter);
app.use('/api/groups', groupsRouter);
app.use('/api/posts', postsRouter);
app.use('/api/topics', topicsRouter);
app.use('/api/events', eventsRouter);

app.use((err: any, req: express.Request, res: express.Response, next: express.NextFunction) => {
  console.error('Error:', err);
  res.status(500).json({ success: false, message: '服务器内部错误' });
});

const startServer = async () => {
  try {
    const dataDir = path.resolve(__dirname, '../../data');
    if (!fs.existsSync(dataDir)) {
      fs.mkdirSync(dataDir, { recursive: true });
    }

    await initDatabase();
    console.log('数据库初始化完成');

    await seedTestData();
    console.log('测试数据已加载');

    app.listen(PORT, () => {
      console.log(`服务器运行在 http://localhost:${PORT}`);
    });
  } catch (error) {
    console.error('启动服务器失败:', error);
    process.exit(1);
  }
};

startServer();

export default app;
