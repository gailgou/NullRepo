import React, { useState, useRef, useEffect } from 'react'
import { Group } from '@/types'
import styles from './CreateNoteModal.module.css'

interface CreateNoteModalProps {
  groups: Group[]
  onClose: () => void
  onConfirm: (groupId: string | null) => void
}

const CreateNoteModal: React.FC<CreateNoteModalProps> = ({ groups, onClose, onConfirm }) => {
  const [selectedGroupId, setSelectedGroupId] = useState<string | null>(null)
  const firstOptionRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    firstOptionRef.current?.focus()
  }, [])

  const handleConfirm = () => {
    onConfirm(selectedGroupId)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      onClose()
    }
    if (e.key === 'Enter') {
      handleConfirm()
    }
  }

  return (
    <div className={styles.overlay} onClick={onClose} onKeyDown={handleKeyDown} tabIndex={0}>
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div className={styles.header}>
          <h3 className={styles.title}>新建便签</h3>
          <button className={styles.closeBtn} onClick={onClose}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" />
            </svg>
          </button>
        </div>

        <div className={styles.content}>
          <p className={styles.description}>选择要将便签放入的分组</p>
          
          <div className={styles.groupList}>
            <button
              ref={firstOptionRef}
              className={`${styles.groupOption} ${selectedGroupId === null ? styles.selected : ''}`}
              onClick={() => setSelectedGroupId(null)}
            >
              <div className={styles.groupIcon} style={{ backgroundColor: '#666' }} />
              <span className={styles.groupName}>未分类</span>
            </button>

            {groups.map((group) => (
              <button
                key={group.id}
                className={`${styles.groupOption} ${selectedGroupId === group.id ? styles.selected : ''}`}
                onClick={() => setSelectedGroupId(group.id)}
              >
                <div
                  className={styles.groupIcon}
                  style={{ backgroundColor: group.color }}
                />
                <span className={styles.groupName}>{group.name}</span>
              </button>
            ))}
          </div>
        </div>

        <div className={styles.footer}>
          <button className="btn btn-secondary" onClick={onClose}>
            取消
          </button>
          <button className="btn btn-primary" onClick={handleConfirm}>
            创建便签
          </button>
        </div>
      </div>
    </div>
  )
}

export default CreateNoteModal
