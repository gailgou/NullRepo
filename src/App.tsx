import React, { useState, useCallback } from 'react'
import { useApp } from '@/context/AppContext'
import { useReminder, useNoteSnapping } from '@/hooks/useReminder'
import Sidebar from '@/components/Sidebar'
import NoteWindow from '@/components/NoteWindow'
import TitleBar from '@/components/TitleBar'
import CreateNoteModal from '@/components/CreateNoteModal'
import styles from './App.module.css'

const App: React.FC = () => {
  const { state, dispatch } = useApp()
  useReminder()
  const { snapToEdge } = useNoteSnapping()
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [draggedNoteId, setDraggedNoteId] = useState<string | null>(null)

  const handleCreateNote = useCallback(() => {
    setShowCreateModal(true)
  }, [])

  const handleConfirmCreateNote = useCallback((groupId: string | null) => {
    dispatch({ type: 'CREATE_NOTE', payload: { groupId } })
    setShowCreateModal(false)
  }, [dispatch])

  const filteredNotes = state.notes
    .filter((note) => {
      if (state.activeGroupId === null) {
        return note.groupId === null
      }
      return note.groupId === state.activeGroupId
    })
    .sort((a, b) => a.order - b.order)

  const handleDragStart = (noteId: string) => {
    setDraggedNoteId(noteId)
  }

  const handleDragEnd = (noteId: string, finalX: number, finalY: number, containerWidth: number, containerHeight: number) => {
    const snapped = snapToEdge(finalX, finalY, 300, 350, containerWidth, containerHeight)
    
    dispatch({
      type: 'UPDATE_NOTE',
      payload: {
        id: noteId,
        updates: {
          position: { x: snapped.x, y: snapped.y },
        },
      },
    })
    
    setDraggedNoteId(null)
  }

  const handleNoteDrop = (targetNoteId: string) => {
    if (!draggedNoteId || draggedNoteId === targetNoteId) return
    
    const draggedIndex = filteredNotes.findIndex(n => n.id === draggedNoteId)
    const targetIndex = filteredNotes.findIndex(n => n.id === targetNoteId)
    
    if (draggedIndex !== -1 && targetIndex !== -1) {
      dispatch({
        type: 'REORDER_NOTES',
        payload: { fromIndex: draggedIndex, toIndex: targetIndex },
      })
    }
    
    setDraggedNoteId(null)
  }

  return (
    <div className={styles.appContainer}>
      <TitleBar />
      <div className={styles.mainContent}>
        <Sidebar onCreateNote={handleCreateNote} />
        <div className={styles.notesArea}>
          {filteredNotes.length === 0 ? (
            <div className={styles.emptyState}>
              <h2>暂无便签</h2>
              <p>点击左侧"新建便签"按钮创建你的第一条便签</p>
              <button className="btn btn-primary" onClick={handleCreateNote}>
                + 新建便签
              </button>
            </div>
          ) : (
            <div className={styles.floatingContainer}>
              {filteredNotes.map((note, index) => (
                <NoteWindow
                  key={note.id}
                  note={note}
                  index={index}
                  isActive={state.activeNoteId === note.id}
                  onDragStart={handleDragStart}
                  onDragEnd={handleDragEnd}
                  onDrop={handleNoteDrop}
                  isDragging={draggedNoteId === note.id}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {showCreateModal && (
        <CreateNoteModal
          groups={state.groups}
          onClose={() => setShowCreateModal(false)}
          onConfirm={handleConfirmCreateNote}
        />
      )}
    </div>
  )
}

export default App
