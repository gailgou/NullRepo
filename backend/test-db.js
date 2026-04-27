require('dotenv').config();
const mysql = require('mysql2/promise');

console.log('Testing database connection...');
console.log('DB_HOST:', process.env.DB_HOST);
console.log('DB_PORT:', process.env.DB_PORT);
console.log('DB_USER:', process.env.DB_USER);
console.log('DB_NAME:', process.env.DB_NAME);

async function testConnection() {
  try {
    const connection = await mysql.createConnection({
      host: process.env.DB_HOST || 'localhost',
      port: process.env.DB_PORT || 3306,
      user: process.env.DB_USER || 'root',
      password: process.env.DB_PASSWORD || '',
      database: process.env.DB_NAME || 'merchant_platform'
    });
    
    console.log('✅ Database connection successful!');
    
    const [rows] = await connection.execute('SELECT 1 + 1 AS result');
    console.log('✅ Test query result:', rows[0].result);
    
    await connection.end();
    console.log('✅ Connection closed successfully!');
  } catch (error) {
    console.error('❌ Database connection error:', error.message);
    console.error('Error code:', error.code);
    console.error('Error errno:', error.errno);
    
    if (error.code === 'ER_BAD_DB_ERROR') {
      console.log('\n💡 The database does not exist. Please create it first.');
      console.log('💡 Run: mysql -u root -p < ../database/schema.sql');
    }
  }
}

testConnection();
