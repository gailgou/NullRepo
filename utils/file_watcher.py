import threading
from pathlib import Path
from typing import Callable, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

class OrderFileHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable, target_file: Path):
        self.callback = callback
        self.target_file = target_file
        self._last_modified = 0
    
    def on_modified(self, event):
        if isinstance(event, FileModifiedEvent):
            if Path(event.src_path).resolve() == self.target_file.resolve():
                try:
                    current_mtime = self.target_file.stat().st_mtime
                    if current_mtime != self._last_modified:
                        self._last_modified = current_mtime
                        self.callback()
                except (OSError, FileNotFoundError):
                    pass

class FileWatcher:
    def __init__(self, target_file: Path, callback: Callable):
        self.target_file = target_file
        self.callback = callback
        self.observer: Optional[Observer] = None
        self.handler: Optional[OrderFileHandler] = None
        self._lock = threading.Lock()
    
    def start(self):
        with self._lock:
            if self.observer and self.observer.is_alive():
                return
            
            self.target_file.parent.mkdir(parents=True, exist_ok=True)
            if not self.target_file.exists():
                self.target_file.write_text("[]")
            
            self.handler = OrderFileHandler(self.callback, self.target_file)
            self.observer = Observer()
            self.observer.schedule(
                self.handler,
                str(self.target_file.parent),
                recursive=False
            )
            self.observer.start()
    
    def stop(self):
        with self._lock:
            if self.observer:
                self.observer.stop()
                self.observer.join()
                self.observer = None
                self.handler = None
    
    def is_running(self) -> bool:
        return self.observer is not None and self.observer.is_alive()
