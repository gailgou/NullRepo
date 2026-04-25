import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react'
import { AppState, Note, Group } from '@/types'
import {
  getDefaultAppState,
  createDefaultNote,
  createDefaultGroup,
  saveAppState,
  loadAppState,
} from '@/utils'

type Action =
  | { type: 'SET_STATE'; payload: AppState }
  | { type: 'CREATE_NOTE'; payload?: { groupId?: string | null } }
  | { type: 'UPDATE_NOTE'; payload: { id: string; updates: Partial<Note> } }
  | { type: 'DELETE_NOTE'; payload: { id: string } }
  | { type: 'SET_ACTIVE_NOTE'; payload: { id: string | null } }
  | { type: 'CREATE_GROUP' }
  | { type: 'UPDATE_GROUP'; payload: { id: string; updates: Partial<Group> } }
  | { type: 'DELETE_GROUP'; payload: { id: string } }
  | { type: 'SET_ACTIVE_GROUP'; payload: { id: string | null } }
  | { type: 'TOGGLE_SIDEBAR' }
  | { type: 'REORDER_NOTES'; payload: { fromIndex: number; toIndex: number } }
  | { type: 'REORDER_GROUPS'; payload: { fromIndex: number; toIndex: number } }

const initialState: AppState = getDefaultAppState()

const AppContext = createContext<{
  state: AppState
  dispatch: React.Dispatch<Action>
} | null>(null)

function appReducer(state: AppState, action: Action): AppState {
  switch (action.type) {
    case 'SET_STATE':
      return action.payload

    case 'CREATE_NOTE': {
      const groupId = action.payload?.groupId ?? state.activeGroupId
      const maxOrder = state.notes
        .filter((n) => n.groupId === groupId)
        .reduce((max, n) => Math.max(max, n.order), -1)
      const newNote = createDefaultNote(groupId, maxOrder + 1)
      return {
        ...state,
        notes: [...state.notes, newNote],
        activeNoteId: newNote.id,
      }
    }

    case 'UPDATE_NOTE': {
      return {
        ...state,
        notes: state.notes.map((note) =>
          note.id === action.payload.id
            ? {
                ...note,
                ...action.payload.updates,
                updatedAt: new Date().toISOString(),
              }
            : note
        ),
      }
    }

    case 'DELETE_NOTE': {
      const newNotes = state.notes.filter((n) => n.id !== action.payload.id)
      return {
        ...state,
        notes: newNotes,
        activeNoteId:
          state.activeNoteId === action.payload.id
            ? newNotes.length > 0
              ? newNotes[newNotes.length - 1].id
              : null
            : state.activeNoteId,
      }
    }

    case 'SET_ACTIVE_NOTE':
      return { ...state, activeNoteId: action.payload.id }

    case 'CREATE_GROUP': {
      const maxOrder = state.groups.reduce((max, g) => Math.max(max, g.order), -1)
      const newGroup = createDefaultGroup(maxOrder + 1)
      return {
        ...state,
        groups: [...state.groups, newGroup],
        activeGroupId: newGroup.id,
      }
    }

    case 'UPDATE_GROUP':
      return {
        ...state,
        groups: state.groups.map((group) =>
          group.id === action.payload.id
            ? { ...group, ...action.payload.updates }
            : group
        ),
      }

    case 'DELETE_GROUP': {
      const newGroups = state.groups.filter((g) => g.id !== action.payload.id)
      const newNotes = state.notes.map((n) =>
        n.groupId === action.payload.id ? { ...n, groupId: null } : n
      )
      return {
        ...state,
        groups: newGroups,
        notes: newNotes,
        activeGroupId:
          state.activeGroupId === action.payload.id ? null : state.activeGroupId,
      }
    }

    case 'SET_ACTIVE_GROUP':
      return { ...state, activeGroupId: action.payload.id }

    case 'TOGGLE_SIDEBAR':
      return { ...state, isSidebarOpen: !state.isSidebarOpen }

    case 'REORDER_NOTES': {
      const { fromIndex, toIndex } = action.payload
      const filteredNotes = state.notes
        .filter((n) => n.groupId === state.activeGroupId)
        .sort((a, b) => a.order - b.order)
      
      if (fromIndex < 0 || fromIndex >= filteredNotes.length) return state
      if (toIndex < 0 || toIndex >= filteredNotes.length) return state

      const [movedNote] = filteredNotes.splice(fromIndex, 1)
      filteredNotes.splice(toIndex, 0, movedNote)

      const updatedNotes = filteredNotes.map((note, index) => ({
        ...note,
        order: index,
      }))

      const otherNotes = state.notes.filter((n) => n.groupId !== state.activeGroupId)

      return {
        ...state,
        notes: [...otherNotes, ...updatedNotes],
      }
    }

    case 'REORDER_GROUPS': {
      const { fromIndex, toIndex } = action.payload
      const groups = [...state.groups]
      const [movedGroup] = groups.splice(fromIndex, 1)
      groups.splice(toIndex, 0, movedGroup)

      const updatedGroups = groups.map((group, index) => ({
        ...group,
        order: index,
      }))

      return {
        ...state,
        groups: updatedGroups,
      }
    }

    default:
      return state
  }
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(appReducer, initialState)
  const [isLoaded, setIsLoaded] = React.useState(false)

  useEffect(() => {
    async function loadData() {
      const savedState = await loadAppState()
      dispatch({ type: 'SET_STATE', payload: savedState })
      setIsLoaded(true)
    }
    loadData()
  }, [])

  useEffect(() => {
    if (isLoaded) {
      saveAppState(state)
    }
  }, [state, isLoaded])

  return (
    <AppContext.Provider value={{ state, dispatch }}>
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error('useApp must be used within an AppProvider')
  }
  return context
}
