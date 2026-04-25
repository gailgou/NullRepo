<template>
  <div class="picker-overlay-full" @click="onClick">
    <canvas ref="magnifierCanvas" class="magnifier-canvas"></canvas>
    <div class="color-info-panel" :style="{ left: panelX + 'px', top: panelY + 'px' }">
      <div class="color-preview-large" :style="{ backgroundColor: currentColorHex }">
        <span :style="{ color: textColor }">{{ currentColorHex }}</span>
      </div>
      <div class="color-values">
        <div class="value-row">
          <span class="label">HEX</span>
          <span class="value">{{ currentColorHex }}</span>
        </div>
        <div class="value-row">
          <span class="label">RGB</span>
          <span class="value">rgb({{ currentColorRGB?.r }}, {{ currentColorRGB?.g }}, {{ currentColorRGB?.b }})</span>
        </div>
      </div>
      <div class="instructions">
        <p>点击确认选择颜色</p>
        <p class="hint">按 ESC 取消</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { rgbToHex, getContrastColor } from '../utils/color'
import type { RGBColor } from '../types'

const electronAPI = (window as any).electronAPI

const magnifierCanvas = ref<HTMLCanvasElement | null>(null)
const screenshots = ref<any[]>([])
const currentMouseX = ref(0)
const currentMouseY = ref(0)
const currentColorHex = ref('#FFFFFF')
const currentColorRGB = ref<RGBColor | null>(null)

const textColor = computed(() => currentColorRGB.value ? getContrastColor(currentColorHex.value) : '#000000')

const panelX = ref(0)
const panelY = ref(0)
const panelWidth = 280
const panelHeight = 220

let loadedImages: Map<number, HTMLImageElement> = new Map()
let animationFrameId: number | null = null

onMounted(async () => {
  document.addEventListener('mousemove', onMouseMove)
  
  if (electronAPI) {
    const initialScreenshots = await electronAPI.getScreenshots()
    if (initialScreenshots.length > 0) {
      screenshots.value = initialScreenshots
      await loadScreenshotImages()
    }
    
    electronAPI.onScreenshotsUpdated(async (newScreenshots: any[]) => {
      screenshots.value = newScreenshots
      await loadScreenshotImages()
    })
  }
  
  startRenderLoop()
})

onUnmounted(() => {
  document.removeEventListener('mousemove', onMouseMove)
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
  }
})

async function loadScreenshotImages() {
  const newImages = new Map<number, HTMLImageElement>()
  
  for (const screenshot of screenshots.value) {
    const img = new Image()
    img.src = screenshot.imageData
    await new Promise(resolve => { img.onload = resolve })
    newImages.set(screenshot.displayId, img)
  }
  
  loadedImages = newImages
}

function onMouseMove(e: MouseEvent) {
  currentMouseX.value = e.clientX
  currentMouseY.value = e.clientY
  updatePanelPosition()
}

function updatePanelPosition() {
  const screenWidth = window.innerWidth
  const screenHeight = window.innerHeight
  
  let x = currentMouseX.value + 20
  let y = currentMouseY.value + 20
  
  if (x + panelWidth > screenWidth) {
    x = currentMouseX.value - panelWidth - 20
  }
  if (y + panelHeight > screenHeight) {
    y = currentMouseY.value - panelHeight - 20
  }
  
  x = Math.max(0, Math.min(x, screenWidth - panelWidth))
  y = Math.max(0, Math.min(y, screenHeight - panelHeight))
  
  panelX.value = x
  panelY.value = y
}

function startRenderLoop() {
  function render() {
    updateColorFromPosition()
    drawMagnifier()
    animationFrameId = requestAnimationFrame(render)
  }
  render()
}

function updateColorFromPosition() {
  const screenX = currentMouseX.value
  const screenY = currentMouseY.value
  
  const screenshot = screenshots.value.find(s => {
    const { x, y, width, height } = s.bounds
    return screenX >= x && screenX < x + width && screenY >= y && screenY < y + height
  })
  
  if (!screenshot) return
  
  const img = loadedImages.get(screenshot.displayId)
  if (!img) return
  
  const { x: displayX, y: displayY, width: displayWidth, height: displayHeight } = screenshot.bounds
  const scaleFactor = screenshot.scaleFactor || 1
  
  const relativeX = screenX - displayX
  const relativeY = screenY - displayY
  
  const imgPixelX = Math.floor(relativeX * (img.width / displayWidth))
  const imgPixelY = Math.floor(relativeY * (img.height / displayHeight))
  
  const canvas = document.createElement('canvas')
  canvas.width = 1
  canvas.height = 1
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  ctx.drawImage(img, imgPixelX, imgPixelY, 1, 1, 0, 0, 1, 1)
  const pixel = ctx.getImageData(0, 0, 1, 1).data
  
  currentColorRGB.value = {
    r: pixel[0],
    g: pixel[1],
    b: pixel[2],
    a: pixel[3]
  }
  currentColorHex.value = rgbToHex(pixel[0], pixel[1], pixel[2])
}

function drawMagnifier() {
  const canvas = magnifierCanvas.value
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const magnifierSize = 150
  const zoomFactor = 8
  
  canvas.width = magnifierSize
  canvas.height = magnifierSize
  
  const screenX = currentMouseX.value
  const screenY = currentMouseY.value
  
  const screenshot = screenshots.value.find(s => {
    const { x, y, width, height } = s.bounds
    return screenX >= x && screenX < x + width && screenY >= y && screenY < y + height
  })
  
  if (!screenshot) return
  
  const img = loadedImages.get(screenshot.displayId)
  if (!img) return
  
  const { x: displayX, y: displayY, width: displayWidth, height: displayHeight } = screenshot.bounds
  
  const relativeX = screenX - displayX
  const relativeY = screenY - displayY
  
  const imgPixelX = Math.floor(relativeX * (img.width / displayWidth))
  const imgPixelY = Math.floor(relativeY * (img.height / displayHeight))
  
  const sampleSize = Math.floor(magnifierSize / zoomFactor)
  const halfSample = Math.floor(sampleSize / 2)
  
  ctx.clearRect(0, 0, magnifierSize, magnifierSize)
  
  ctx.save()
  ctx.beginPath()
  ctx.arc(magnifierSize / 2, magnifierSize / 2, magnifierSize / 2 - 2, 0, Math.PI * 2)
  ctx.clip()
  
  const sourceX = Math.max(0, imgPixelX - halfSample)
  const sourceY = Math.max(0, imgPixelY - halfSample)
  const sourceW = Math.min(sampleSize, img.width - sourceX)
  const sourceH = Math.min(sampleSize, img.height - sourceY)
  
  ctx.drawImage(
    img,
    sourceX, sourceY, sourceW, sourceH,
    0, 0, magnifierSize, magnifierSize
  )
  
  ctx.restore()
  
  ctx.strokeStyle = '#fff'
  ctx.lineWidth = 3
  ctx.beginPath()
  ctx.arc(magnifierSize / 2, magnifierSize / 2, magnifierSize / 2 - 2, 0, Math.PI * 2)
  ctx.stroke()
  
  const crosshairSize = 20
  ctx.strokeStyle = '#ff3b30'
  ctx.lineWidth = 2
  
  ctx.beginPath()
  ctx.moveTo(magnifierSize / 2 - crosshairSize, magnifierSize / 2)
  ctx.lineTo(magnifierSize / 2 - 5, magnifierSize / 2)
  ctx.moveTo(magnifierSize / 2 + 5, magnifierSize / 2)
  ctx.lineTo(magnifierSize / 2 + crosshairSize, magnifierSize / 2)
  ctx.moveTo(magnifierSize / 2, magnifierSize / 2 - crosshairSize)
  ctx.lineTo(magnifierSize / 2, magnifierSize / 2 - 5)
  ctx.moveTo(magnifierSize / 2, magnifierSize / 2 + 5)
  ctx.lineTo(magnifierSize / 2, magnifierSize / 2 + crosshairSize)
  ctx.stroke()
  
  canvas.style.left = `${currentMouseX.value - magnifierSize / 2}px`
  canvas.style.top = `${currentMouseY.value - magnifierSize / 2 - 180}px`
}

async function onClick() {
  if (electronAPI && currentColorRGB.value) {
    await electronAPI.confirmColor({
      hex: currentColorHex.value,
      rgb: currentColorRGB.value
    })
  }
}
</script>

<style scoped>
.picker-overlay-full {
  width: 100vw;
  height: 100vh;
  cursor: crosshair;
  position: fixed;
  top: 0;
  left: 0;
  z-index: 9999;
}

.magnifier-canvas {
  position: fixed;
  pointer-events: none;
  border-radius: 50%;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
  z-index: 10000;
}

.color-info-panel {
  position: fixed;
  width: 280px;
  background: rgba(30, 30, 30, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
  z-index: 10001;
  pointer-events: none;
}

.color-preview-large {
  width: 100%;
  height: 80px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 16px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
}

.color-values {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.value-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
}

.value-row .label {
  font-size: 12px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  text-transform: uppercase;
}

.value-row .value {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 14px;
  color: white;
}

.instructions {
  text-align: center;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.instructions p {
  margin: 0;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
}

.instructions .hint {
  margin-top: 4px;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.4);
}
</style>
