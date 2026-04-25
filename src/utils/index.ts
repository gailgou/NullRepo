import { Note, Group, AppState } from '@/types'
import { v4 as uuidv4 } from 'uuid'

const STORAGE_KEY = 'stickynote-app-state'

export const generateId = (): string => uuidv4()

export const createDefaultNote = (groupId: string | null = null, order: number = 0): Note => {
  return {
    id: generateId(),
    title: '新建便签',
    content: '',
    groupId,
    style: {
      fontSize: 16,
      fontFamily: 'system-ui, sans-serif',
      textColor: '#1a1a1a',
      backgroundColor: '#fff9c4',
    },
    highlights: [],
    isEncrypted: false,
    isLocked: false,
    reminder: {
      enabled: false,
      datetime: '',
      triggered: false,
    },
    position: { x: 100, y: 100 },
    size: { width: 300, height: 350 },
    order,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  }
}

export const createDefaultGroup = (order: number = 0): Group => {
  const colors = ['#ff9800', '#4caf50', '#2196f3', '#9c27b0', '#f44336']
  return {
    id: generateId(),
    name: '新分组',
    color: colors[Math.floor(Math.random() * colors.length)],
    order,
    createdAt: new Date().toISOString(),
  }
}

export const getDefaultAppState = (): AppState => {
  return {
    notes: [],
    groups: [],
    activeNoteId: null,
    activeGroupId: null,
    isSidebarOpen: true,
  }
}

export const encryptPassword = async (password: string): Promise<string> => {
  const encoder = new TextEncoder()
  const data = encoder.encode(password)
  const hashBuffer = await crypto.subtle.digest('SHA-256', data)
  const hashArray = Array.from(new Uint8Array(hashBuffer))
  return hashArray.map((b) => b.toString(16).padStart(2, '0')).join('')
}

export const verifyPassword = async (password: string, hash: string): Promise<boolean> => {
  const inputHash = await encryptPassword(password)
  return inputHash === hash
}

const hasElectronAPI = (): boolean => {
  return typeof window !== 'undefined' && !!(window as any).electronAPI
}

const loadFromLocalStorage = (): AppState => {
  const stored = localStorage.getItem(STORAGE_KEY)
  if (stored) {
    return JSON.parse(stored)
  }
  return getDefaultAppState()
}

const saveToLocalStorage = (state: AppState): void => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
}

export const loadAppState = async (): Promise<AppState> => {
  if (!hasElectronAPI()) {
    return loadFromLocalStorage()
  }

  try {
    const stored = await (window as any).electronAPI.store.get(STORAGE_KEY)
    if (stored) {
      return typeof stored === 'string' ? JSON.parse(stored) : stored
    }
    return getDefaultAppState()
  } catch (error) {
    console.warn('electron-store 加载失败，回退到 localStorage:', error)
    return loadFromLocalStorage()
  }
}

export const saveAppState = async (state: AppState): Promise<void> => {
  const serialized = JSON.stringify(state)
  
  if (!hasElectronAPI()) {
    saveToLocalStorage(state)
    return
  }

  try {
    await (window as any).electronAPI.store.set(STORAGE_KEY, serialized)
  } catch (error) {
    console.warn('electron-store 保存失败，回退到 localStorage:', error)
    saveToLocalStorage(state)
  }
}
