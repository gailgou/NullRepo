const express = require('express');
const session = require('express-session');
const bodyParser = require('body-parser');
const bcrypt = require('bcryptjs');
const path = require('path');
const { runQuery, getQuery, allQuery } = require('./database');

const app = express();
const PORT = 3000;

app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

app.use(session({
  secret: 'ecommerce-secret-key-2024',
  resave: false,
  saveUninitialized: false,
  cookie: { maxAge: 24 * 60 * 60 * 1000 }
}));

app.use(express.static(path.join(__dirname, 'public')));

function isAuthenticated(req, res, next) {
  if (req.session && req.session.userId) {
    return next();
  }
  res.status(401).json({ error: '请先登录' });
}

function isAdmin(req, res, next) {
  if (req.session && req.session.isAdmin) {
    return next();
  }
  res.status(403).json({ error: '需要管理员权限' });
}

app.post('/api/register', async (req, res) => {
  const { username, password } = req.body;
  
  if (!username || !password) {
    return res.status(400).json({ error: '用户名和密码不能为空' });
  }

  try {
    const hashedPassword = bcrypt.hashSync(password, 10);
    await runQuery(`
      INSERT INTO users (username, password, balance, is_admin)
      VALUES (?, ?, 0, 0)
    `, [username, hashedPassword]);

    res.json({ success: true, message: '注册成功' });
  } catch (error) {
    if (error.message.includes('UNIQUE constraint')) {
      res.status(400).json({ error: '用户名已存在' });
    } else {
      res.status(500).json({ error: '注册失败' });
    }
  }
});

app.post('/api/login', async (req, res) => {
  const { username, password } = req.body;
  
  if (!username || !password) {
    return res.status(400).json({ error: '用户名和密码不能为空' });
  }

  try {
    const user = await getQuery('SELECT * FROM users WHERE username = ?', [username]);
    
    if (!user || !bcrypt.compareSync(password, user.password)) {
      return res.status(401).json({ error: '用户名或密码错误' });
    }

    req.session.userId = user.id;
    req.session.username = user.username;
    req.session.isAdmin = user.is_admin === 1;

    res.json({
      success: true,
      user: {
        id: user.id,
        username: user.username,
        balance: user.balance,
        is_admin: user.is_admin === 1
      }
    });
  } catch (error) {
    res.status(500).json({ error: '登录失败' });
  }
});

app.post('/api/logout', (req, res) => {
  req.session.destroy();
  res.json({ success: true });
});

app.get('/api/user', isAuthenticated, async (req, res) => {
  try {
    const user = await getQuery('SELECT id, username, balance, is_admin FROM users WHERE id = ?', [req.session.userId]);
    if (user) {
      res.json({
        ...user,
        is_admin: user.is_admin === 1
      });
    } else {
      res.status(404).json({ error: '用户不存在' });
    }
  } catch (error) {
    res.status(500).json({ error: '获取用户信息失败' });
  }
});

app.post('/api/recharge', isAuthenticated, async (req, res) => {
  const { amount } = req.body;
  
  if (!amount || amount <= 0) {
    return res.status(400).json({ error: '充值金额必须大于0' });
  }

  try {
    await runQuery('UPDATE users SET balance = balance + ? WHERE id = ?', [amount, req.session.userId]);
    const user = await getQuery('SELECT balance FROM users WHERE id = ?', [req.session.userId]);
    res.json({ success: true, new_balance: user.balance });
  } catch (error) {
    res.status(500).json({ error: '充值失败' });
  }
});

app.get('/api/products', async (req, res) => {
  try {
    const products = await allQuery('SELECT * FROM products ORDER BY created_at DESC');
    res.json(products);
  } catch (error) {
    res.status(500).json({ error: '获取商品列表失败' });
  }
});

app.get('/api/products/:id', async (req, res) => {
  try {
    const product = await getQuery('SELECT * FROM products WHERE id = ?', [req.params.id]);
    if (product) {
      res.json(product);
    } else {
      res.status(404).json({ error: '商品不存在' });
    }
  } catch (error) {
    res.status(500).json({ error: '获取商品详情失败' });
  }
});

app.post('/api/products', isAdmin, async (req, res) => {
  const { name, image, stock, price, description } = req.body;
  
  if (!name || !price || price <= 0) {
    return res.status(400).json({ error: '商品名称和有效价格是必填项' });
  }

  try {
    const result = await runQuery(`
      INSERT INTO products (name, image, stock, price, description)
      VALUES (?, ?, ?, ?, ?)
    `, [name, image || '', stock || 0, price, description || '']);

    res.json({ success: true, product_id: result.lastID });
  } catch (error) {
    res.status(500).json({ error: '添加商品失败' });
  }
});

app.put('/api/products/:id', isAdmin, async (req, res) => {
  const { name, image, stock, price, description } = req.body;
  const productId = req.params.id;

  try {
    const existingProduct = await getQuery('SELECT * FROM products WHERE id = ?', [productId]);
    if (!existingProduct) {
      return res.status(404).json({ error: '商品不存在' });
    }

    await runQuery(`
      UPDATE products 
      SET name = ?, image = ?, stock = ?, price = ?, description = ?
      WHERE id = ?
    `, [
      name || existingProduct.name,
      image !== undefined ? image : existingProduct.image,
      stock !== undefined ? stock : existingProduct.stock,
      price !== undefined ? price : existingProduct.price,
      description !== undefined ? description : existingProduct.description,
      productId
    ]);

    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: '更新商品失败' });
  }
});

app.delete('/api/products/:id', isAdmin, async (req, res) => {
  const productId = req.params.id;
  
  try {
    const result = await runQuery('DELETE FROM products WHERE id = ?', [productId]);
    if (result.changes === 0) {
      return res.status(404).json({ error: '商品不存在' });
    }
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: '删除商品失败' });
  }
});

app.get('/api/orders', isAuthenticated, async (req, res) => {
  try {
    const orders = await allQuery(`
      SELECT o.*, p.name as product_name, p.image as product_image
      FROM orders o
      JOIN products p ON o.product_id = p.id
      WHERE o.user_id = ?
      ORDER BY o.created_at DESC
    `, [req.session.userId]);

    res.json(orders);
  } catch (error) {
    res.status(500).json({ error: '获取订单列表失败' });
  }
});

app.post('/api/purchase', isAuthenticated, async (req, res) => {
  const { product_id, quantity } = req.body;
  
  if (!product_id || !quantity || quantity <= 0) {
    return res.status(400).json({ error: '商品ID和数量是必填项' });
  }

  try {
    const product = await getQuery('SELECT * FROM products WHERE id = ?', [product_id]);
    if (!product) {
      return res.status(404).json({ error: '商品不存在' });
    }

    if (product.stock < quantity) {
      return res.status(400).json({ error: '库存不足' });
    }

    const totalPrice = product.price * quantity;
    const user = await getQuery('SELECT * FROM users WHERE id = ?', [req.session.userId]);

    if (user.balance < totalPrice) {
      return res.status(400).json({ 
        error: '余额不足',
        required: totalPrice,
        current: user.balance
      });
    }

    await runQuery('BEGIN TRANSACTION');

    try {
      await runQuery('UPDATE users SET balance = balance - ? WHERE id = ?', [totalPrice, req.session.userId]);
      await runQuery('UPDATE products SET stock = stock - ? WHERE id = ?', [quantity, product_id]);
      const result = await runQuery(`
        INSERT INTO orders (user_id, product_id, quantity, total_price, status)
        VALUES (?, ?, ?, ?, 'paid')
      `, [req.session.userId, product_id, quantity, totalPrice]);

      await runQuery('COMMIT');

      const updatedUser = await getQuery('SELECT balance FROM users WHERE id = ?', [req.session.userId]);
      res.json({ 
        success: true, 
        order_id: result.lastID,
        new_balance: updatedUser.balance
      });
    } catch (error) {
      await runQuery('ROLLBACK');
      throw error;
    }
  } catch (error) {
    res.status(500).json({ error: '购买失败' });
  }
});

app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.listen(PORT, () => {
  console.log(`电商网站服务器运行在 http://localhost:${PORT}`);
  console.log('默认管理员账号: admin / admin123');
});
