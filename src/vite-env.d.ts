declare module '*.module.css' {
  const classes: { [key: string]: string }
  export default classes
}

declare module '*.css' {
  const content: string
  export default content
}

declare module '*.svg' {
  const content: string
  export default content
}

interface Window {
  electronAPI: {
    store: {
      get: (key: string) => Promise<any>
      set: (key: string, value: any) => Promise<void>
      delete: (key: string) => Promise<void>
      clear: () => Promise<void>
    }
    getScreenSize: () => Promise<{ width: number; height: number }>
    showReminder: (noteId: string, title: string, content: string) => void
    closeReminder: (noteId: string) => void
    minimizeWindow: () => void
    maximizeWindow: () => void
    closeWindow: () => void
  }
}
