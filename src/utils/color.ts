import type { RGBColor, Color, ColorScheme } from '../types'

export function rgbToHex(r: number, g: number, b: number): string {
  return '#' + [r, g, b].map(x => {
    const hex = x.toString(16)
    return hex.length === 1 ? '0' + hex : hex
  }).join('').toUpperCase()
}

export function hexToRgb(hex: string): RGBColor | null {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
  return result ? {
    r: parseInt(result[1], 16),
    g: parseInt(result[2], 16),
    b: parseInt(result[3], 16),
    a: 255
  } : null
}

export function createColor(hex: string, rgb: RGBColor, name?: string): Color {
  return {
    id: generateId(),
    hex: hex.toUpperCase(),
    rgb,
    name,
    createdAt: Date.now()
  }
}

export function createColorScheme(name: string, colors: Color[] = []): ColorScheme {
  return {
    id: generateId(),
    name,
    colors,
    createdAt: Date.now(),
    updatedAt: Date.now()
  }
}

export function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).substr(2)
}

export function getLuminance(r: number, g: number, b: number): number {
  const [rs, gs, bs] = [r, g, b].map(c => {
    c /= 255
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)
  })
  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs
}

export function isLightColor(r: number, g: number, b: number): boolean {
  return getLuminance(r, g, b) > 0.5
}

export function getContrastColor(hex: string): string {
  const rgb = hexToRgb(hex)
  if (!rgb) return '#000000'
  return isLightColor(rgb.r, rgb.g, rgb.b) ? '#000000' : '#FFFFFF'
}

export function copyToClipboard(text: string): Promise<boolean> {
  return navigator.clipboard.writeText(text).then(() => true).catch(() => false)
}
