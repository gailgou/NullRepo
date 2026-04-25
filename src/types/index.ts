export interface NoteStyle {
  fontSize: number
  fontFamily: string
  textColor: string
  backgroundColor: string
}

export interface HighlightRange {
  start: number
  end: number
  type: 'highlight' | 'underline' | 'strikethrough'
  color?: string
}

export interface Reminder {
  enabled: boolean
  datetime: string
  triggered: boolean
}

export interface Note {
  id: string
  title: string
  content: string
  groupId: string | null
  style: NoteStyle
  highlights: HighlightRange[]
  isEncrypted: boolean
  passwordHash?: string
  isLocked: boolean
  reminder: Reminder
  position: { x: number; y: number }
  size: { width: number; height: number }
  order: number
  createdAt: string
  updatedAt: string
}

export interface Group {
  id: string
  name: string
  color: string
  order: number
  createdAt: string
}

export interface AppState {
  notes: Note[]
  groups: Group[]
  activeNoteId: string | null
  activeGroupId: string | null
  isSidebarOpen: boolean
}
