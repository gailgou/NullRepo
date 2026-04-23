class GomokuGame {
  constructor() {
    this.boardSize = 50;
    this.cellSize = 12;
    this.padding = 15;
    
    this.board = [];
    this.currentPlayer = 'white';
    this.gameMode = 'pvp';
    this.gameOver = false;
    this.moveCount = 0;
    this.winningCells = [];
    
    this.canvas = document.getElementById('board-canvas');
    this.ctx = this.canvas.getContext('2d');
    this.currentPlayerEl = document.getElementById('current-player');
    this.moveCountEl = document.getElementById('move-count');
    this.gameResultEl = document.getElementById('game-result');
    this.restartBtn = document.getElementById('restart-btn');
    this.pvpBtn = document.getElementById('pvp-btn');
    this.pveBtn = document.getElementById('pve-btn');
    
    this.initGame();
    this.bindEvents();
  }
  
  initGame() {
    this.initBoard();
    this.initCanvas();
    this.resetGameState();
    this.render();
  }
  
  initBoard() {
    this.board = [];
    for (let i = 0; i < this.boardSize; i++) {
      this.board[i] = [];
      for (let j = 0; j < this.boardSize; j++) {
        this.board[i][j] = null;
      }
    }
  }
  
  initCanvas() {
    const canvasSize = (this.boardSize - 1) * this.cellSize + this.padding * 2;
    this.canvas.width = canvasSize;
    this.canvas.height = canvasSize;
  }
  
  resetGameState() {
    this.currentPlayer = 'white';
    this.gameOver = false;
    this.moveCount = 0;
    this.winningCells = [];
    this.gameResultEl.classList.add('hidden');
    this.updateUI();
  }
  
  bindEvents() {
    this.canvas.addEventListener('click', (e) => this.handleClick(e));
    
    this.restartBtn.addEventListener('click', () => this.restart());
    
    this.pvpBtn.addEventListener('click', () => {
      this.setGameMode('pvp');
    });
    
    this.pveBtn.addEventListener('click', () => {
      this.setGameMode('pve');
    });
  }
  
  setGameMode(mode) {
    if (this.gameMode === mode) return;
    
    this.gameMode = mode;
    this.pvpBtn.classList.toggle('active', mode === 'pvp');
    this.pveBtn.classList.toggle('active', mode === 'pve');
    this.restart();
  }
  
  handleClick(e) {
    if (this.gameOver) return;
    if (this.gameMode === 'pve' && this.currentPlayer === 'black') return;
    
    const rect = this.canvas.getBoundingClientRect();
    const scaleX = this.canvas.width / rect.width;
    const scaleY = this.canvas.height / rect.height;
    
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;
    
    const col = Math.round((x - this.padding) / this.cellSize);
    const row = Math.round((y - this.padding) / this.cellSize);
    
    if (col >= 0 && col < this.boardSize && row >= 0 && row < this.boardSize) {
      const intersectionX = this.padding + col * this.cellSize;
      const intersectionY = this.padding + row * this.cellSize;
      
      const tolerance = this.cellSize * 0.4;
      if (Math.abs(x - intersectionX) <= tolerance && Math.abs(y - intersectionY) <= tolerance) {
        this.makeMove(row, col);
      }
    }
  }
  
  makeMove(row, col) {
    if (this.board[row][col] !== null) return;
    if (this.gameOver) return;
    
    this.board[row][col] = this.currentPlayer;
    this.moveCount++;
    this.updateUI();
    
    if (this.checkWin(row, col)) {
      this.gameOver = true;
      this.showResult();
      this.render();
      return;
    }
    
    if (this.checkDraw()) {
      this.gameOver = true;
      this.showDraw();
      this.render();
      return;
    }
    
    this.currentPlayer = this.currentPlayer === 'white' ? 'black' : 'white';
    this.updateUI();
    this.render();
    
    if (this.gameMode === 'pve' && this.currentPlayer === 'black' && !this.gameOver) {
      setTimeout(() => this.aiMove(), 500);
    }
  }
  
  checkWin(row, col) {
    const player = this.board[row][col];
    const directions = [
      [0, 1],
      [1, 0],
      [1, 1],
      [1, -1]
    ];
    
    for (const [dx, dy] of directions) {
      const cells = [[row, col]];
      let count = 1;
      
      for (let i = 1; i < 5; i++) {
        const newRow = row + dx * i;
        const newCol = col + dy * i;
        if (this.isValidPos(newRow, newCol) && this.board[newRow][newCol] === player) {
          count++;
          cells.push([newRow, newCol]);
        } else {
          break;
        }
      }
      
      for (let i = 1; i < 5; i++) {
        const newRow = row - dx * i;
        const newCol = col - dy * i;
        if (this.isValidPos(newRow, newCol) && this.board[newRow][newCol] === player) {
          count++;
          cells.push([newRow, newCol]);
        } else {
          break;
        }
      }
      
      if (count >= 5) {
        this.winningCells = cells;
        return true;
      }
    }
    
    return false;
  }
  
  checkDraw() {
    for (let i = 0; i < this.boardSize; i++) {
      for (let j = 0; j < this.boardSize; j++) {
        if (this.board[i][j] === null) {
          return false;
        }
      }
    }
    return true;
  }
  
  isValidPos(row, col) {
    return row >= 0 && row < this.boardSize && col >= 0 && col < this.boardSize;
  }
  
  aiMove() {
    if (this.gameOver) return;
    
    let bestScore = -Infinity;
    let bestMove = null;
    
    for (let i = 0; i < this.boardSize; i++) {
      for (let j = 0; j < this.boardSize; j++) {
        if (this.board[i][j] === null) {
          if (this.hasNeighbor(i, j)) {
            const score = this.evaluatePosition(i, j);
            if (score > bestScore) {
              bestScore = score;
              bestMove = [i, j];
            }
          }
        }
      }
    }
    
    if (bestMove === null) {
      const center = Math.floor(this.boardSize / 2);
      bestMove = [center, center];
    }
    
    this.makeMove(bestMove[0], bestMove[1]);
  }
  
  hasNeighbor(row, col) {
    for (let i = -2; i <= 2; i++) {
      for (let j = -2; j <= 2; j++) {
        if (i === 0 && j === 0) continue;
        const newRow = row + i;
        const newCol = col + j;
        if (this.isValidPos(newRow, newCol) && this.board[newRow][newCol] !== null) {
          return true;
        }
      }
    }
    return false;
  }
  
  evaluatePosition(row, col) {
    let aiScore = 0;
    let playerScore = 0;
    
    this.board[row][col] = 'black';
    aiScore = this.evaluatePoint(row, col, 'black');
    this.board[row][col] = null;
    
    this.board[row][col] = 'white';
    playerScore = this.evaluatePoint(row, col, 'white');
    this.board[row][col] = null;
    
    return Math.max(aiScore, playerScore * 1.1);
  }
  
  evaluatePoint(row, col, player) {
    let score = 0;
    const directions = [
      [0, 1],
      [1, 0],
      [1, 1],
      [1, -1]
    ];
    
    for (const [dx, dy] of directions) {
      const lineScore = this.evaluateLine(row, col, dx, dy, player);
      score += lineScore;
    }
    
    return score;
  }
  
  evaluateLine(row, col, dx, dy, player) {
    let count = 1;
    let openEnds = 0;
    
    let i = 1;
    while (true) {
      const newRow = row + dx * i;
      const newCol = col + dy * i;
      if (!this.isValidPos(newRow, newCol)) {
        break;
      }
      if (this.board[newRow][newCol] === player) {
        count++;
      } else if (this.board[newRow][newCol] === null) {
        openEnds++;
        break;
      } else {
        break;
      }
      i++;
    }
    
    i = 1;
    while (true) {
      const newRow = row - dx * i;
      const newCol = col - dy * i;
      if (!this.isValidPos(newRow, newCol)) {
        break;
      }
      if (this.board[newRow][newCol] === player) {
        count++;
      } else if (this.board[newRow][newCol] === null) {
        openEnds++;
        break;
      } else {
        break;
      }
      i++;
    }
    
    return this.getLineScore(count, openEnds);
  }
  
  getLineScore(count, openEnds) {
    if (count >= 5) return 100000;
    if (count === 4) {
      if (openEnds === 2) return 10000;
      if (openEnds === 1) return 1000;
    }
    if (count === 3) {
      if (openEnds === 2) return 1000;
      if (openEnds === 1) return 100;
    }
    if (count === 2) {
      if (openEnds === 2) return 100;
      if (openEnds === 1) return 10;
    }
    if (count === 1) {
      if (openEnds === 2) return 10;
      if (openEnds === 1) return 1;
    }
    return 0;
  }
  
  showResult() {
    const winner = this.currentPlayer === 'white' ? '白子' : '黑子';
    this.gameResultEl.textContent = `游戏结束！${winner}获胜！已落子 ${this.moveCount} 颗`;
    this.gameResultEl.classList.remove('hidden');
  }
  
  showDraw() {
    this.gameResultEl.textContent = `游戏结束！平局！已落子 ${this.moveCount} 颗`;
    this.gameResultEl.classList.remove('hidden');
  }
  
  updateUI() {
    const playerText = this.currentPlayer === 'white' ? '白子' : '黑子';
    this.currentPlayerEl.textContent = `当前玩家: ${playerText}`;
    this.moveCountEl.textContent = `已落子: ${this.moveCount}`;
  }
  
  restart() {
    this.initBoard();
    this.resetGameState();
    this.render();
  }
  
  render() {
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    
    this.drawBoard();
    this.drawPieces();
    this.drawWinningLine();
  }
  
  drawBoard() {
    const ctx = this.ctx;
    ctx.strokeStyle = '#8b4513';
    ctx.lineWidth = 0.5;
    
    for (let i = 0; i < this.boardSize; i++) {
      const pos = this.padding + i * this.cellSize;
      
      ctx.beginPath();
      ctx.moveTo(pos, this.padding);
      ctx.lineTo(pos, this.padding + (this.boardSize - 1) * this.cellSize);
      ctx.stroke();
      
      ctx.beginPath();
      ctx.moveTo(this.padding, pos);
      ctx.lineTo(this.padding + (this.boardSize - 1) * this.cellSize, pos);
      ctx.stroke();
    }
  }
  
  drawPieces() {
    for (let i = 0; i < this.boardSize; i++) {
      for (let j = 0; j < this.boardSize; j++) {
        if (this.board[i][j] !== null) {
          this.drawPiece(i, j, this.board[i][j]);
        }
      }
    }
  }
  
  drawPiece(row, col, player) {
    const ctx = this.ctx;
    const x = this.padding + col * this.cellSize;
    const y = this.padding + row * this.cellSize;
    const radius = this.cellSize / 2 - 1;
    
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    
    if (player === 'white') {
      ctx.fillStyle = '#ffffff';
      ctx.strokeStyle = '#888888';
    } else {
      ctx.fillStyle = '#000000';
      ctx.strokeStyle = '#333333';
    }
    
    ctx.fill();
    ctx.lineWidth = 1;
    ctx.stroke();
  }
  
  drawWinningLine() {
    if (this.winningCells.length === 0) return;
    
    const ctx = this.ctx;
    ctx.strokeStyle = '#ff0000';
    ctx.lineWidth = 2;
    
    for (const [row, col] of this.winningCells) {
      const x = this.padding + col * this.cellSize;
      const y = this.padding + row * this.cellSize;
      const radius = this.cellSize / 2 + 2;
      
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
}

window.addEventListener('DOMContentLoaded', () => {
  new GomokuGame();
});
