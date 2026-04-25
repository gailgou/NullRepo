import React from 'react'
import { useApp } from '@/context/AppContext'
import { useReminder } from '@/hooks/useReminder'
import Sidebar from '@/components/Sidebar'
import NoteWindow from '@/components/NoteWindow'
import TitleBar from '@/components/TitleBar'
import styles from './App.module.css'

const App: React.FC = () => {
  const { state, dispatch } = useApp()
  useReminder()

  const handleCreateNote = () => {
    dispatch({ type: 'CREATE_NOTE' })
  }

  const filteredNotes = state.notes
    .filter((note) => {
      if (state.activeGroupId === null) {
        return note.groupId === null
      }
      return note.groupId === state.activeGroupId
    })
    .sort((a, b) => a.order - b.order)

  return (
    <div className={styles.appContainer}>
      <TitleBar />
      <div className={styles.mainContent}>
        <Sidebar />
        <div className={styles.notesArea}>
          {filteredNotes.length === 0 ? (
            <div className={styles.emptyState}>
              <h2>暂无便签</h2>
              <p>点击下方按钮创建你的第一条便签</p>
              <button className="btn btn-primary" onClick={handleCreateNote}>
                + 新建便签
              </button>
            </div>
          ) : (
            <div className={styles.notesGrid}>
              {filteredNotes.map((note, index) => (
                <NoteWindow
                  key={note.id}
                  note={note}
                  index={index}
                  isActive={state.activeNoteId === note.id}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
