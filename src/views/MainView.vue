<template>
  <div class="app-container">
    <header class="app-header">
      <h1 class="app-title">🎨 ColorPicker</h1>
      <p class="app-subtitle">吸色配色工具 - 实时桌面取色</p>
    </header>

    <main class="app-main">
      <div class="content-grid">
        <section class="section picker-section">
          <h2 class="section-title">吸色笔</h2>
          <div class="card">
            <div class="picker-controls">
              <button 
                class="btn" 
                :class="isPickerActive ? 'btn-primary active' : 'btn-secondary'"
                @click="startRealTimePicker"
              >
                <span v-if="isPickerActive">✓ 实时取色中</span>
                <span v-else>开始实时取色</span>
              </button>
              <button 
                class="btn btn-secondary"
                @click="togglePicker"
              >
                截图取色
              </button>
            </div>

            <div v-if="currentColor" class="color-display">
              <div class="color-preview-large" :style="{ backgroundColor: currentColor.hex }">
                <span :style="{ color: getContrastColor(currentColor.hex) }">
                  {{ currentColor.hex }}
                </span>
              </div>
              <div class="color-values">
                <div class="value-row">
                  <span class="label">HEX</span>
                  <span class="color-value" @click="copyValue(currentColor.hex)">
                    {{ currentColor.hex }}
                    <span class="copy-hint">点击复制</span>
                  </span>
                </div>
                <div class="value-row">
                  <span class="label">RGB</span>
                  <span class="color-value" @click="copyValue(rgbToString(currentColor.rgb))">
                    {{ rgbToString(currentColor.rgb) }}
                    <span class="copy-hint">点击复制</span>
                  </span>
                </div>
              </div>
              <div class="color-actions">
                <button class="btn btn-primary" @click="saveCurrentColor">
                  💾 保存此颜色
                </button>
              </div>
            </div>

            <div v-if="!currentColor && !isPickerActive" class="empty-state">
              <div class="empty-state-icon">🖱️</div>
              <p>点击"开始实时取色"<br>移动鼠标在屏幕任意位置取色</p>
              <p class="hint">按 ESC 取消取色</p>
            </div>
          </div>
        </section>

        <section class="section saved-colors-section">
          <div class="section-header">
            <h2 class="section-title">已保存的颜色</h2>
            <div class="section-actions">
              <button 
                class="btn btn-secondary"
                @click="toggleSelectMode"
                :class="{ active: selectMode }"
              >
                {{ selectMode ? '取消选择' : '选择' }}
              </button>
              <button 
                class="btn btn-primary"
                v-if="selectedColors.length > 0"
                @click="showCreateFromSelected = true"
              >
                创建方案 ({{ selectedColors.length }})
              </button>
            </div>
          </div>
          <div class="card">
            <div v-if="savedColors.length === 0" class="empty-state">
              <div class="empty-state-icon">📭</div>
              <p>暂无保存的颜色</p>
            </div>
            <div v-else class="saved-colors-grid">
              <div 
                v-for="color in savedColors" 
                :key="color.id"
                class="saved-color-item"
                :class="{ selected: isColorSelected(color.id) }"
                @click="selectMode ? toggleColorSelection(color.id) : null"
              >
                <div 
                  class="color-preview"
                  :style="{ backgroundColor: color.hex }"
                  @click.stop="copyValue(color.hex)"
                >
                  <div class="color-preview-tooltip">点击复制</div>
                  <div v-if="selectMode" class="selection-check">
                    <span v-if="isColorSelected(color.id)">✓</span>
                  </div>
                </div>
                <div class="color-info">
                  <span class="color-hex">{{ color.hex }}</span>
                  <span class="color-rgb">{{ rgbToString(color.rgb) }}</span>
                </div>
                <div class="color-item-actions" v-if="!selectMode">
                  <button class="btn-icon" @click.stop="addToScheme(color)" title="添加到配色方案">
                    ➕
                  </button>
                  <button class="btn-icon" @click.stop="deleteSavedColor(color.id)" title="删除">
                    🗑️
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <section class="section image-section">
        <h2 class="section-title">图片取色</h2>
        <div class="card">
          <div class="image-controls">
            <button class="btn btn-secondary" @click="selectImage">
              📷 导入图片
            </button>
            <button 
              class="btn btn-secondary" 
              v-if="imageColors.length > 0"
              @click="clearImageColors"
            >
              清除
            </button>
          </div>

          <div v-if="imagePreview" class="image-preview-container">
            <img :src="imagePreview" class="image-preview" alt="Preview" />
          </div>

          <div v-if="imageDominantColors.length > 0" class="dominant-colors">
            <h3>主色调 ({{ imageDominantColors.length }}种) - 已自动去重</h3>
            <div class="dominant-colors-grid">
              <div 
                v-for="(color, index) in imageDominantColors" 
                :key="color.id"
                class="dominant-color-item"
              >
                <div 
                  class="dominant-color-preview"
                  :style="{ backgroundColor: color.hex }"
                  @click="copyValue(color.hex)"
                >
                  <span class="color-index">{{ index + 1 }}</span>
                </div>
                <div class="dominant-color-info">
                  <span class="dominant-color-hex">{{ color.hex }}</span>
                  <span class="dominant-color-rgb">{{ rgbToString(color.rgb) }}</span>
                </div>
                <button class="btn-icon" @click="saveDominantColor(color)" title="保存颜色">
                  💾
                </button>
              </div>
            </div>
            <button class="btn btn-primary save-all-btn" @click="saveAllDominantColors">
              🎨 保存为配色方案 (自动去重)
            </button>
          </div>

          <div v-if="!imagePreview && imageColors.length === 0" class="empty-state">
            <div class="empty-state-icon">🖼️</div>
            <p>导入图片后将自动提取<br>占比最高的5种主色调</p>
          </div>
        </div>
      </section>

      <section class="section schemes-section">
        <div class="section-header">
          <h2 class="section-title">配色方案库</h2>
          <div class="section-actions">
            <button class="btn btn-secondary" @click="createNewScheme">
              ➕ 新建方案
            </button>
            <button class="btn btn-secondary" @click="exportSchemes">
              📤 导出
            </button>
          </div>
        </div>
        <div class="card schemes-container">
          <div v-if="colorSchemes.length === 0" class="empty-state">
            <div class="empty-state-icon">📚</div>
            <p>暂无配色方案<br>点击"新建方案"、多选颜色创建或从图片提取保存</p>
          </div>
          <div v-else class="schemes-grid">
            <div 
              v-for="scheme in colorSchemes" 
              :key="scheme.id"
              class="scheme-card"
              :class="{ active: activeSchemeId === scheme.id }"
              @click="selectScheme(scheme.id)"
            >
              <div class="scheme-header">
                <input 
                  type="text" 
                  :value="scheme.name"
                  @click.stop
                  @change="renameScheme(scheme.id, $event)"
                  class="scheme-name-input"
                />
                <div class="scheme-count">{{ scheme.colors.length }} 色</div>
              </div>
              <div class="scheme-colors">
                <div 
                  v-for="color in scheme.colors.slice(0, 6)" 
                  :key="color.id"
                  class="scheme-color"
                  :style="{ backgroundColor: color.hex }"
                  :title="color.hex"
                  @click.stop="removeColorFromScheme(scheme.id, color.id)"
                >
                  <span class="remove-color-hint">×</span>
                </div>
                <div v-if="scheme.colors.length === 0" class="scheme-empty">
                  从已保存颜色添加
                </div>
              </div>
              <div class="scheme-footer">
                <button class="btn-icon small" @click.stop="dedupeScheme(scheme.id)" title="去重">
                  🔄
                </button>
                <button class="btn-icon small" @click.stop="copyScheme(scheme)" title="复制色值">
                  📋
                </button>
                <button class="btn-icon small" @click.stop="deleteScheme(scheme.id)" title="删除方案">
                  🗑️
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>

    <div v-if="isPickerActive && !isRealTimeMode" class="picker-overlay" @click.self="cancelPicker">
      <div class="picker-container">
        <div class="picker-header">
          <h3>截图取色</h3>
          <p>移动鼠标选择颜色，点击确认选择</p>
          <button class="btn btn-secondary" @click="cancelPicker">取消</button>
        </div>
        <div class="screenshot-container" ref="screenshotContainer">
          <canvas 
            ref="screenshotCanvas"
            @mousemove="onCanvasMouseMove"
            @click="onCanvasClick"
          ></canvas>
          <div v-if="hoverColor" class="hover-color-info">
            <div class="hover-preview" :style="{ backgroundColor: hoverColor.hex }"></div>
            <div class="hover-values">
              <span>{{ hoverColor.hex }}</span>
              <span>{{ rgbToString(hoverColor.rgb) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="toastMessage" class="toast">
      {{ toastMessage }}
    </div>

    <div v-if="showAddToSchemeModal" class="modal-overlay" @click.self="showAddToSchemeModal = false">
      <div class="modal">
        <h3>添加到配色方案</h3>
        <div class="scheme-selector">
          <div 
            v-for="scheme in colorSchemes" 
            :key="scheme.id"
            class="scheme-option"
            @click="confirmAddToScheme(scheme.id)"
          >
            <span class="scheme-option-name">{{ scheme.name }}</span>
            <span class="scheme-option-count">{{ scheme.colors.length }} 色</span>
          </div>
          <div class="scheme-option new" @click="createSchemeAndAdd">
            ➕ 创建新方案
          </div>
        </div>
        <button class="btn btn-secondary" @click="showAddToSchemeModal = false">取消</button>
      </div>
    </div>

    <div v-if="showCreateFromSelected" class="modal-overlay" @click.self="showCreateFromSelected = false">
      <div class="modal">
        <h3>从选中颜色创建方案</h3>
        <p>已选择 {{ selectedColors.length }} 种颜色</p>
        <div class="selected-colors-preview">
          <div 
            v-for="color in getSelectedColorObjects" 
            :key="color.id"
            class="selected-color-preview"
            :style="{ backgroundColor: color.hex }"
            :title="color.hex"
          ></div>
        </div>
        <div class="form-group">
          <label>方案名称</label>
          <input 
            type="text" 
            v-model="newSchemeName"
            class="input"
            placeholder="输入方案名称"
          />
        </div>
        <div class="form-actions">
          <button class="btn btn-secondary" @click="showCreateFromSelected = false">取消</button>
          <button class="btn btn-primary" @click="createSchemeFromSelected">创建方案</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import type { Color, ColorScheme, RGBColor } from '../types'
import { 
  createColor, 
  createColorScheme, 
  getContrastColor,
  copyToClipboard,
  rgbToHex
} from '../utils/color'
import {
  getSavedColors,
  saveColor,
  deleteColor,
  getColorSchemes,
  saveColorScheme,
  deleteColorScheme,
  addColorToScheme,
  addColorsToScheme,
  removeColorFromScheme,
  dedupeColors,
  dedupeSchemeColors,
  exportSchemesToJson,
  extractColorsFromImage
} from '../utils/storage'

const electronAPI = (window as any).electronAPI

const isPickerActive = ref(false)
const isRealTimeMode = ref(false)
const currentColor = ref<Color | null>(null)
const savedColors = ref<Color[]>([])
const colorSchemes = ref<ColorScheme[]>([])
const activeSchemeId = ref<string | null>(null)
const hoverColor = ref<Color | null>(null)
const imagePreview = ref<string | null>(null)
const imageColors = ref<Color[]>([])
const imageDominantColors = ref<Color[]>([])
const toastMessage = ref('')
const showAddToSchemeModal = ref(false)
const pendingColor = ref<Color | null>(null)

const selectMode = ref(false)
const selectedColors = ref<string[]>([])
const showCreateFromSelected = ref(false)
const newSchemeName = ref('')

const screenshotCanvas = ref<HTMLCanvasElement | null>(null)
const screenshotContainer = ref<HTMLDivElement | null>(null)
let screenshotImage: HTMLImageElement | null = null

const getSelectedColorObjects = computed(() => {
  return savedColors.value.filter(c => selectedColors.value.includes(c.id))
})

onMounted(() => {
  loadData()
  
  if (electronAPI) {
    electronAPI.onColorConfirmed((colorData: any) => {
      currentColor.value = createColor(colorData.hex, colorData.rgb)
      isPickerActive.value = false
      isRealTimeMode.value = false
      showToast(`已选择颜色: ${colorData.hex}`)
    })
  }
})

function loadData() {
  savedColors.value = getSavedColors()
  colorSchemes.value = getColorSchemes()
}

function showToast(message: string) {
  toastMessage.value = message
  setTimeout(() => {
    toastMessage.value = ''
  }, 2000)
}

async function copyValue(value: string) {
  const success = await copyToClipboard(value)
  if (success) {
    showToast(`已复制: ${value}`)
  }
}

function rgbToString(rgb: RGBColor): string {
  return `rgb(${rgb.r}, ${rgb.g}, ${rgb.b})`
}

async function startRealTimePicker() {
  if (!electronAPI) {
    showToast('需要在Electron环境中运行')
    return
  }
  
  isRealTimeMode.value = true
  isPickerActive.value = true
  
  const success = await electronAPI.startPicking()
  if (!success) {
    isPickerActive.value = false
    isRealTimeMode.value = false
    showToast('启动取色失败')
  }
}

async function togglePicker() {
  if (isPickerActive.value && !isRealTimeMode.value) {
    cancelPicker()
    return
  }
  
  isRealTimeMode.value = false
  isPickerActive.value = true
  await captureScreen()
}

async function captureScreen() {
  if (!electronAPI) {
    showToast('需要在Electron环境中运行')
    isPickerActive.value = false
    return
  }

  const captures = await electronAPI.captureScreen()
  if (captures.length === 0) {
    showToast('无法截取屏幕')
    isPickerActive.value = false
    return
  }

  const canvas = screenshotCanvas.value
  if (!canvas) return

  screenshotImage = new Image()
  screenshotImage.onload = () => {
    const container = screenshotContainer.value
    if (!container) return
    
    const maxWidth = window.innerWidth * 0.8
    const maxHeight = window.innerHeight * 0.6
    let width = screenshotImage!.width
    let height = screenshotImage!.height
    
    const scale = Math.min(maxWidth / width, maxHeight / height)
    width = Math.floor(width * scale)
    height = Math.floor(height * scale)
    
    canvas.width = screenshotImage!.width
    canvas.height = screenshotImage!.height
    canvas.style.width = `${width}px`
    canvas.style.height = `${height}px`
    
    const ctx = canvas.getContext('2d')
    if (ctx) {
      ctx.drawImage(screenshotImage!, 0, 0)
    }
  }
  
  screenshotImage.src = captures[0].imageData
}

function cancelPicker() {
  isPickerActive.value = false
  isRealTimeMode.value = false
  screenshotImage = null
  hoverColor.value = null
  
  if (electronAPI) {
    electronAPI.stopPicking()
  }
}

function onCanvasMouseMove(event: MouseEvent) {
  const canvas = screenshotCanvas.value
  if (!canvas) return
  
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  
  const x = Math.floor((event.clientX - rect.left) * scaleX)
  const y = Math.floor((event.clientY - rect.top) * scaleY)
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const pixel = ctx.getImageData(x, y, 1, 1).data
  const rgb: RGBColor = { r: pixel[0], g: pixel[1], b: pixel[2], a: pixel[3] }
  const hex = rgbToHex(rgb.r, rgb.g, rgb.b)
  
  hoverColor.value = {
    id: '',
    hex,
    rgb,
    createdAt: Date.now()
  }
}

function onCanvasClick(event: MouseEvent) {
  const canvas = screenshotCanvas.value
  if (!canvas) return
  
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  
  const x = Math.floor((event.clientX - rect.left) * scaleX)
  const y = Math.floor((event.clientY - rect.top) * scaleY)
  
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  
  const pixel = ctx.getImageData(x, y, 1, 1).data
  const rgb: RGBColor = { r: pixel[0], g: pixel[1], b: pixel[2], a: pixel[3] }
  const hex = rgbToHex(rgb.r, rgb.g, rgb.b)
  
  currentColor.value = createColor(hex, rgb)
  isPickerActive.value = false
  isRealTimeMode.value = false
  screenshotImage = null
  hoverColor.value = null
  
  showToast(`已选择颜色: ${hex}`)
}

function saveCurrentColor() {
  if (!currentColor.value) return
  
  const result = saveColor(currentColor.value)
  if (result.isDuplicate) {
    showToast(`颜色已存在: ${currentColor.value.hex}`)
  } else if (result.success) {
    loadData()
    showToast('颜色已保存')
  }
}

function deleteSavedColor(colorId: string) {
  deleteColor(colorId)
  selectedColors.value = selectedColors.value.filter(id => id !== colorId)
  loadData()
  showToast('颜色已删除')
}

function toggleSelectMode() {
  selectMode.value = !selectMode.value
  if (!selectMode.value) {
    selectedColors.value = []
  }
}

function isColorSelected(colorId: string): boolean {
  return selectedColors.value.includes(colorId)
}

function toggleColorSelection(colorId: string) {
  const index = selectedColors.value.indexOf(colorId)
  if (index >= 0) {
    selectedColors.value.splice(index, 1)
  } else {
    selectedColors.value.push(colorId)
  }
}

function addToScheme(color: Color) {
  pendingColor.value = color
  showAddToSchemeModal.value = true
}

function confirmAddToScheme(schemeId: string) {
  if (!pendingColor.value) return
  const result = addColorToScheme(schemeId, pendingColor.value)
  loadData()
  showAddToSchemeModal.value = false
  pendingColor.value = null
  
  if (result.isDuplicate) {
    showToast('颜色已存在于方案中')
  } else {
    showToast('已添加到配色方案')
  }
}

function createSchemeAndAdd() {
  if (!pendingColor.value) return
  const scheme = createColorScheme('新配色方案', [pendingColor.value])
  saveColorScheme(scheme)
  loadData()
  showAddToSchemeModal.value = false
  pendingColor.value = null
  showToast('已创建新配色方案')
}

function createNewScheme() {
  const scheme = createColorScheme('新配色方案')
  saveColorScheme(scheme)
  loadData()
  showToast('已创建新配色方案')
}

function createSchemeFromSelected() {
  if (selectedColors.value.length === 0) {
    showToast('请先选择颜色')
    return
  }
  
  const colors = getSelectedColorObjects.value
  const uniqueColors = dedupeColors(colors)
  
  const name = newSchemeName.value.trim() || `配色方案 ${Date.now()}`
  const scheme = createColorScheme(name, uniqueColors)
  saveColorScheme(scheme)
  
  loadData()
  showCreateFromSelected.value = false
  selectMode.value = false
  selectedColors.value = []
  newSchemeName.value = ''
  
  const duplicates = colors.length - uniqueColors.length
  if (duplicates > 0) {
    showToast(`已创建方案 (自动去重 ${duplicates} 个)`)
  } else {
    showToast('已创建配色方案')
  }
}

function selectScheme(schemeId: string) {
  activeSchemeId.value = activeSchemeId.value === schemeId ? null : schemeId
}

function renameScheme(schemeId: string, event: Event) {
  const input = event.target as HTMLInputElement
  const schemes = getColorSchemes()
  const scheme = schemes.find(s => s.id === schemeId)
  if (scheme) {
    scheme.name = input.value || '未命名方案'
    saveColorScheme(scheme)
    loadData()
  }
}

function removeColorFromScheme(schemeId: string, colorId: string) {
  removeColorFromScheme(schemeId, colorId)
  loadData()
  showToast('已从方案中移除')
}

function dedupeScheme(schemeId: string) {
  const removed = dedupeSchemeColors(schemeId)
  loadData()
  if (removed > 0) {
    showToast(`已移除 ${removed} 个重复颜色`)
  } else {
    showToast('方案中无重复颜色')
  }
}

function deleteScheme(schemeId: string) {
  deleteColorScheme(schemeId)
  loadData()
  showToast('配色方案已删除')
}

function copyScheme(scheme: ColorScheme) {
  const colorsText = scheme.colors.map(c => c.hex).join('\n')
  copyValue(colorsText)
}

async function selectImage() {
  if (!electronAPI) {
    showToast('需要在Electron环境中运行')
    return
  }

  const filePath = await electronAPI.selectImageFile()
  if (!filePath) return

  const base64Data = await electronAPI.readFileAsBase64(filePath)
  if (!base64Data) {
    showToast('无法读取图片')
    return
  }

  imagePreview.value = base64Data
  
  try {
    const result = await extractColorsFromImage(base64Data)
    imageColors.value = result.allColors
    imageDominantColors.value = result.dominantColors
    showToast(`已提取 ${result.dominantColors.length} 种主色调 (已去重)`)
  } catch (error) {
    showToast('图片解析失败')
  }
}

function clearImageColors() {
  imagePreview.value = null
  imageColors.value = []
  imageDominantColors.value = []
}

function saveDominantColor(color: Color) {
  const result = saveColor(color)
  if (result.isDuplicate) {
    showToast(`颜色已存在: ${color.hex}`)
  } else if (result.success) {
    loadData()
    showToast('颜色已保存')
  }
}

function saveAllDominantColors() {
  if (imageDominantColors.value.length === 0) return
  
  const uniqueColors = dedupeColors(imageDominantColors.value)
  const scheme = createColorScheme(
    `图片提取 ${new Date().toLocaleDateString()}`,
    uniqueColors
  )
  saveColorScheme(scheme)
  loadData()
  
  const duplicates = imageDominantColors.value.length - uniqueColors.length
  if (duplicates > 0) {
    showToast(`已保存为配色方案 (自动去重 ${duplicates} 个)`)
  } else {
    showToast('已保存为配色方案')
  }
}

async function exportSchemes() {
  if (!electronAPI) {
    showToast('需要在Electron环境中运行')
    return
  }

  const content = exportSchemesToJson()
  const defaultName = `color-schemes-${Date.now()}.json`
  
  const filePath = await electronAPI.saveFileDialog(defaultName)
  if (!filePath) return

  const result = await electronAPI.writeFile(filePath, content)
  if (result.success) {
    showToast('导出成功')
  } else {
    showToast('导出失败: ' + result.error)
  }
}
</script>

<style scoped>
.app-container {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--background-color);
}

.app-header {
  padding: 20px 24px;
  background: linear-gradient(135deg, var(--primary-color) 0%, #8b5cf6 100%);
  color: white;
}

.app-title {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
}

.app-subtitle {
  margin: 4px 0 0 0;
  font-size: 14px;
  opacity: 0.9;
}

.app-main {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.section {
  display: flex;
  flex-direction: column;
}

.section-title {
  margin: 0 0 12px 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.section-actions {
  display: flex;
  gap: 8px;
}

.picker-controls {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.color-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.color-preview-large {
  width: 120px;
  height: 120px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: monospace;
  font-size: 14px;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.color-values {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.value-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.value-row .label {
  width: 40px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
}

.color-value {
  position: relative;
  flex: 1;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 14px;
  padding: 10px 14px;
  background: var(--background-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.color-value:hover {
  background: var(--primary-color);
  color: white;
}

.copy-hint {
  font-size: 11px;
  opacity: 0.6;
}

.color-actions {
  width: 100%;
}

.saved-colors-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 300px;
  overflow-y: auto;
}

.saved-color-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  background: var(--background-color);
  border-radius: 8px;
  transition: all 0.2s ease;
  cursor: pointer;
}

.saved-color-item:hover {
  background: var(--card-background);
}

.saved-color-item.selected {
  background: rgba(99, 102, 241, 0.1);
  border: 2px solid var(--primary-color);
}

.color-preview {
  position: relative;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  flex-shrink: 0;
}

.color-preview-tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  padding: 4px 8px;
  background: var(--text-primary);
  color: white;
  font-size: 11px;
  border-radius: 4px;
  white-space: nowrap;
  opacity: 0;
  transition: opacity 0.2s ease;
  pointer-events: none;
  margin-bottom: 4px;
  z-index: 10;
}

.color-preview:hover .color-preview-tooltip {
  opacity: 1;
}

.selection-check {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(99, 102, 241, 0.7);
  border-radius: 8px;
  color: white;
  font-size: 20px;
  font-weight: 700;
}

.color-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.color-hex {
  font-family: monospace;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.color-rgb {
  font-family: monospace;
  font-size: 11px;
  color: var(--text-secondary);
}

.color-item-actions {
  display: flex;
  gap: 4px;
}

.btn-icon {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all 0.2s ease;
}

.btn-icon:hover {
  background: var(--primary-color);
  color: white;
}

.btn-icon.small {
  width: 24px;
  height: 24px;
  font-size: 12px;
}

.image-controls {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.image-preview-container {
  margin-bottom: 16px;
}

.image-preview {
  max-width: 100%;
  max-height: 200px;
  border-radius: 8px;
  object-fit: contain;
}

.dominant-colors {
  margin-top: 16px;
}

.dominant-colors h3 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
}

.dominant-colors-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.dominant-color-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: var(--background-color);
  border-radius: 8px;
  transition: all 0.2s ease;
}

.dominant-color-item:hover {
  background: var(--card-background);
}

.dominant-color-preview {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 700;
  color: white;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  cursor: pointer;
  transition: transform 0.2s ease;
}

.dominant-color-preview:hover {
  transform: scale(1.1);
}

.color-index {
  background: rgba(0, 0, 0, 0.3);
  padding: 2px 8px;
  border-radius: 4px;
}

.dominant-color-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.dominant-color-hex {
  font-family: monospace;
  font-size: 12px;
  font-weight: 600;
}

.dominant-color-rgb {
  font-family: monospace;
  font-size: 10px;
  color: var(--text-secondary);
}

.save-all-btn {
  width: 100%;
}

.schemes-container {
  min-height: 200px;
}

.schemes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.scheme-card {
  background: var(--background-color);
  border-radius: 12px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 2px solid transparent;
}

.scheme-card:hover {
  background: var(--card-background);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.scheme-card.active {
  border-color: var(--primary-color);
}

.scheme-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.scheme-name-input {
  font-size: 14px;
  font-weight: 600;
  background: transparent;
  border: none;
  color: var(--text-primary);
  outline: none;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.2s ease;
}

.scheme-name-input:hover {
  background: var(--border-color);
}

.scheme-name-input:focus {
  background: white;
  box-shadow: 0 0 0 2px var(--primary-color);
}

.scheme-count {
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
}

.scheme-colors {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-height: 40px;
  align-items: center;
}

.scheme-color {
  position: relative;
  width: 36px;
  height: 36px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.scheme-color:hover {
  transform: scale(1.1);
}

.scheme-color:hover .remove-color-hint {
  opacity: 1;
}

.remove-color-hint {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 700;
  color: white;
  background: rgba(239, 68, 68, 0.8);
  border-radius: 8px;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.scheme-empty {
  font-size: 12px;
  color: var(--text-secondary);
  font-style: italic;
}

.scheme-footer {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.picker-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.picker-container {
  background: var(--card-background);
  border-radius: 16px;
  padding: 24px;
  max-width: 90vw;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.picker-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.picker-header h3 {
  margin: 0;
  font-size: 18px;
}

.picker-header p {
  margin: 0 0 0 16px;
  color: var(--text-secondary);
  font-size: 14px;
  flex: 1;
}

.screenshot-container {
  position: relative;
  display: flex;
  justify-content: center;
  overflow: auto;
  cursor: crosshair;
}

.screenshot-container canvas {
  max-width: 100%;
  height: auto;
  border-radius: 8px;
}

.hover-color-info {
  position: absolute;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  background: var(--card-background);
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  pointer-events: none;
}

.hover-preview {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  border: 2px solid var(--border-color);
}

.hover-values {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-family: monospace;
  font-size: 12px;
}

.toast {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 24px;
  background: var(--text-primary);
  color: white;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  z-index: 2000;
  animation: fadeInUp 0.2s ease;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1500;
}

.modal {
  background: var(--card-background);
  border-radius: 16px;
  padding: 24px;
  min-width: 380px;
  max-width: 90vw;
}

.modal h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
}

.modal p {
  margin: 0 0 16px 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.scheme-selector {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
  max-height: 300px;
  overflow-y: auto;
}

.scheme-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--background-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.scheme-option:hover {
  background: var(--primary-color);
  color: white;
}

.scheme-option.new {
  justify-content: center;
  border: 2px dashed var(--border-color);
  background: transparent;
  font-weight: 500;
}

.scheme-option.new:hover {
  border-color: var(--primary-color);
  background: rgba(99, 102, 241, 0.1);
}

.scheme-option-name {
  font-weight: 500;
}

.scheme-option-count {
  font-size: 12px;
  opacity: 0.7;
}

.selected-colors-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
  padding: 12px;
  background: var(--background-color);
  border-radius: 8px;
}

.selected-color-preview {
  width: 40px;
  height: 40px;
  border-radius: 8px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}

.input {
  width: 100%;
  padding: 10px 14px;
  font-size: 14px;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  outline: none;
  transition: all 0.2s ease;
}

.input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.empty-state {
  padding: 32px 20px;
}

.empty-state-icon {
  font-size: 40px;
  margin-bottom: 12px;
}

.empty-state p {
  margin: 0;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.empty-state .hint {
  margin-top: 8px;
  font-size: 11px;
  opacity: 0.7;
}

@media (max-width: 768px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
