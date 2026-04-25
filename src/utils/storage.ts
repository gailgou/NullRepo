import type { Color, ColorScheme, ImageColorResult } from '../types'
import { createColor } from '../utils/color'

const STORAGE_KEYS = {
  SAVED_COLORS: 'colorpicker_saved_colors',
  COLOR_SCHEMES: 'colorpicker_color_schemes',
  IMAGE_RESULTS: 'colorpicker_image_results'
}

export function getSavedColors(): Color[] {
  const data = localStorage.getItem(STORAGE_KEYS.SAVED_COLORS)
  return data ? JSON.parse(data) : []
}

export function saveColor(color: Color): void {
  const colors = getSavedColors()
  colors.unshift(color)
  localStorage.setItem(STORAGE_KEYS.SAVED_COLORS, JSON.stringify(colors))
}

export function deleteColor(colorId: string): void {
  const colors = getSavedColors().filter(c => c.id !== colorId)
  localStorage.setItem(STORAGE_KEYS.SAVED_COLORS, JSON.stringify(colors))
}

export function getColorSchemes(): ColorScheme[] {
  const data = localStorage.getItem(STORAGE_KEYS.COLOR_SCHEMES)
  return data ? JSON.parse(data) : []
}

export function saveColorScheme(scheme: ColorScheme): void {
  const schemes = getColorSchemes()
  const index = schemes.findIndex(s => s.id === scheme.id)
  if (index >= 0) {
    schemes[index] = { ...scheme, updatedAt: Date.now() }
  } else {
    schemes.unshift(scheme)
  }
  localStorage.setItem(STORAGE_KEYS.COLOR_SCHEMES, JSON.stringify(schemes))
}

export function deleteColorScheme(schemeId: string): void {
  const schemes = getColorSchemes().filter(s => s.id !== schemeId)
  localStorage.setItem(STORAGE_KEYS.COLOR_SCHEMES, JSON.stringify(schemes))
}

export function addColorToScheme(schemeId: string, color: Color): void {
  const schemes = getColorSchemes()
  const scheme = schemes.find(s => s.id === schemeId)
  if (scheme) {
    if (!scheme.colors.find(c => c.hex === color.hex)) {
      scheme.colors.push(color)
      scheme.updatedAt = Date.now()
      localStorage.setItem(STORAGE_KEYS.COLOR_SCHEMES, JSON.stringify(schemes))
    }
  }
}

export function removeColorFromScheme(schemeId: string, colorId: string): void {
  const schemes = getColorSchemes()
  const scheme = schemes.find(s => s.id === schemeId)
  if (scheme) {
    scheme.colors = scheme.colors.filter(c => c.id !== colorId)
    scheme.updatedAt = Date.now()
    localStorage.setItem(STORAGE_KEYS.COLOR_SCHEMES, JSON.stringify(schemes))
  }
}

export function exportSchemesToJson(): string {
  const schemes = getColorSchemes()
  const colors = getSavedColors()
  return JSON.stringify({
    exportedAt: new Date().toISOString(),
    colorSchemes: schemes,
    savedColors: colors
  }, null, 2)
}

export function extractColorsFromImage(imagePath: string): Promise<ImageColorResult> {
  return new Promise((resolve, reject) => {
    const img = new Image()
    img.crossOrigin = 'anonymous'
    
    img.onload = () => {
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')
      if (!ctx) {
        reject(new Error('Failed to get canvas context'))
        return
      }

      const maxSize = 200
      const scale = Math.min(maxSize / img.width, maxSize / img.height, 1)
      const width = Math.floor(img.width * scale)
      const height = Math.floor(img.height * scale)

      canvas.width = width
      canvas.height = height
      ctx.drawImage(img, 0, 0, width, height)

      const imageData = ctx.getImageData(0, 0, width, height)
      const colorCounts: Map<string, { count: number; rgb: { r: number; g: number; b: number; a: number } }> = new Map()

      const step = Math.max(1, Math.floor((width * height) / 5000))
      
      for (let i = 0; i < imageData.data.length; i += 4 * step) {
        const r = imageData.data[i]
        const g = imageData.data[i + 1]
        const b = imageData.data[i + 2]
        const a = imageData.data[i + 3]
        
        if (a < 200) continue

        const key = `${Math.round(r / 10) * 10},${Math.round(g / 10) * 10},${Math.round(b / 10) * 10}`
        
        if (colorCounts.has(key)) {
          const existing = colorCounts.get(key)!
          existing.count++
        } else {
          colorCounts.set(key, {
            count: 1,
            rgb: { r, g, b, a }
          })
        }
      }

      const sortedColors = Array.from(colorCounts.entries())
        .sort((a, b) => b[1].count - a[1].count)
        .slice(0, 50)
        .map(([_, value]) => createColor(
          `#${[value.rgb.r, value.rgb.g, value.rgb.b].map(x => x.toString(16).padStart(2, '0')).join('')}`,
          value.rgb
        ))

      const dominantColors = sortedColors.slice(0, 5)

      resolve({
        imagePath,
        dominantColors,
        allColors: sortedColors
      })
    }

    img.onerror = () => {
      reject(new Error('Failed to load image'))
    }

    img.src = imagePath
  })
}
