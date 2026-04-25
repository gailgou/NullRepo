import React, { useState, useRef } from 'react'
import { useApp } from '@/context/AppContext'
import styles from './Sidebar.module.css'

interface SidebarProps {
  onCreateNote?: () => void
}

const Sidebar: React.FC<SidebarProps> = ({ onCreateNote }) => {
  const { state, dispatch } = useApp()
  const [editingGroupId, setEditingGroupId] = useState<string | null>(null)
  const [editingGroupName, setEditingGroupName] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)
  const [draggedGroupIndex, setDraggedGroupIndex] = useState<number | null>(null)

  const handleCreateNote = () => {
    if (onCreateNote) {
      onCreateNote()
    } else {
      dispatch({ type: 'CREATE_NOTE' })
    }
  }

  const handleCreateGroup = () => {
    dispatch({ type: 'CREATE_GROUP' })
  }

  const handleSelectGroup = (groupId: string | null) => {
    dispatch({ type: 'SET_ACTIVE_GROUP', payload: { id: groupId } })
  }

  const handleStartEditGroup = (groupId: string, name: string, e: React.MouseEvent) => {
    e.stopPropagation()
    setEditingGroupId(groupId)
    setEditingGroupName(name)
    setTimeout(() => {
      inputRef.current?.focus()
      inputRef.current?.select()
    }, 0)
  }

  const handleSaveGroupName = () => {
    if (editingGroupId && editingGroupName.trim()) {
      dispatch({
        type: 'UPDATE_GROUP',
        payload: {
          id: editingGroupId,
          updates: { name: editingGroupName.trim() },
        },
      })
    }
    setEditingGroupId(null)
    setEditingGroupName('')
  }

  const handleDeleteGroup = (groupId: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (window.confirm('确定要删除此分组吗？分组内的便签将移至"未分类"。')) {
      dispatch({ type: 'DELETE_GROUP', payload: { id: groupId } })
    }
  }

  const handleDragStart = (index: number) => {
    setDraggedGroupIndex(index)
  }

  const handleDragOver = (e: React.DragEvent, index: number) => {
    e.preventDefault()
    if (draggedGroupIndex === null || draggedGroupIndex === index) return

    dispatch({
      type: 'REORDER_GROUPS',
      payload: { fromIndex: draggedGroupIndex, toIndex: index },
    })
    setDraggedGroupIndex(index)
  }

  const handleDragEnd = () => {
    setDraggedGroupIndex(null)
  }

  const sortedGroups = [...state.groups].sort((a, b) => a.order - b.order)
  const ungroupedCount = state.notes.filter((n) => n.groupId === null).length

  return (
    <div className={`${styles.sidebar} ${state.isSidebarOpen ? '' : styles.closed}`}>
      <div className={styles.sidebarHeader}>
        <button className={styles.createNoteBtn} onClick={handleCreateNote}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z" />
          </svg>
          新建便签
        </button>
      </div>

      <div className={styles.sidebarContent}>
        <div
          className={`${styles.groupItem} ${state.activeGroupId === null ? styles.active : ''}`}
          onClick={() => handleSelectGroup(null)}
        >
          <div className={styles.groupIcon} style={{ backgroundColor: '#666' }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V5h14v14z" />
            </svg>
          </div>
          <span className={styles.groupName}>未分类</span>
          <span className={styles.groupCount}>{ungroupedCount}</span>
        </div>

        <div className={styles.groupSection}>
          <div className={styles.groupSectionHeader}>
            <span>分组</span>
            <button className={styles.addGroupBtn} onClick={handleCreateGroup} title="新建分组">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z" />
              </svg>
            </button>
          </div>

          <div className={styles.groupList}>
            {sortedGroups.map((group, index) => {
              const noteCount = state.notes.filter((n) => n.groupId === group.id).length
              const isDragging = draggedGroupIndex === index

              return (
                <div
                  key={group.id}
                  className={`${styles.groupItem} ${state.activeGroupId === group.id ? styles.active : ''} ${isDragging ? styles.dragging : ''}`}
                  onClick={() => handleSelectGroup(group.id)}
                  draggable
                  onDragStart={() => handleDragStart(index)}
                  onDragOver={(e) => handleDragOver(e, index)}
                  onDragEnd={handleDragEnd}
                >
                  <div
                    className={styles.groupIcon}
                    style={{ backgroundColor: group.color }}
                  />
                  {editingGroupId === group.id ? (
                    <input
                      ref={inputRef}
                      className={styles.groupNameInput}
                      value={editingGroupName}
                      onChange={(e) => setEditingGroupName(e.target.value)}
                      onBlur={handleSaveGroupName}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') handleSaveGroupName()
                        if (e.key === 'Escape') setEditingGroupId(null)
                      }}
                      onClick={(e) => e.stopPropagation()}
                    />
                  ) : (
                    <span className={styles.groupName}>{group.name}</span>
                  )}
                  <span className={styles.groupCount}>{noteCount}</span>
                  {editingGroupId !== group.id && (
                    <div className={styles.groupActions}>
                      <button
                        className={styles.groupActionBtn}
                        onClick={(e) => handleStartEditGroup(group.id, group.name, e)}
                        title="重命名"
                      >
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z" />
                        </svg>
                      </button>
                      <button
                        className={`${styles.groupActionBtn} ${styles.deleteBtn}`}
                        onClick={(e) => handleDeleteGroup(group.id, e)}
                        title="删除分组"
                      >
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z" />
                        </svg>
                      </button>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Sidebar
