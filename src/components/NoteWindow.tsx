import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Note, NoteStyle } from '@/types'
import { useApp } from '@/context/AppContext'
import { verifyPassword, encryptPassword } from '@/utils'
import styles from './NoteWindow.module.css'
import Toolbar from './Toolbar'
import ReminderModal from './ReminderModal'
import PasswordModal from './PasswordModal'

interface NoteWindowProps {
  note: Note
  index: number
  isActive: boolean
  isDragging: boolean
  onDragStart: (noteId: string) => void
  onDragEnd: (noteId: string, x: number, y: number, containerWidth: number, containerHeight: number) => void
  onDrop: (targetNoteId: string) => void
}

const COLOR_PRESETS = [
  '#fff9c4',
  '#ffecb3',
  '#ffe0b2',
  '#ffccbc',
  '#f8bbd0',
  '#e1bee7',
  '#d1c4e9',
  '#c5cae9',
  '#bbdefb',
  '#b3e5fc',
  '#b2ebf2',
  '#b2dfdb',
  '#c8e6c9',
  '#dcedc8',
  '#f0f4c3',
  '#f5f5f5',
]

const FONT_SIZE_OPTIONS = [12, 14, 16, 18, 20, 24, 28, 32]

const NoteWindow: React.FC<NoteWindowProps> = ({
  note,
  index,
  isActive,
  isDragging: isSortDragging,
  onDragStart,
  onDragEnd,
  onDrop,
}) => {
  const { dispatch } = useApp()
  const [position, setPosition] = useState(note.position)
  const [isPositionDragging, setIsPositionDragging] = useState(false)
  const [dragOffset, setDragOffset] = useState({ x: 0, y: 0 })
  const [isColorPickerOpen, setIsColorPickerOpen] = useState(false)
  const [isReminderModalOpen, setIsReminderModalOpen] = useState(false)
  const [isPasswordModalOpen, setIsPasswordModalOpen] = useState(false)
  const [isUnlockModalOpen, setIsUnlockModalOpen] = useState(false)
  const [showOptions, setShowOptions] = useState(false)
  const [isDropTarget, setIsDropTarget] = useState(false)
  const editorRef = useRef<HTMLDivElement>(null)
  const windowRef = useRef<HTMLDivElement>(null)
  const containerRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    setPosition(note.position)
  }, [note.position])

  useEffect(() => {
    if (!isPositionDragging) return

    const handleMouseMove = (e: MouseEvent) => {
      if (!containerRef.current) {
        containerRef.current = windowRef.current?.closest(`.${styles.floatingContainer}`) as HTMLDivElement || null
        if (!containerRef.current) return
      }

      const containerRect = containerRef.current.getBoundingClientRect()
      const newX = e.clientX - containerRect.left - dragOffset.x
      const newY = e.clientY - containerRect.top - dragOffset.y

      const maxX = containerRect.width - note.size.width
      const maxY = containerRect.height - note.size.height

      setPosition({
        x: Math.max(0, Math.min(maxX, newX)),
        y: Math.max(0, Math.min(maxY, newY)),
      })
    }

    const handleMouseUp = () => {
      if (containerRef.current) {
        const containerRect = containerRef.current.getBoundingClientRect()
        onDragEnd(
          note.id,
          position.x,
          position.y,
          containerRect.width,
          containerRect.height
        )
      }
      setIsPositionDragging(false)
    }

    window.addEventListener('mousemove', handleMouseMove)
    window.addEventListener('mouseup', handleMouseUp)

    return () => {
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('mouseup', handleMouseUp)
    }
  }, [isPositionDragging, dragOffset, note.id, note.size, position, onDragEnd])

  const handleHeaderMouseDown = (e: React.MouseEvent) => {
    if ((e.target as HTMLElement).tagName === 'BUTTON') return
    if ((e.target as HTMLElement).closest('input')) return

    dispatch({ type: 'SET_ACTIVE_NOTE', payload: { id: note.id } })
    setShowOptions(false)

    containerRef.current = windowRef.current?.closest(`.${styles.floatingContainer}`) as HTMLDivElement || null
    if (!containerRef.current) return

    const containerRect = containerRef.current.getBoundingClientRect()
    setDragOffset({
      x: e.clientX - containerRect.left - position.x,
      y: e.clientY - containerRect.top - position.y,
    })
    setIsPositionDragging(true)
  }

  const handleContentBlur = useCallback(() => {
    if (editorRef.current && !note.isLocked) {
      const content = editorRef.current.innerHTML
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: { content },
        },
      })
    }
  }, [note.id, note.isLocked, dispatch])

  const handleTitleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    dispatch({
      type: 'UPDATE_NOTE',
      payload: {
        id: note.id,
        updates: { title: e.target.value },
      },
    })
  }

  const handleStyleChange = (styleUpdates: Partial<NoteStyle>) => {
    dispatch({
      type: 'UPDATE_NOTE',
      payload: {
        id: note.id,
        updates: {
          style: { ...note.style, ...styleUpdates },
        },
      },
    })
  }

  const handleColorChange = (color: string) => {
    handleStyleChange({ backgroundColor: color })
    setIsColorPickerOpen(false)
  }

  const handleDeleteNote = () => {
    if (window.confirm('确定要删除这条便签吗？')) {
      dispatch({ type: 'DELETE_NOTE', payload: { id: note.id } })
    }
    setShowOptions(false)
  }

  const handleEncrypt = (password: string) => {
    encryptPassword(password).then((hash) => {
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: {
            isEncrypted: true,
            passwordHash: hash,
            isLocked: true,
          },
        },
      })
    })
    setIsPasswordModalOpen(false)
  }

  const handleUnlock = async (password: string) => {
    if (note.passwordHash && (await verifyPassword(password, note.passwordHash))) {
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: { isLocked: false },
        },
      })
      setIsUnlockModalOpen(false)
    } else {
      alert('密码错误！')
    }
  }

  const handleLock = () => {
    dispatch({
      type: 'UPDATE_NOTE',
      payload: {
        id: note.id,
        updates: { isLocked: true },
      },
    })
  }

  const handleRemoveEncryption = () => {
    if (window.confirm('确定要移除加密吗？便签将不再受密码保护。')) {
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: {
            isEncrypted: false,
            passwordHash: undefined,
            isLocked: false,
          },
        },
      })
    }
    setShowOptions(false)
  }

  const execCommand = (command: string, value?: string) => {
    if (!editorRef.current || note.isLocked) return
    editorRef.current.focus()
    document.execCommand(command, false, value)
    handleContentBlur()
  }

  const handleHighlight = () => {
    execCommand('hiliteColor', '#ffeb3b')
  }

  const handleUnderline = () => {
    execCommand('underline')
  }

  const handleStrikethrough = () => {
    execCommand('strikeThrough')
  }

  const handleSortDragStart = (e: React.DragEvent) => {
    e.stopPropagation()
    onDragStart(note.id)
    e.dataTransfer.effectAllowed = 'move'
  }

  const handleSortDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDropTarget(true)
  }

  const handleSortDragLeave = (e: React.DragEvent) => {
    e.stopPropagation()
    setIsDropTarget(false)
  }

  const handleSortDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDropTarget(false)
    onDrop(note.id)
  }

  return (
    <>
      <div
        ref={windowRef}
        className={`
          ${styles.noteWindow} 
          ${isActive ? styles.active : ''} 
          ${isPositionDragging ? styles.dragging : ''}
          ${isSortDragging ? styles.sortDragging : ''}
          ${isDropTarget ? styles.dropTarget : ''}
        `}
        style={{
          left: position.x,
          top: position.y,
          backgroundColor: note.style.backgroundColor,
          width: note.size.width,
          height: note.size.height,
        }}
        onClick={() => dispatch({ type: 'SET_ACTIVE_NOTE', payload: { id: note.id } })}
        draggable
        onDragStart={handleSortDragStart}
        onDragOver={handleSortDragOver}
        onDragLeave={handleSortDragLeave}
        onDrop={handleSortDrop}
      >
        <div
          className={styles.noteHeader}
          onMouseDown={handleHeaderMouseDown}
        >
          <div className={styles.dragHandle}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
              <path d="M11 18c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm4-8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm0 8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zM7 10c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm0 8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm4-8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm0-8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm8 8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm0-8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm0 8c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2z" />
            </svg>
          </div>

          <input
            className={styles.noteTitle}
            value={note.title}
            onChange={handleTitleChange}
            placeholder="便签标题"
            style={{
              color: note.style.textColor,
              fontFamily: note.style.fontFamily,
              fontSize: Math.max(note.style.fontSize, 12) * 1.1,
            }}
          />
          <div className={styles.headerActions}>
            {note.reminder.enabled && (
              <div
                className={`${styles.reminderIcon} ${note.reminder.triggered ? styles.triggered : ''}`}
                title={`提醒: ${new Date(note.reminder.datetime).toLocaleString('zh-CN')}`}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z" />
                </svg>
              </div>
            )}
            {note.isEncrypted && (
              <button
                className={styles.lockBtn}
                onClick={(e) => {
                  e.stopPropagation()
                  note.isLocked ? setIsUnlockModalOpen(true) : handleLock()
                }}
                title={note.isLocked ? '已锁定 - 点击解锁' : '已加密 - 点击锁定'}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                  {note.isLocked ? (
                    <path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z" />
                  ) : (
                    <path d="M12 17c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm6-9h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6h1.9c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm0 12H6V10h12v10z" />
                  )}
                </svg>
              </button>
            )}
            <div className={styles.optionsContainer}>
              <button
                className={styles.moreBtn}
                onClick={(e) => {
                  e.stopPropagation()
                  setShowOptions(!showOptions)
                }}
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 8c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm0 2c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm0 6c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z" />
                </svg>
              </button>
              {showOptions && (
                <div className={styles.optionsMenu} onClick={(e) => e.stopPropagation()}>
                  <button className={styles.menuItem} onClick={() => setIsColorPickerOpen(true)}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M20.71 5.63l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-3.12 3.12-1.93-1.91-1.41 1.41 1.42 1.42L3 16.25V21h4.75l8.92-8.92 1.42 1.42 1.41-1.41-1.92-1.92 3.12-3.12c.4-.4.4-1.03.01-1.42zM6.92 19L5 17.08l8.06-8.06 1.92 1.92L6.92 19z" />
                    </svg>
                    背景颜色
                  </button>
                  <button className={styles.menuItem} onClick={() => setIsReminderModalOpen(true)}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z" />
                    </svg>
                    设置提醒
                  </button>
                  {!note.isEncrypted ? (
                    <button className={styles.menuItem} onClick={() => setIsPasswordModalOpen(true)}>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z" />
                      </svg>
                      加密便签
                    </button>
                  ) : (
                    <button className={styles.menuItem} onClick={handleRemoveEncryption}>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12.65 10C11.83 7.67 9.61 6 7 6c-.53 0-1.04.06-1.54.15L12 10.65V10zm5.35 6c-.18 0-.36-.02-.53-.05L13.54 12H17v4zm-6.13-2.35L17.35 21H21v-4h-.54l-3.48-3.48C17.42 13.1 18 11.6 18 10h-2c0 1.12-.38 2.16-1.03 3.02L5.41 4.49 4 5.91l6.59 6.59L6 14.2V18h3.8l2.12-2.12L15.59 19l1.41-1.41-5.13-5.13zM6 16v-1.8l1.8 1.8H6z" />
                      </svg>
                      移除加密
                    </button>
                  )}
                  <div className={styles.menuDivider} />
                  <button className={`${styles.menuItem} ${styles.deleteItem}`} onClick={handleDeleteNote}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z" />
                    </svg>
                    删除便签
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        <Toolbar
          style={note.style}
          onStyleChange={handleStyleChange}
          onHighlight={handleHighlight}
          onUnderline={handleUnderline}
          onStrikethrough={handleStrikethrough}
          disabled={note.isLocked}
          fontSizeOptions={FONT_SIZE_OPTIONS}
        />

        <div className={styles.noteContent}>
          {note.isLocked ? (
            <div className={styles.lockedContent} onClick={() => setIsUnlockModalOpen(true)}>
              <svg width="48" height="48" viewBox="0 0 24 24" fill="currentColor">
                <path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z" />
              </svg>
              <p>便签已加密</p>
              <p className={styles.unlockHint}>点击解锁</p>
            </div>
          ) : (
            <div
              ref={editorRef}
              className={styles.noteEditor}
              contentEditable={!note.isLocked}
              onBlur={handleContentBlur}
              dangerouslySetInnerHTML={{ __html: note.content || '' }}
              style={{
                color: note.style.textColor,
                fontFamily: note.style.fontFamily,
                fontSize: note.style.fontSize,
              }}
              data-placeholder="在此输入便签内容..."
            />
          )}
        </div>

        <div className={styles.noteFooter}>
          <span className={styles.noteDate}>
            {new Date(note.updatedAt).toLocaleDateString('zh-CN', {
              month: 'short',
              day: 'numeric',
              hour: '2-digit',
              minute: '2-digit',
            })}
          </span>
          <span className={styles.noteIndex}>#{index + 1}</span>
        </div>
      </div>

      {isColorPickerOpen && (
        <div className={styles.colorPickerOverlay} onClick={() => setIsColorPickerOpen(false)}>
          <div className={styles.colorPicker} onClick={(e) => e.stopPropagation()}>
            <div className={styles.colorPickerTitle}>选择背景颜色</div>
            <div className={styles.colorGrid}>
              {COLOR_PRESETS.map((color) => (
                <button
                  key={color}
                  className={styles.colorOption}
                  style={{
                    backgroundColor: color,
                    boxShadow:
                      note.style.backgroundColor === color
                        ? '0 0 0 2px var(--primary-color)'
                        : 'none',
                  }}
                  onClick={() => handleColorChange(color)}
                />
              ))}
            </div>
          </div>
        </div>
      )}

      {isReminderModalOpen && (
        <ReminderModal
          note={note}
          onClose={() => setIsReminderModalOpen(false)}
        />
      )}

      {isPasswordModalOpen && (
        <PasswordModal
          mode="set"
          onClose={() => setIsPasswordModalOpen(false)}
          onSubmit={handleEncrypt}
        />
      )}

      {isUnlockModalOpen && (
        <PasswordModal
          mode="unlock"
          onClose={() => setIsUnlockModalOpen(false)}
          onSubmit={handleUnlock}
        />
      )}
    </>
  )
}

export default NoteWindow
