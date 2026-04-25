class MosaicTool {
  constructor() {
    this.initElements();
    this.initState();
    this.initWorkingCanvas();
    this.initEventListeners();
    this.initCanvas();
  }

  initElements() {
    // 按钮
    this.btnOpen = document.getElementById('btnOpen');
    this.btnSave = document.getElementById('btnSave');
    this.btnUndo = document.getElementById('btnUndo');
    this.btnRedo = document.getElementById('btnRedo');
    this.btnOpenFromPlaceholder = document.getElementById('btnOpenFromPlaceholder');
    this.btnBlurAll = document.getElementById('btnBlurAll');
    this.btnReset = document.getElementById('btnReset');

    // 模式按钮
    this.modePixel = document.getElementById('modePixel');
    this.modeBlur = document.getElementById('modeBlur');
    this.modeBlack = document.getElementById('modeBlack');
    this.modeEraser = document.getElementById('modeEraser');

    // 绘制模式
    this.drawFree = document.getElementById('drawFree');
    this.drawRect = document.getElementById('drawRect');

    // 画布
    this.mainCanvas = document.getElementById('mainCanvas');
    this.overlayCanvas = document.getElementById('overlayCanvas');
    this.mainCtx = this.mainCanvas.getContext('2d', { willReadFrequently: true });
    this.overlayCtx = this.overlayCanvas.getContext('2d');
    this.canvasContainer = document.getElementById('canvasContainer');
    this.placeholder = document.getElementById('placeholder');

    // 控制面板
    this.brushSize = document.getElementById('brushSize');
    this.brushSizeValue = document.getElementById('brushSizeValue');
    this.mosaicIntensity = document.getElementById('mosaicIntensity');
    this.intensityValue = document.getElementById('intensityValue');
    this.qualityRange = document.getElementById('qualityRange');
    this.qualityValue = document.getElementById('qualityValue');
    this.blockColor = document.getElementById('blockColor');
    this.blockColorValue = document.getElementById('blockColorValue');
    this.intensityControl = document.getElementById('intensityControl');

    // 状态栏
    this.statusText = document.getElementById('statusText');
    this.imageInfo = document.getElementById('imageInfo');
  }

  initState() {
    this.currentMode = 'pixel';
    this.drawMode = 'free';
    this.brushSizeVal = 20;
    this.mosaicIntensityVal = 10;
    this.qualityVal = 90;
    this.blockColorVal = '#000000';

    this.isDrawing = false;
    this.startX = 0;
    this.startY = 0;
    this.lastX = 0;
    this.lastY = 0;

    this.originalImage = null;
    this.originalWorkingImageData = null;
    this.imageWidth = 0;
    this.imageHeight = 0;
    this.displayWidth = 0;
    this.displayHeight = 0;
    this.scale = 1;
    this.imageLoaded = false;
    this.imagePath = null;
    this.imageFileName = null;

    this.historyStack = [];
    this.historyIndex = -1;
    this.maxHistory = 30;

    this.tempRect = null;

    this.drawingImageData = null;
    this.drawingDirtyMinX = Infinity;
    this.drawingDirtyMaxX = -Infinity;
    this.drawingDirtyMinY = Infinity;
    this.drawingDirtyMaxY = -Infinity;
    this.drawingPendingSync = false;
  }

  initWorkingCanvas() {
    this.workingCanvas = document.createElement('canvas');
    this.workingCtx = this.workingCanvas.getContext('2d', { willReadFrequently: true });
  }

  initCanvas() {
    this.resizeCanvas(800, 600);
    this.hideCanvas();
  }

  initEventListeners() {
    // 打开图片
    this.btnOpen.addEventListener('click', () => this.openImage());
    this.btnOpenFromPlaceholder.addEventListener('click', () => this.openImage());

    // 保存图片
    this.btnSave.addEventListener('click', () => this.saveImage());

    // 撤销重做
    this.btnUndo.addEventListener('click', () => this.undo());
    this.btnRedo.addEventListener('click', () => this.redo());

    // 模式切换
    this.modePixel.addEventListener('click', () => this.setMode('pixel'));
    this.modeBlur.addEventListener('click', () => this.setMode('blur'));
    this.modeBlack.addEventListener('click', () => this.setMode('black'));
    this.modeEraser.addEventListener('click', () => this.setMode('eraser'));

    // 绘制模式
    this.drawFree.addEventListener('click', () => this.setDrawMode('free'));
    this.drawRect.addEventListener('click', () => this.setDrawMode('rect'));

    // 画笔设置
    this.brushSize.addEventListener('input', (e) => {
      this.brushSizeVal = parseInt(e.target.value);
      this.brushSizeValue.textContent = this.brushSizeVal;
    });

    this.mosaicIntensity.addEventListener('input', (e) => {
      this.mosaicIntensityVal = parseInt(e.target.value);
      this.intensityValue.textContent = this.mosaicIntensityVal;
    });

    this.qualityRange.addEventListener('input', (e) => {
      this.qualityVal = parseInt(e.target.value);
      this.qualityValue.textContent = this.qualityVal + '%';
    });

    this.blockColor.addEventListener('input', (e) => {
      this.blockColorVal = e.target.value;
      this.blockColorValue.textContent = this.blockColorVal;
    });

    // 快速操作
    this.btnBlurAll.addEventListener('click', () => this.blurAll());
    this.btnReset.addEventListener('click', () => this.resetToOriginal());

    // 画布鼠标事件
    this.overlayCanvas.addEventListener('mousedown', (e) => this.handleMouseDown(e));
    this.overlayCanvas.addEventListener('mousemove', (e) => this.handleMouseMove(e));
    this.overlayCanvas.addEventListener('mouseup', (e) => this.handleMouseUp(e));
    this.overlayCanvas.addEventListener('mouseleave', (e) => this.handleMouseUp(e));

    // 拖放
    this.canvasContainer.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.stopPropagation();
    });

    this.canvasContainer.addEventListener('drop', (e) => {
      e.preventDefault();
      e.stopPropagation();
      this.handleFileDrop(e);
    });

    // 键盘快捷键
    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey || e.metaKey) {
        if (e.key === 'z') {
          if (e.shiftKey) {
            this.redo();
          } else {
            this.undo();
          }
          e.preventDefault();
        } else if (e.key === 's') {
          this.saveImage();
          e.preventDefault();
        } else if (e.key === 'o') {
          this.openImage();
          e.preventDefault();
        }
      }
    });
  }

  toWorkingX(displayX) {
    return displayX / this.scale;
  }

  toWorkingY(displayY) {
    return displayY / this.scale;
  }

  toWorkingSize(displaySize) {
    return displaySize / this.scale;
  }

  syncWorkingToDisplay() {
    this.mainCtx.clearRect(0, 0, this.mainCanvas.width, this.mainCanvas.height);
    this.mainCtx.imageSmoothingEnabled = true;
    this.mainCtx.imageSmoothingQuality = 'high';
    this.mainCtx.drawImage(
      this.workingCanvas,
      0, 0,
      this.mainCanvas.width,
      this.mainCanvas.height
    );
  }

  setMode(mode) {
    this.currentMode = mode;
    document.querySelectorAll('.mode-btn').forEach(btn => btn.classList.remove('active'));
    const modeMap = {
      'pixel': this.modePixel,
      'blur': this.modeBlur,
      'black': this.modeBlack,
      'eraser': this.modeEraser
    };
    if (modeMap[mode]) {
      modeMap[mode].classList.add('active');
    }

    if (mode === 'eraser') {
      this.intensityControl.style.opacity = '0.5';
    } else {
      this.intensityControl.style.opacity = '1';
    }

    this.updateStatus(`当前模式: ${this.getModeName(mode)}`);
  }

  getModeName(mode) {
    const names = {
      'pixel': '像素马赛克',
      'blur': '模糊虚化',
      'black': '涂黑遮挡',
      'eraser': '擦除笔'
    };
    return names[mode] || mode;
  }

  setDrawMode(mode) {
    this.drawMode = mode;
    document.querySelectorAll('.draw-btn').forEach(btn => btn.classList.remove('active'));
    const drawMap = {
      'free': this.drawFree,
      'rect': this.drawRect
    };
    if (drawMap[mode]) {
      drawMap[mode].classList.add('active');
    }
    this.updateStatus(`绘制方式: ${mode === 'free' ? '手绘选区' : '矩形框选'}`);
  }

  async openImage() {
    try {
      const result = await window.electronAPI.openImageDialog();
      if (!result.canceled && result.filePaths.length > 0) {
        await this.loadImageFromPath(result.filePaths[0]);
      }
    } catch (error) {
      this.showToast('打开图片失败: ' + error.message);
    }
  }

  async handleFileDrop(e) {
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const file = e.dataTransfer.files[0];
      if (file.type.startsWith('image/')) {
        await this.loadImageFromFile(file);
      } else {
        this.showToast('请拖放图片文件');
      }
    }
  }

  async loadImageFromPath(filePath) {
    try {
      this.updateStatus('正在加载图片...');
      const result = await window.electronAPI.readFile(filePath);
      if (result.success) {
        const mimeType = this.getMimeTypeFromPath(filePath);
        const dataUrl = `data:${mimeType};base64,${result.data}`;
        await this.loadImageFromDataUrl(dataUrl, filePath);
      } else {
        throw new Error(result.error);
      }
    } catch (error) {
      this.showToast('加载图片失败: ' + error.message);
    }
  }

  async loadImageFromFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        this.loadImageFromDataUrl(e.target.result, file.name)
          .then(resolve)
          .catch(reject);
      };
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  }

  async loadImageFromDataUrl(dataUrl, pathOrName) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => {
        try {
          this.originalImage = img;
          this.imageWidth = img.width;
          this.imageHeight = img.height;

          if (typeof pathOrName === 'string' && pathOrName.includes('/')) {
            this.imagePath = pathOrName;
            this.imageFileName = pathOrName.split('/').pop();
          } else {
            this.imageFileName = pathOrName || 'untitled.png';
          }

          this.workingCanvas.width = this.imageWidth;
          this.workingCanvas.height = this.imageHeight;

          this.workingCtx.drawImage(img, 0, 0);

          this.originalWorkingImageData = this.workingCtx.getImageData(
            0, 0,
            this.imageWidth,
            this.imageHeight
          );

          this.setupCanvas();
          this.syncWorkingToDisplay();
          this.imageLoaded = true;

          this.historyStack = [];
          this.historyIndex = -1;
          this.saveToHistory();

          this.enableButtons();
          this.updateImageInfo();
          this.showCanvas();
          this.updateStatus('图片加载成功，开始编辑');
          this.showToast('图片加载成功');
          resolve();
        } catch (error) {
          reject(error);
        }
      };
      img.onerror = () => reject(new Error('图片加载失败'));
      img.src = dataUrl;
    });
  }

  getMimeTypeFromPath(filePath) {
    const ext = filePath.toLowerCase().split('.').pop();
    const mimeTypes = {
      'jpg': 'image/jpeg',
      'jpeg': 'image/jpeg',
      'png': 'image/png',
      'gif': 'image/gif',
      'bmp': 'image/bmp',
      'webp': 'image/webp',
      'tiff': 'image/tiff',
      'tif': 'image/tiff'
    };
    return mimeTypes[ext] || 'image/png';
  }

  setupCanvas() {
    const containerRect = this.canvasContainer.getBoundingClientRect();
    const containerWidth = containerRect.width || 800;
    const containerHeight = containerRect.height || 600;

    const scaleX = (containerWidth - 40) / this.imageWidth;
    const scaleY = (containerHeight - 40) / this.imageHeight;
    this.scale = Math.min(scaleX, scaleY, 1);

    this.displayWidth = Math.floor(this.imageWidth * this.scale);
    this.displayHeight = Math.floor(this.imageHeight * this.scale);

    this.resizeCanvas(this.displayWidth, this.displayHeight);
  }

  resizeCanvas(width, height) {
    this.mainCanvas.width = width;
    this.mainCanvas.height = height;
    this.overlayCanvas.width = width;
    this.overlayCanvas.height = height;

    this.mainCanvas.style.width = width + 'px';
    this.mainCanvas.style.height = height + 'px';
    this.overlayCanvas.style.width = width + 'px';
    this.overlayCanvas.style.height = height + 'px';

    this.canvasContainer.style.width = width + 'px';
    this.canvasContainer.style.height = height + 'px';
  }

  showCanvas() {
    this.placeholder.classList.add('hidden');
    this.mainCanvas.style.display = 'block';
    this.overlayCanvas.style.display = 'block';
    this.canvasContainer.classList.add('has-image');
  }

  hideCanvas() {
    this.placeholder.classList.remove('hidden');
    this.mainCanvas.style.display = 'none';
    this.overlayCanvas.style.display = 'none';
    this.canvasContainer.classList.remove('has-image');
  }

  enableButtons() {
    this.btnSave.disabled = false;
    this.btnBlurAll.disabled = false;
    this.btnReset.disabled = false;
  }

  updateImageInfo() {
    this.imageInfo.textContent = `${this.imageFileName} - ${this.imageWidth} x ${this.imageHeight} 像素`;
  }

  updateStatus(text) {
    this.statusText.textContent = text;
  }

  showToast(message) {
    let toast = document.querySelector('.toast');
    if (!toast) {
      toast = document.createElement('div');
      toast.className = 'toast';
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 2000);
  }

  getCanvasPosition(e) {
    const rect = this.overlayCanvas.getBoundingClientRect();
    return {
      x: e.clientX - rect.left,
      y: e.clientY - rect.top
    };
  }

  handleMouseDown(e) {
    if (!this.imageLoaded) return;

    const pos = this.getCanvasPosition(e);
    this.isDrawing = true;
    this.startX = pos.x;
    this.startY = pos.y;
    this.lastX = pos.x;
    this.lastY = pos.y;

    if (this.drawMode === 'free') {
      this.beginDrawing();
      this.applyEffectAt(pos.x, pos.y);
    } else {
      this.clearOverlay();
      this.tempRect = { x: pos.x, y: pos.y, width: 0, height: 0 };
    }
  }

  handleMouseMove(e) {
    if (!this.imageLoaded || !this.isDrawing) return;

    const pos = this.getCanvasPosition(e);

    if (this.drawMode === 'free') {
      this.drawLine(this.lastX, this.lastY, pos.x, pos.y);
      this.lastX = pos.x;
      this.lastY = pos.y;
    } else {
      this.drawTempRect(pos.x, pos.y);
    }
  }

  handleMouseUp(e) {
    if (!this.imageLoaded || !this.isDrawing) return;

    this.isDrawing = false;

    if (this.drawMode === 'free') {
      this.endDrawing();
    } else if (this.tempRect) {
      const pos = this.getCanvasPosition(e);
      this.applyRectEffect(this.startX, this.startY, pos.x, pos.y);
      this.clearOverlay();
      this.tempRect = null;
    }

    this.saveToHistory();
    this.updateHistoryButtons();
  }

  beginDrawing() {
    this.drawingImageData = this.workingCtx.getImageData(
      0, 0,
      this.imageWidth,
      this.imageHeight
    );
    this.drawingDirtyMinX = Infinity;
    this.drawingDirtyMaxX = -Infinity;
    this.drawingDirtyMinY = Infinity;
    this.drawingDirtyMaxY = -Infinity;
    this.drawingPendingSync = false;
  }

  endDrawing() {
    if (!this.drawingImageData) return;

    this.flushDrawing();
    this.drawingImageData = null;
  }

  flushDrawing() {
    if (!this.drawingImageData) return;

    if (this.drawingDirtyMinX <= this.drawingDirtyMaxX &&
        this.drawingDirtyMinY <= this.drawingDirtyMaxY) {
      const dirtyX = Math.max(0, Math.floor(this.drawingDirtyMinX) - 1);
      const dirtyY = Math.max(0, Math.floor(this.drawingDirtyMinY) - 1);
      const dirtyW = Math.min(this.imageWidth - dirtyX, Math.ceil(this.drawingDirtyMaxX - dirtyX) + 2);
      const dirtyH = Math.min(this.imageHeight - dirtyY, Math.ceil(this.drawingDirtyMaxY - dirtyY) + 2);

      if (dirtyW > 0 && dirtyH > 0) {
        const dirtyData = new ImageData(
          new Uint8ClampedArray(this.drawingImageData.data.buffer,
            (dirtyY * this.imageWidth + dirtyX) * 4,
            dirtyW * dirtyH * 4),
          dirtyW,
          dirtyH
        );
        this.workingCtx.putImageData(dirtyData, dirtyX, dirtyY);
      }
    } else {
      this.workingCtx.putImageData(this.drawingImageData, 0, 0);
    }

    this.syncWorkingToDisplay();
  }

  scheduleSync() {
    if (this.drawingPendingSync) return;
    this.drawingPendingSync = true;

    requestAnimationFrame(() => {
      this.drawingPendingSync = false;
      if (this.isDrawing && this.drawingImageData) {
        if (this.drawingDirtyMinX <= this.drawingDirtyMaxX &&
            this.drawingDirtyMinY <= this.drawingDirtyMaxY) {
          const dirtyX = Math.max(0, Math.floor(this.drawingDirtyMinX) - 1);
          const dirtyY = Math.max(0, Math.floor(this.drawingDirtyMinY) - 1);
          const dirtyW = Math.min(this.imageWidth - dirtyX, Math.ceil(this.drawingDirtyMaxX - dirtyX) + 2);
          const dirtyH = Math.min(this.imageHeight - dirtyY, Math.ceil(this.drawingDirtyMaxY - dirtyY) + 2);

          if (dirtyW > 0 && dirtyH > 0) {
            const dirtyData = new ImageData(
              new Uint8ClampedArray(this.drawingImageData.data.buffer,
                (dirtyY * this.imageWidth + dirtyX) * 4,
                dirtyW * dirtyH * 4),
              dirtyW,
              dirtyH
            );
            this.workingCtx.putImageData(dirtyData, dirtyX, dirtyY);
          }
        }
        this.syncWorkingToDisplay();
      }
    });
  }

  drawLine(x1, y1, x2, y2) {
    const dx = Math.abs(x2 - x1);
    const dy = Math.abs(y2 - y1);
    const sx = x1 < x2 ? 1 : -1;
    const sy = y1 < y2 ? 1 : -1;
    let err = dx - dy;

    while (true) {
      this.applyEffectAt(x1, y1);

      if (Math.abs(x1 - x2) < 1 && Math.abs(y1 - y2) < 1) break;

      const e2 = 2 * err;
      if (e2 > -dy) {
        err -= dy;
        x1 += sx;
      }
      if (e2 < dx) {
        err += dx;
        y1 += sy;
      }
    }
  }

  drawTempRect(x2, y2) {
    this.clearOverlay();
    const x = Math.min(this.startX, x2);
    const y = Math.min(this.startY, y2);
    const width = Math.abs(x2 - this.startX);
    const height = Math.abs(y2 - this.startY);

    this.overlayCtx.save();
    this.overlayCtx.strokeStyle = '#fff';
    this.overlayCtx.lineWidth = 2;
    this.overlayCtx.setLineDash([5, 5]);
    this.overlayCtx.strokeRect(x, y, width, height);
    this.overlayCtx.restore();
  }

  clearOverlay() {
    this.overlayCtx.clearRect(
      0, 0,
      this.overlayCanvas.width,
      this.overlayCanvas.height
    );
  }

  applyEffectAt(displayX, displayY) {
    const workingX = this.toWorkingX(displayX);
    const workingY = this.toWorkingY(displayY);
    const workingRadius = this.toWorkingSize(this.brushSizeVal / 2);
    const workingIntensity = Math.max(2, Math.ceil(this.toWorkingSize(this.mosaicIntensityVal)));

    const isDrawingMode = this.drawingImageData !== null;
    const imageData = isDrawingMode ? this.drawingImageData :
                      this.workingCtx.getImageData(0, 0, this.imageWidth, this.imageHeight);

    const minX = Math.max(0, Math.floor(workingX - workingRadius));
    const maxX = Math.min(this.imageWidth - 1, Math.ceil(workingX + workingRadius));
    const minY = Math.max(0, Math.floor(workingY - workingRadius));
    const maxY = Math.min(this.imageHeight - 1, Math.ceil(workingY + workingRadius));

    if (this.currentMode === 'pixel') {
      this.applyPixelMosaicOptimized(imageData, workingX, workingY, workingRadius, workingIntensity);
    } else {
      for (let py = minY; py <= maxY; py++) {
        for (let px = minX; px <= maxX; px++) {
          const dx = px - workingX;
          const dy = py - workingY;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist <= workingRadius) {
            this.applyPixelEffect(imageData, px, py, workingIntensity);
          }
        }
      }
    }

    if (isDrawingMode) {
      this.drawingDirtyMinX = Math.min(this.drawingDirtyMinX, minX);
      this.drawingDirtyMaxX = Math.max(this.drawingDirtyMaxX, maxX);
      this.drawingDirtyMinY = Math.min(this.drawingDirtyMinY, minY);
      this.drawingDirtyMaxY = Math.max(this.drawingDirtyMaxY, maxY);
      this.scheduleSync();
    } else {
      this.workingCtx.putImageData(imageData, 0, 0);
      this.syncWorkingToDisplay();
    }
  }

  applyPixelMosaicOptimized(imageData, centerX, centerY, radius, blockSize) {
    const width = imageData.width;
    const height = imageData.height;

    const blockMinX = Math.floor((centerX - radius) / blockSize) * blockSize;
    const blockMaxX = Math.floor((centerX + radius) / blockSize) * blockSize;
    const blockMinY = Math.floor((centerY - radius) / blockSize) * blockSize;
    const blockMaxY = Math.floor((centerY + radius) / blockSize) * blockSize;

    const processedBlocks = new Set();

    const startX = Math.max(0, Math.floor(centerX - radius));
    const endX = Math.min(width - 1, Math.ceil(centerX + radius));
    const startY = Math.max(0, Math.floor(centerY - radius));
    const endY = Math.min(height - 1, Math.ceil(centerY + radius));

    for (let py = startY; py <= endY; py++) {
      for (let px = startX; px <= endX; px++) {
        const dx = px - centerX;
        const dy = py - centerY;
        const dist = Math.sqrt(dx * dx + dy * dy);

        if (dist <= radius) {
          const blockX = Math.floor(px / blockSize) * blockSize;
          const blockY = Math.floor(py / blockSize) * blockSize;
          const blockKey = `${blockX},${blockY}`;

          if (!processedBlocks.has(blockKey)) {
            processedBlocks.add(blockKey);
            this.fillMosaicBlock(imageData, blockX, blockY, blockSize);
          }
        }
      }
    }
  }

  fillMosaicBlock(imageData, blockX, blockY, blockSize) {
    const width = imageData.width;
    const height = imageData.height;

    let r = 0, g = 0, b = 0, count = 0;

    for (let i = 0; i < blockSize; i++) {
      for (let j = 0; j < blockSize; j++) {
        const bx = blockX + i;
        const by = blockY + j;
        if (bx >= 0 && bx < width && by >= 0 && by < height) {
          const bidx = (by * width + bx) * 4;
          r += imageData.data[bidx];
          g += imageData.data[bidx + 1];
          b += imageData.data[bidx + 2];
          count++;
        }
      }
    }

    if (count > 0) {
      r = Math.floor(r / count);
      g = Math.floor(g / count);
      b = Math.floor(b / count);

      for (let i = 0; i < blockSize; i++) {
        for (let j = 0; j < blockSize; j++) {
          const bx = blockX + i;
          const by = blockY + j;
          if (bx >= 0 && bx < width && by >= 0 && by < height) {
            const idx = (by * width + bx) * 4;
            imageData.data[idx] = r;
            imageData.data[idx + 1] = g;
            imageData.data[idx + 2] = b;
            imageData.data[idx + 3] = 255;
          }
        }
      }
    }
  }

  applyPixelEffect(imageData, px, py, intensity) {
    const idx = (py * imageData.width + px) * 4;

    if (this.currentMode === 'eraser') {
      if (this.originalWorkingImageData) {
        imageData.data[idx] = this.originalWorkingImageData.data[idx];
        imageData.data[idx + 1] = this.originalWorkingImageData.data[idx + 1];
        imageData.data[idx + 2] = this.originalWorkingImageData.data[idx + 2];
        imageData.data[idx + 3] = this.originalWorkingImageData.data[idx + 3];
      }
    } else if (this.currentMode === 'black') {
      const r = parseInt(this.blockColorVal.slice(1, 3), 16);
      const g = parseInt(this.blockColorVal.slice(3, 5), 16);
      const b = parseInt(this.blockColorVal.slice(5, 7), 16);
      imageData.data[idx] = r;
      imageData.data[idx + 1] = g;
      imageData.data[idx + 2] = b;
      imageData.data[idx + 3] = 255;
    } else if (this.currentMode === 'pixel') {
      this.applyPixelMosaic(imageData, px, py, intensity);
    } else if (this.currentMode === 'blur') {
      this.applyBlur(imageData, px, py, intensity);
    }
  }

  applyPixelMosaic(imageData, px, py, blockSize) {
    const blockX = Math.floor(px / blockSize) * blockSize;
    const blockY = Math.floor(py / blockSize) * blockSize;

    let r = 0, g = 0, b = 0, count = 0;

    for (let i = 0; i < blockSize; i++) {
      for (let j = 0; j < blockSize; j++) {
        const bx = blockX + i;
        const by = blockY + j;
        if (bx >= 0 && bx < imageData.width && by >= 0 && by < imageData.height) {
          const bidx = (by * imageData.width + bx) * 4;
          r += imageData.data[bidx];
          g += imageData.data[bidx + 1];
          b += imageData.data[bidx + 2];
          count++;
        }
      }
    }

    if (count > 0) {
      r = Math.floor(r / count);
      g = Math.floor(g / count);
      b = Math.floor(b / count);

      const idx = (py * imageData.width + px) * 4;
      imageData.data[idx] = r;
      imageData.data[idx + 1] = g;
      imageData.data[idx + 2] = b;
      imageData.data[idx + 3] = 255;
    }
  }

  applyBlur(imageData, px, py, intensity) {
    const blurSize = Math.max(1, Math.floor(intensity / 3));
    let r = 0, g = 0, b = 0, count = 0;

    for (let dy = -blurSize; dy <= blurSize; dy++) {
      for (let dx = -blurSize; dx <= blurSize; dx++) {
        const nx = px + dx;
        const ny = py + dy;
        if (nx >= 0 && nx < imageData.width && ny >= 0 && ny < imageData.height) {
          const nidx = (ny * imageData.width + nx) * 4;
          r += imageData.data[nidx];
          g += imageData.data[nidx + 1];
          b += imageData.data[nidx + 2];
          count++;
        }
      }
    }

    if (count > 0) {
      const idx = (py * imageData.width + px) * 4;
      imageData.data[idx] = Math.floor(r / count);
      imageData.data[idx + 1] = Math.floor(g / count);
      imageData.data[idx + 2] = Math.floor(b / count);
      imageData.data[idx + 3] = 255;
    }
  }

  applyRectEffect(displayX1, displayY1, displayX2, displayY2) {
    const workingX1 = Math.min(this.toWorkingX(displayX1), this.toWorkingX(displayX2));
    const workingX2 = Math.max(this.toWorkingX(displayX1), this.toWorkingX(displayX2));
    const workingY1 = Math.min(this.toWorkingY(displayY1), this.toWorkingY(displayY2));
    const workingY2 = Math.max(this.toWorkingY(displayY1), this.toWorkingY(displayY2));
    const workingIntensity = Math.max(2, Math.ceil(this.toWorkingSize(this.mosaicIntensityVal)));

    const minX = Math.max(0, Math.floor(workingX1));
    const maxX = Math.min(this.imageWidth - 1, Math.floor(workingX2));
    const minY = Math.max(0, Math.floor(workingY1));
    const maxY = Math.min(this.imageHeight - 1, Math.floor(workingY2));

    const imageData = this.workingCtx.getImageData(
      0, 0,
      this.imageWidth,
      this.imageHeight
    );

    if (this.currentMode === 'eraser') {
      for (let py = minY; py <= maxY; py++) {
        for (let px = minX; px <= maxX; px++) {
          const idx = (py * imageData.width + px) * 4;
          if (this.originalWorkingImageData) {
            imageData.data[idx] = this.originalWorkingImageData.data[idx];
            imageData.data[idx + 1] = this.originalWorkingImageData.data[idx + 1];
            imageData.data[idx + 2] = this.originalWorkingImageData.data[idx + 2];
            imageData.data[idx + 3] = this.originalWorkingImageData.data[idx + 3];
          }
        }
      }
    } else if (this.currentMode === 'black') {
      const r = parseInt(this.blockColorVal.slice(1, 3), 16);
      const g = parseInt(this.blockColorVal.slice(3, 5), 16);
      const b = parseInt(this.blockColorVal.slice(5, 7), 16);

      for (let py = minY; py <= maxY; py++) {
        for (let px = minX; px <= maxX; px++) {
          const idx = (py * imageData.width + px) * 4;
          imageData.data[idx] = r;
          imageData.data[idx + 1] = g;
          imageData.data[idx + 2] = b;
          imageData.data[idx + 3] = 255;
        }
      }
    } else if (this.currentMode === 'pixel') {
      this.applyRectPixelMosaic(imageData, minX, maxX, minY, maxY, workingIntensity);
    } else if (this.currentMode === 'blur') {
      this.applyRectBlur(imageData, minX, maxX, minY, maxY, workingIntensity);
    }

    this.workingCtx.putImageData(imageData, 0, 0);
    this.syncWorkingToDisplay();
  }

  applyRectPixelMosaic(imageData, minX, maxX, minY, maxY, blockSize) {
    const startBlockX = Math.floor(minX / blockSize) * blockSize;
    const startBlockY = Math.floor(minY / blockSize) * blockSize;

    for (let by = startBlockY; by <= maxY; by += blockSize) {
      for (let bx = startBlockX; bx <= maxX; bx += blockSize) {
        let r = 0, g = 0, b = 0, count = 0;

        for (let i = 0; i < blockSize; i++) {
          for (let j = 0; j < blockSize; j++) {
            const px = bx + i;
            const py = by + j;
            if (px >= minX && px <= maxX && py >= minY && py <= maxY &&
                px >= 0 && px < imageData.width && py >= 0 && py < imageData.height) {
              const idx = (py * imageData.width + px) * 4;
              r += imageData.data[idx];
              g += imageData.data[idx + 1];
              b += imageData.data[idx + 2];
              count++;
            }
          }
        }

        if (count > 0) {
          r = Math.floor(r / count);
          g = Math.floor(g / count);
          b = Math.floor(b / count);

          for (let i = 0; i < blockSize; i++) {
            for (let j = 0; j < blockSize; j++) {
              const px = bx + i;
              const py = by + j;
              if (px >= minX && px <= maxX && py >= minY && py <= maxY &&
                  px >= 0 && px < imageData.width && py >= 0 && py < imageData.height) {
                const idx = (py * imageData.width + px) * 4;
                imageData.data[idx] = r;
                imageData.data[idx + 1] = g;
                imageData.data[idx + 2] = b;
                imageData.data[idx + 3] = 255;
              }
            }
          }
        }
      }
    }
  }

  applyRectBlur(imageData, minX, maxX, minY, maxY, intensity) {
    const blurSize = Math.max(1, Math.floor(intensity / 2));
    const tempData = new Uint8ClampedArray(imageData.data);

    for (let py = minY; py <= maxY; py++) {
      for (let px = minX; px <= maxX; px++) {
        let r = 0, g = 0, b = 0, count = 0;

        for (let dy = -blurSize; dy <= blurSize; dy++) {
          for (let dx = -blurSize; dx <= blurSize; dx++) {
            const nx = px + dx;
            const ny = py + dy;
            if (nx >= 0 && nx < imageData.width && ny >= 0 && ny < imageData.height) {
              const nidx = (ny * imageData.width + nx) * 4;
              r += tempData[nidx];
              g += tempData[nidx + 1];
              b += tempData[nidx + 2];
              count++;
            }
          }
        }

        if (count > 0) {
          const idx = (py * imageData.width + px) * 4;
          imageData.data[idx] = Math.floor(r / count);
          imageData.data[idx + 1] = Math.floor(g / count);
          imageData.data[idx + 2] = Math.floor(b / count);
          imageData.data[idx + 3] = 255;
        }
      }
    }
  }

  blurAll() {
    if (!this.imageLoaded) return;

    this.saveToHistory();

    const imageData = this.workingCtx.getImageData(
      0, 0,
      this.imageWidth,
      this.imageHeight
    );

    const width = imageData.width;
    const height = imageData.height;
    const workingIntensity = Math.max(2, Math.ceil(this.toWorkingSize(this.mosaicIntensityVal)));

    if (this.currentMode === 'black') {
      const r = parseInt(this.blockColorVal.slice(1, 3), 16);
      const g = parseInt(this.blockColorVal.slice(3, 5), 16);
      const b = parseInt(this.blockColorVal.slice(5, 7), 16);

      for (let py = 0; py < height; py++) {
        for (let px = 0; px < width; px++) {
          const idx = (py * width + px) * 4;
          imageData.data[idx] = r;
          imageData.data[idx + 1] = g;
          imageData.data[idx + 2] = b;
          imageData.data[idx + 3] = 255;
        }
      }
    } else if (this.currentMode === 'pixel') {
      const blockSize = workingIntensity;
      const tempData = new Uint8ClampedArray(imageData.data);

      for (let by = 0; by < height; by += blockSize) {
        for (let bx = 0; bx < width; bx += blockSize) {
          let r = 0, g = 0, b = 0, count = 0;

          for (let i = 0; i < blockSize; i++) {
            for (let j = 0; j < blockSize; j++) {
              const px = bx + i;
              const py = by + j;
              if (px >= 0 && px < width && py >= 0 && py < height) {
                const idx = (py * width + px) * 4;
                r += tempData[idx];
                g += tempData[idx + 1];
                b += tempData[idx + 2];
                count++;
              }
            }
          }

          if (count > 0) {
            r = Math.floor(r / count);
            g = Math.floor(g / count);
            b = Math.floor(b / count);

            for (let i = 0; i < blockSize; i++) {
              for (let j = 0; j < blockSize; j++) {
                const px = bx + i;
                const py = by + j;
                if (px >= 0 && px < width && py >= 0 && py < height) {
                  const idx = (py * width + px) * 4;
                  imageData.data[idx] = r;
                  imageData.data[idx + 1] = g;
                  imageData.data[idx + 2] = b;
                  imageData.data[idx + 3] = 255;
                }
              }
            }
          }
        }
      }
    } else if (this.currentMode === 'blur') {
      const blurSize = Math.max(3, Math.floor(workingIntensity / 2));
      const tempData = new Uint8ClampedArray(imageData.data);

      for (let py = 0; py < height; py++) {
        for (let px = 0; px < width; px++) {
          let r = 0, g = 0, b = 0, count = 0;

          for (let dy = -blurSize; dy <= blurSize; dy++) {
            for (let dx = -blurSize; dx <= blurSize; dx++) {
              const nx = px + dx;
              const ny = py + dy;
              if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
                const nidx = (ny * width + nx) * 4;
                r += tempData[nidx];
                g += tempData[nidx + 1];
                b += tempData[nidx + 2];
                count++;
              }
            }
          }

          if (count > 0) {
            const idx = (py * width + px) * 4;
            imageData.data[idx] = Math.floor(r / count);
            imageData.data[idx + 1] = Math.floor(g / count);
            imageData.data[idx + 2] = Math.floor(b / count);
            imageData.data[idx + 3] = 255;
          }
        }
      }
    } else if (this.currentMode === 'eraser') {
      if (this.originalWorkingImageData) {
        for (let py = 0; py < height; py++) {
          for (let px = 0; px < width; px++) {
            const idx = (py * width + px) * 4;
            imageData.data[idx] = this.originalWorkingImageData.data[idx];
            imageData.data[idx + 1] = this.originalWorkingImageData.data[idx + 1];
            imageData.data[idx + 2] = this.originalWorkingImageData.data[idx + 2];
            imageData.data[idx + 3] = this.originalWorkingImageData.data[idx + 3];
          }
        }
      }
    }

    this.workingCtx.putImageData(imageData, 0, 0);
    this.syncWorkingToDisplay();
    this.saveToHistory();
    this.updateHistoryButtons();
    this.showToast(`全屏${this.getModeName(this.currentMode)}完成`);
  }

  resetToOriginal() {
    if (!this.imageLoaded) return;

    this.saveToHistory();

    this.workingCtx.putImageData(this.originalWorkingImageData, 0, 0);
    this.syncWorkingToDisplay();

    this.saveToHistory();
    this.updateHistoryButtons();
    this.showToast('已恢复原图');
  }

  saveToHistory() {
    if (this.historyIndex < this.historyStack.length - 1) {
      this.historyStack = this.historyStack.slice(0, this.historyIndex + 1);
    }

    const imageData = this.workingCtx.getImageData(
      0, 0,
      this.imageWidth,
      this.imageHeight
    );

    this.historyStack.push({
      data: new Uint8ClampedArray(imageData.data),
      width: imageData.width,
      height: imageData.height
    });

    if (this.historyStack.length > this.maxHistory) {
      this.historyStack.shift();
    } else {
      this.historyIndex++;
    }
  }

  undo() {
    if (this.historyIndex > 0) {
      this.historyIndex--;
      this.restoreFromHistory();
      this.updateHistoryButtons();
    }
  }

  redo() {
    if (this.historyIndex < this.historyStack.length - 1) {
      this.historyIndex++;
      this.restoreFromHistory();
      this.updateHistoryButtons();
    }
  }

  restoreFromHistory() {
    if (this.historyIndex >= 0 && this.historyIndex < this.historyStack.length) {
      const state = this.historyStack[this.historyIndex];
      const imageData = new ImageData(
        new Uint8ClampedArray(state.data),
        state.width,
        state.height
      );
      this.workingCtx.putImageData(imageData, 0, 0);
      this.syncWorkingToDisplay();
    }
  }

  updateHistoryButtons() {
    this.btnUndo.disabled = this.historyIndex <= 0;
    this.btnRedo.disabled = this.historyIndex >= this.historyStack.length - 1;
  }

  async saveImage() {
    if (!this.imageLoaded) return;

    try {
      let defaultName = 'mosaic_' + (this.imageFileName || 'untitled.png');
      const result = await window.electronAPI.saveImageDialog(defaultName);

      if (!result.canceled && result.filePath) {
        const filePath = result.filePath;
        const ext = filePath.toLowerCase().split('.').pop();

        let mimeType = 'image/png';
        let quality = undefined;

        if (ext === 'jpg' || ext === 'jpeg') {
          mimeType = 'image/jpeg';
          quality = this.qualityVal / 100;
        } else if (ext === 'webp') {
          mimeType = 'image/webp';
          quality = this.qualityVal / 100;
        }

        const dataUrl = this.workingCanvas.toDataURL(mimeType, quality);
        const base64Data = dataUrl.split(',')[1];

        const writeResult = await window.electronAPI.writeFile(filePath, base64Data);
        if (writeResult.success) {
          this.showToast(`图片已保存 (${this.imageWidth}x${this.imageHeight}): ${filePath}`);
          this.updateStatus('保存成功');
        } else {
          throw new Error(writeResult.error);
        }
      }
    } catch (error) {
      this.showToast('保存失败: ' + error.message);
      this.updateStatus('保存失败');
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new MosaicTool();
});
