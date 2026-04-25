import React, { useState, useEffect } from 'react'
import { Note } from '@/types'
import { useApp } from '@/context/AppContext'
import styles from './ReminderModal.module.css'

interface ReminderModalProps {
  note: Note
  onClose: () => void
}

const ReminderModal: React.FC<ReminderModalProps> = ({ note, onClose }) => {
  const { dispatch } = useApp()
  const [enabled, setEnabled] = useState(note.reminder.enabled)
  const [date, setDate] = useState('')
  const [time, setTime] = useState('')

  useEffect(() => {
    if (note.reminder.datetime) {
      const dt = new Date(note.reminder.datetime)
      const year = dt.getFullYear()
      const month = String(dt.getMonth() + 1).padStart(2, '0')
      const day = String(dt.getDate()).padStart(2, '0')
      const hours = String(dt.getHours()).padStart(2, '0')
      const minutes = String(dt.getMinutes()).padStart(2, '0')

      setDate(`${year}-${month}-${day}`)
      setTime(`${hours}:${minutes}`)
    } else {
      const now = new Date()
      now.setMinutes(now.getMinutes() + 30)
      const year = now.getFullYear()
      const month = String(now.getMonth() + 1).padStart(2, '0')
      const day = String(now.getDate()).padStart(2, '0')
      const hours = String(now.getHours()).padStart(2, '0')
      const minutes = String(now.getMinutes()).padStart(2, '0')

      setDate(`${year}-${month}-${day}`)
      setTime(`${hours}:${minutes}`)
    }
  }, [note.reminder.datetime])

  const handleSave = () => {
    if (enabled && date && time) {
      const datetime = new Date(`${date}T${time}`)
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: {
            reminder: {
              enabled: true,
              datetime: datetime.toISOString(),
              triggered: false,
            },
          },
        },
      })
    } else {
      dispatch({
        type: 'UPDATE_NOTE',
        payload: {
          id: note.id,
          updates: {
            reminder: {
              enabled: false,
              datetime: '',
              triggered: false,
            },
          },
        },
      })
    }
    onClose()
  }

  const handleRemove = () => {
    dispatch({
      type: 'UPDATE_NOTE',
      payload: {
        id: note.id,
        updates: {
          reminder: {
            enabled: false,
            datetime: '',
            triggered: false,
          },
        },
      },
    })
    onClose()
  }

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div className={styles.header}>
          <h3 className={styles.title}>设置提醒</h3>
          <button className={styles.closeBtn} onClick={onClose}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" />
            </svg>
          </button>
        </div>

        <div className={styles.content}>
          <label className={styles.label}>
            <input
              type="checkbox"
              checked={enabled}
              onChange={(e) => setEnabled(e.target.checked)}
              className={styles.checkbox}
            />
            <span>启用提醒</span>
          </label>

          {enabled && (
            <div className={styles.datetimeSection}>
              <div className={styles.formGroup}>
                <label className={styles.formLabel}>日期</label>
                <input
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="input"
                />
              </div>
              <div className={styles.formGroup}>
                <label className={styles.formLabel}>时间</label>
                <input
                  type="time"
                  value={time}
                  onChange={(e) => setTime(e.target.value)}
                  className="input"
                  step="60"
                />
              </div>
            </div>
          )}

          {note.reminder.enabled && (
            <div className={styles.currentReminder}>
              <span className={styles.currentLabel}>当前提醒:</span>
              <span className={styles.currentValue}>
                {new Date(note.reminder.datetime).toLocaleString('zh-CN', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric',
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </span>
              {note.reminder.triggered && (
                <span className={styles.triggeredBadge}>已触发</span>
              )}
            </div>
          )}
        </div>

        <div className={styles.footer}>
          {note.reminder.enabled && (
            <button className="btn btn-danger" onClick={handleRemove}>
              移除提醒
            </button>
          )}
          <div className={styles.footerRight}>
            <button className="btn btn-secondary" onClick={onClose}>
              取消
            </button>
            <button className="btn btn-primary" onClick={handleSave}>
              保存
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ReminderModal
