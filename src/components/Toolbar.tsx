import React, { useState } from 'react'
import { NoteStyle } from '@/types'
import styles from './Toolbar.module.css'

interface ToolbarProps {
  style: NoteStyle
  onStyleChange: (updates: Partial<NoteStyle>) => void
  onHighlight: () => void
  onUnderline: () => void
  onStrikethrough: () => void
  disabled: boolean
  fontSizeOptions: number[]
}

const TEXT_COLORS = [
  '#1a1a1a',
  '#424242',
  '#757575',
  '#f44336',
  '#e91e63',
  '#9c27b0',
  '#673ab7',
  '#3f51b5',
  '#2196f3',
  '#03a9f4',
  '#00bcd4',
  '#009688',
  '#4caf50',
  '#8bc34a',
  '#cddc39',
  '#ffeb3b',
  '#ffc107',
  '#ff9800',
  '#ff5722',
]

const Toolbar: React.FC<ToolbarProps> = ({
  style,
  onStyleChange,
  onHighlight,
  onUnderline,
  onStrikethrough,
  disabled,
  fontSizeOptions,
}) => {
  const [showTextColors, setShowTextColors] = useState(false)

  return (
    <div className={`${styles.toolbar} ${disabled ? styles.disabled : ''}`}>
      <div className={styles.toolbarGroup}>
        <select
          className={styles.select}
          value={style.fontSize}
          onChange={(e) => onStyleChange({ fontSize: Number(e.target.value) })}
          disabled={disabled}
        >
          {fontSizeOptions.map((size) => (
            <option key={size} value={size}>
              {size}px
            </option>
          ))}
        </select>
      </div>

      <div className={styles.divider} />

      <div className={styles.toolbarGroup}>
        <div className={styles.colorPickerWrapper}>
          <button
            className={styles.toolButton}
            onClick={() => setShowTextColors(!showTextColors)}
            disabled={disabled}
            title="文字颜色"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <path d="M11 2L5.5 16h2.25l1.12-3h6.25l1.12 3h2.25L13 2h-2zm-1.38 9L12 5.67 14.38 11H9.62z" />
            </svg>
            <div
              className={styles.colorIndicator}
              style={{ backgroundColor: style.textColor }}
            />
          </button>
          {showTextColors && (
            <div
              className={styles.colorDropdown}
              onClick={(e) => e.stopPropagation()}
            >
              <div className={styles.colorGrid}>
                {TEXT_COLORS.map((color) => (
                  <button
                    key={color}
                    className={styles.colorOption}
                    style={{
                      backgroundColor: color,
                      boxShadow:
                        style.textColor === color
                          ? '0 0 0 2px var(--primary-color)'
                          : 'none',
                    }}
                    onClick={() => {
                      onStyleChange({ textColor: color })
                      setShowTextColors(false)
                    }}
                  />
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <div className={styles.divider} />

      <div className={styles.toolbarGroup}>
        <button
          className={styles.toolButton}
          onClick={onHighlight}
          disabled={disabled}
          title="高亮"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M17.75 7L14 3.25l-10 10V17h3.75l10-10zm2.96-2.96c.39-.39.39-1.02 0-1.41L18.37.29c-.39-.39-1.02-.39-1.41 0L15 2.25 18.75 6l1.96-1.96z" />
            <path d="M2 20h20v4H2z" fillOpacity="0.3" />
          </svg>
        </button>
        <button
          className={styles.toolButton}
          onClick={onUnderline}
          disabled={disabled}
          title="下划线"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 17c3.31 0 6-2.69 6-6V3h-2.5v8c0 1.93-1.57 3.5-3.5 3.5S8.5 12.93 8.5 11V3H6v8c0 3.31 2.69 6 6 6zm-7 2v2h14v-2H5z" />
          </svg>
        </button>
        <button
          className={styles.toolButton}
          onClick={onStrikethrough}
          disabled={disabled}
          title="删除线"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M10 19h4v-3h-4v3zM5 4v3h5v3h4V7h5V4H5zM3 14h18v-2H3v2z" />
          </svg>
        </button>
      </div>
    </div>
  )
}

export default Toolbar
