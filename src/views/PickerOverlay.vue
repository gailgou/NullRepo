<template>
  <div class="picker-overlay-full" @mousemove="onMouseMove" @click="onClick">
    <canvas ref="magnifierCanvas" class="magnifier-canvas" :style="magnifierStyle"></canvas>
    
    <div class="color-info-panel" :style="panelStyle">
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
        <div class="value-row">
          <span class="label">坐标</span>
          <span class="value">X: {{ mouseX }}, Y: {{ mouseY }}</span>
        </div>
      </div>
      <div class="instructions">
        <p>🖱️ 点击确认选择</p>
        <p class="hint">按 ESC 取消取色</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { rgbToHex, getContrastColor } from '../utils/color'
import type { RGBColor } from '../types'

const electronAPI = (window as any).electronAPI

const magnifierCanvas = ref<HTMLCanvasElement | null>(null)
const mouseX = ref(0)
const mouseY = ref(0)
const currentColorHex = ref('#FFFFFF')
const currentColorRGB = ref<RGBColor>({ r: 255, g: 255, b: 255, a: 255 })

const textColor = computed(() => getContrastColor(currentColorHex.value))

const panelWidth = 260
const panelHeight = 200
const magnifierSize = 120

const magnifierStyle = computed(() => ({
  left: `${mouseX.value - magnifierSize / 2}px`,
  top: `${mouseY.value - magnifierSize - 20}px`
}))

const panelStyle = computed(() => {
  const screenWidth = window.innerWidth
  const screenHeight = window.innerHeight
  
  let x = mouseX.value + 20
  let y = mouseY.value + 20
  
  if (x + panelWidth > screenWidth) {
    x = mouseX.value - panelWidth - 20
  }
  if (y + panelHeight > screenHeight) {
    y = mouseY.value - panelHeight - 20
  }
  
  x = Math.max(0, Math.min(x, screenWidth - panelWidth))
  y = Math.max(0, Math.min(y, screenHeight - panelHeight))
  
  return {
    left: `${x}px`,
    top: `${y}px`
  }
})

let lastScreenshot: HTMLImageElement | null = null
let lastScreenshotData: any = null
let isFetching = false
let animationFrameId: number | null = null

onMounted(() => {
  document.addEventListener('keydown', onKeyDown)
  startColorTracking()
})

onUnmounted(() => {
  document.removeEventListener('keydown', onKeyDown)
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId)
  }
})

function onKeyDown(e: KeyboardEvent) {
  if (e.key === 'Escape') {
    if (electronAPI) {
      electronAPI.stopPicking()
    }
  }
}

function onMouseMove(e: MouseEvent) {
  mouseX.value = e.clientX
  mouseY.value = e.clientY
}

async function onClick() {
  if (electronAPI) {
    await electronAPI.confirmColor({
      hex: currentColorHex.value,
      rgb: currentColorRGB.value
    })
  }
}

function startColorTracking() {
  async function updateColor() {
    await fetchColorAtPosition()
    drawMagnifier()
    animationFrameId = requestAnimationFrame(updateColor)
  }
  updateColor()
}

async function fetchColorAtPosition() {
  if (!electronAPI || isFetching) return
  
  isFetching = true
  
  try {
    const result = await electronAPI.captureAndGetColor()
    if (!result) {
      isFetching = false
      return
    }
    
    const { screenshot, cursorPos, displayBounds } = result
    
    if (!lastScreenshot || lastScreenshotData?.imageData !== screenshot.imageData) {
      const img = new Image()
      img.src = screenshot.imageData
      await new Promise(resolve => { img.onload = resolve })
      lastScreenshot = img
      lastScreenshotData = screenshot
    }
    
    if (!lastScreenshot) {
      isFetching = false
      return
    }
    
    const relativeX = cursorPos.x - displayBounds.x
    const relativeY = cursorPos.y - displayBounds.y
    
    const displayWidth = displayBounds.width
    const displayHeight = displayBounds.height
    const imgPixelX = Math.floor(relativeX * (lastScreenshot.width / displayWidth))
    const imgPixelY = Math.floor(relativeY * (lastScreenshot.height / displayHeight))
    
    const canvas = document.createElement('canvas')
    canvas.width = 1
    canvas.height = 1
    const ctx = canvas.getContext('2d')
    if (!ctx) {
      isFetching = false
      return
    }
    
    ctx.drawImage(lastScreenshot, imgPixelX, imgPixelY, 1, 1, 0, 0, 1, 1)
    const pixel = ctx.getImageData(0, 0, 1, 1).data
    
    currentColorRGB.value = {
      r: pixel[0],
      g: pixel[1],
      b: pixel[2],
      a: pixel[3]
    }
    currentColorHex.value = rgbToHex(pixel[0], pixel[1], pixel[2])
    
  } catch (error) {
    console.error('Fetch color error:', error)
  }
  
  isFetching = false
}

function drawMagnifier() {
  const canvas = magnifierCanvas.value
  if (!canvas || !lastScreenshot) return
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  canvas.width = magnifierSize
  canvas.height = magnifierSize
  
  const zoomFactor = 8
  const sampleSize = Math.floor(magnifierSize / zoomFactor)
  const halfSample = Math.floor(sampleSize / 2)
  
  const displays = electronAPI ? [] : []
  const relativeX = mouseX.value
  const relativeY = mouseY.value
  
  const imgPixelX = Math.max(0, Math.floor(relativeX * (lastScreenshot.width / window.innerWidth)) - halfSample)
  const imgPixelY = Math.max(0, Math.floor(relativeY * (lastScreenshot.height / window.innerHeight)) - halfSample)
  
  ctx.clearRect(0, 0, magnifierSize, magnifierSize)
  
  ctx.save()
  ctx.beginPath()
  ctx.arc(magnifierSize / 2, magnifierSize / 2, magnifierSize / 2 - 2, 0, Math.PI * 2)
  ctx.clip()
  
  const sourceW = Math.min(sampleSize, lastScreenshot.width - imgPixelX)
  const sourceH = Math.min(sampleSize, lastScreenshot.height - imgPixelY)
  
  ctx.drawImage(
    lastScreenshot,
    imgPixelX, imgPixelY, sourceW, sourceH,
    0, 0, magnifierSize, magnifierSize
  )
  
  ctx.restore()
  
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.9)'
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.arc(magnifierSize / 2, magnifierSize / 2, magnifierSize / 2 - 2, 0, Math.PI * 2)
  ctx.stroke()
  
  const crosshairSize = 15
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
  
  ctx.fillStyle = currentColorHex.value
  ctx.fillRect(magnifierSize - 16, magnifierSize - 16, 12, 12)
  ctx.strokeStyle = 'white'
  ctx.lineWidth = 1
  ctx.strokeRect(magnifierSize - 16, magnifierSize - 16, 12, 12)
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
  background: transparent;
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
  width: 260px;
  background: rgba(20, 20, 20, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
  z-index: 10001;
  pointer-events: none;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.color-preview-large {
  width: 100%;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 12px;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.15);
}

.color-values {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.value-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
}

.value-row .label {
  font-size: 11px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.4);
  text-transform: uppercase;
}

.value-row .value {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: white;
}

.instructions {
  text-align: center;
  padding-top: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.instructions p {
  margin: 0;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.7);
}

.instructions .hint {
  margin-top: 4px;
  font-size: 10px;
  color: rgba(255, 255, 255, 0.35);
}
</style>
