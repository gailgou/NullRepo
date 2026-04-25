import React from 'react'
import { useApp } from '@/context/AppContext'
import styles from './TitleBar.module.css'

const TitleBar: React.FC = () => {
  const { dispatch } = useApp()

  const handleMinimize = () => {
    if (typeof window !== 'undefined' && (window as any).electronAPI) {
      (window as any).electronAPI.minimizeWindow()
    }
  }

  const handleMaximize = () => {
    if (typeof window !== 'undefined' && (window as any).electronAPI) {
      (window as any).electronAPI.maximizeWindow()
    }
  }

  const handleClose = () => {
    if (typeof window !== 'undefined' && (window as any).electronAPI) {
      (window as any).electronAPI.closeWindow()
    }
  }

  const handleToggleSidebar = () => {
    dispatch({ type: 'TOGGLE_SIDEBAR' })
  }

  return (
    <div className={styles.titleBar}>
      <div className={styles.titleBarLeft}>
        <button className={styles.menuButton} onClick={handleToggleSidebar}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z" />
          </svg>
        </button>
        <span className={styles.title}>桌面便签贴</span>
      </div>
      <div className={styles.titleBarRight}>
        <button className={styles.windowButton} onClick={handleMinimize}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 13H5v-2h14v2z" />
          </svg>
        </button>
        <button className={styles.windowButton} onClick={handleMaximize}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 5v14H5V5h14m0-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z" />
          </svg>
        </button>
        <button className={`${styles.windowButton} ${styles.closeButton}`} onClick={handleClose}>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
            <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" />
          </svg>
        </button>
      </div>
    </div>
  )
}

export default TitleBar
