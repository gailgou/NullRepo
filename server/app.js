const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const mongoose = require('mongoose');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

mongoose.connect(process.env.MONGODB_URI, {
  useNewUrlParser: true,
  useUnifiedTopology: true,
});

const db = mongoose.connection;
db.on('error', console.error.bind(console, 'MongoDB连接错误:'));
db.once('open', () => {
  console.log('MongoDB连接成功');
});

app.get('/', (req, res) => {
  res.json({ message: '公益志愿平台API服务' });
});

app.use('/api/users', require('./routes/users'));
app.use('/api/organizations', require('./routes/organizations'));
app.use('/api/activities', require('./routes/activities'));
app.use('/api/donations', require('./routes/donations'));
app.use('/api/needs', require('./routes/needs'));
app.use('/api/announcements', require('./routes/announcements'));

app.listen(PORT, () => {
  console.log(`服务器运行在端口 ${PORT}`);
});
