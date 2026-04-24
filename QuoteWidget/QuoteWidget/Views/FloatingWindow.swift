import Foundation
import AppKit
import SwiftUI

class FloatingWindow: NSWindow {
    private var initialLocation: NSPoint?
    
    init(contentRect: NSRect) {
        super.init(
            contentRect: contentRect,
            styleMask: [.borderless, .utilityWindow, .hudWindow],
            backing: .buffered,
            defer: false
        )
        
        setupWindow()
    }
    
    private func setupWindow() {
        isMovableByWindowBackground = true
        level = .floating
        collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary]
        backgroundColor = .clear
        hasShadow = true
        ignoresMouseEvents = false
        isOpaque = false
    }
    
    override var canBecomeKey: Bool {
        return true
    }
    
    override var canBecomeMain: Bool {
        return true
    }
}

class FloatingWindowController: NSWindowController {
    convenience init() {
        let storage = QuoteStorage.shared
        let settings = storage.settings
        
        let windowSize = settings.cgWindowSize
        let screenRect = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1920, height: 1080)
        
        var windowRect: NSRect
        if let savedPosition = settings.cgWindowPosition {
            windowRect = NSRect(
                x: savedPosition.x,
                y: savedPosition.y,
                width: windowSize.width,
                height: windowSize.height
            )
        } else {
            windowRect = NSRect(
                x: screenRect.midX - windowSize.width / 2,
                y: screenRect.midY - windowSize.height / 2,
                width: windowSize.width,
                height: windowSize.height
            )
        }
        
        let window = FloatingWindow(contentRect: windowRect)
        self.init(window: window)
        
        let contentView = QuoteCardView()
            .environmentObject(WindowManager.shared)
            .environmentObject(storage)
        
        window.contentView = NSHostingView(rootView: contentView)
        
        NotificationCenter.default.addObserver(
            self,
            selector: #selector(windowDidMove),
            name: NSWindow.didMoveNotification,
            object: window
        )
        
        NotificationCenter.default.addObserver(
            self,
            selector: #selector(windowDidResize),
            name: NSWindow.didResizeNotification,
            object: window
        )
    }
    
    @objc private func windowDidMove() {
        guard let window = window else { return }
        let storage = QuoteStorage.shared
        storage.settings.cgWindowPosition = window.frame.origin
        storage.saveSettings()
    }
    
    @objc private func windowDidResize() {
        guard let window = window else { return }
        let storage = QuoteStorage.shared
        storage.settings.cgWindowSize = window.frame.size
        storage.saveSettings()
    }
    
    func showWindow() {
        window?.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
    }
}
