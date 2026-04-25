import { useEffect, useRef } from 'react'
import { useApp } from '@/context/AppContext'

export function useReminder() {
  const { state, dispatch } = useApp()
  const checkedNotesRef = useRef<Set<string>>(new Set())

  useEffect(() => {
    const checkReminders = () => {
      const now = new Date()

      state.notes.forEach((note) => {
        if (
          note.reminder.enabled &&
          note.reminder.datetime &&
          !note.reminder.triggered
        ) {
          const reminderTime = new Date(note.reminder.datetime)

          if (now >= reminderTime) {
            if (!checkedNotesRef.current.has(note.id)) {
              checkedNotesRef.current.add(note.id)

              if (typeof window !== 'undefined' && (window as any).electronAPI) {
                (window as any).electronAPI.showReminder(
                  note.id,
                  note.title,
                  note.content
                )
              }

              dispatch({
                type: 'UPDATE_NOTE',
                payload: {
                  id: note.id,
                  updates: {
                    reminder: {
                      ...note.reminder,
                      triggered: true,
                    },
                  },
                },
              })
            }
          }
        }
      })
    }

    const interval = setInterval(checkReminders, 1000)
    checkReminders()

    return () => clearInterval(interval)
  }, [state.notes, dispatch])
}

export function useNoteSnapping() {
  const snapToEdge = (
    x: number,
    y: number,
    width: number,
    height: number,
    screenWidth: number,
    screenHeight: number,
    snapThreshold: number = 20
  ): { x: number; y: number } => {
    let newX = x
    let newY = y

    if (x <= snapThreshold) {
      newX = 0
    } else if (x + width >= screenWidth - snapThreshold) {
      newX = screenWidth - width
    }

    if (y <= snapThreshold) {
      newY = 0
    } else if (y + height >= screenHeight - snapThreshold) {
      newY = screenHeight - height
    }

    return { x: newX, y: newY }
  }

  return { snapToEdge }
}
