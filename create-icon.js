const fs = require('fs');
const { createCanvas } = require('canvas');

// 创建16x16像素的番茄图标
function createTomatoIcon() {
  const canvas = createCanvas(16, 16);
  const ctx = canvas.getContext('2d');
  
  // 背景透明
  ctx.clearRect(0, 0, 16, 16);
  
  // 绘制番茄主体（红色圆形）
  ctx.fillStyle = '#ff4757';
  ctx.beginPath();
  ctx.arc(8, 9, 6, 0, Math.PI * 2);
  ctx.fill();
  
  // 绘制番茄顶部（绿色）
  ctx.fillStyle = '#2ed573';
  ctx.fillRect(6, 2, 4, 3);
  ctx.fillRect(5, 3, 2, 2);
  ctx.fillRect(9, 3, 2, 2);
  
  // 添加高光效果
  ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
  ctx.beginPath();
  ctx.arc(6, 7, 2, 0, Math.PI * 2);
  ctx.fill();
  
  return canvas;
}

// 创建图标
const canvas = createTomatoIcon();
const buffer = canvas.toBuffer('image/png');

// 保存为icon.png
fs.writeFileSync('./icon.png', buffer);
console.log('托盘图标创建成功: icon.png');

// 同时创建一个16x16的简单图标（备选）
const simpleCanvas = createCanvas(16, 16);
const simpleCtx = simpleCanvas.getContext('2d');
simpleCtx.fillStyle = '#ff4757';
simpleCtx.fillRect(0, 0, 16, 16);
simpleCtx.fillStyle = '#ffffff';
simpleCtx.font = 'bold 10px Arial';
simpleCtx.textAlign = 'center';
simpleCtx.textBaseline = 'middle';
simpleCtx.fillText('🍅', 8, 8);

const simpleBuffer = simpleCanvas.toBuffer('image/png');
fs.writeFileSync('./icon-simple.png', simpleBuffer);
console.log('备选图标创建成功: icon-simple.png');
