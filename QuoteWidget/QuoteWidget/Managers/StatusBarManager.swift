import Foundation
import AppKit
import Combine

class StatusBarManager: NSObject, ObservableObject {
    static let shared = StatusBarManager()
    
    private var statusItem: NSStatusItem?
    private var settingsWindow: NSWindow?
    private var quoteManagerWindow: NSWindow?
    private var cancellables = Set<AnyCancellable>()
    
    private let windowManager = WindowManager.shared
    private let storage = QuoteStorage.shared
    
    private init() {}
    
    func setup() {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        
        if let button = statusItem?.button {
            button.image = NSImage(systemSymbolName: "quote.bubble", accessibilityDescription: "Quote Widget")
            button.image?.isTemplate = true
        }
        
        setupMenu()
        
        storage.objectWillChange
            .sink { [weak self] _ in
                DispatchQueue.main.async {
                    self?.setupMenu()
                }
            }
            .store(in: &cancellables)
    }
    
    private func setupMenu() {
        let menu = NSMenu()
        
        if let currentQuote = windowManager.currentQuote {
            let quoteItem = NSMenuItem(title: "\"\(currentQuote.text)\"", action: nil, keyEquivalent: "")
            quoteItem.isEnabled = false
            menu.addItem(quoteItem)
            
            if let author = currentQuote.author, !author.isEmpty {
                let authorItem = NSMenuItem(title: "—— \(author)", action: nil, keyEquivalent: "")
                authorItem.isEnabled = false
                menu.addItem(authorItem)
            }
            
            menu.addItem(.separator())
        }
        
        let nextItem = NSMenuItem(title: "下一条", action: #selector(nextQuote), keyEquivalent: "n")
        nextItem.target = self
        menu.addItem(nextItem)
        
        let autoRefreshTitle = windowManager.isAutoRefreshing ? "暂停自动轮播" : "开始自动轮播"
        let autoRefreshItem = NSMenuItem(title: autoRefreshTitle, action: #selector(toggleAutoRefresh), keyEquivalent: "p")
        autoRefreshItem.target = self
        menu.addItem(autoRefreshItem)
        
        menu.addItem(.separator())
        
        let moodMenu = NSMenu()
        let allMoodItem = NSMenuItem(title: "全部", action: #selector(selectMood(_:)), keyEquivalent: "")
        allMoodItem.tag = -1
        allMoodItem.target = self
        allMoodItem.state = storage.settings.selectedMood == nil ? .on : .off
        moodMenu.addItem(allMoodItem)
        
        for (index, mood) in MoodTag.allCases.enumerated() {
            let item = NSMenuItem(title: "\(mood.icon) \(mood.rawValue)", action: #selector(selectMood(_:)), keyEquivalent: "")
            item.tag = index
            item.target = self
            item.state = storage.settings.selectedMood == mood ? .on : .off
            moodMenu.addItem(item)
        }
        
        let moodMenuItem = NSMenuItem(title: "选择心情", action: nil, keyEquivalent: "")
        moodMenuItem.submenu = moodMenu
        menu.addItem(moodMenuItem)
        
        menu.addItem(.separator())
        
        let settingsItem = NSMenuItem(title: "设置...", action: #selector(openSettings), keyEquivalent: ",")
        settingsItem.target = self
        menu.addItem(settingsItem)
        
        let manageItem = NSMenuItem(title: "管理语录...", action: #selector(openQuoteManager), keyEquivalent: "m")
        manageItem.target = self
        menu.addItem(manageItem)
        
        menu.addItem(.separator())
        
        let quitItem = NSMenuItem(title: "退出", action: #selector(quit), keyEquivalent: "q")
        quitItem.target = self
        menu.addItem(quitItem)
        
        statusItem?.menu = menu
    }
    
    @objc private func nextQuote() {
        windowManager.nextQuote()
        setupMenu()
    }
    
    @objc private func toggleAutoRefresh() {
        windowManager.toggleAutoRefresh()
        setupMenu()
    }
    
    @objc private func selectMood(_ sender: NSMenuItem) {
        if sender.tag == -1 {
            storage.settings.selectedMood = nil
        } else {
            storage.settings.selectedMood = MoodTag.allCases[sender.tag]
        }
        storage.saveSettings()
        windowManager.nextQuote()
        setupMenu()
    }
    
    @objc private func openSettings() {
        if settingsWindow == nil {
            let settingsView = SettingsView()
                .environmentObject(storage)
                .environmentObject(windowManager)
            
            let window = NSWindow(
                contentRect: NSRect(x: 0, y: 0, width: 500, height: 600),
                styleMask: [.titled, .closable, .resizable],
                backing: .buffered,
                defer: false
            )
            window.center()
            window.title = "设置"
            window.contentView = NSHostingView(rootView: settingsView)
            window.isReleasedWhenClosed = false
            window.delegate = self
            settingsWindow = window
        }
        
        settingsWindow?.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
    }
    
    @objc private func openQuoteManager() {
        if quoteManagerWindow == nil {
            let managerView = QuoteManagerView()
                .environmentObject(storage)
            
            let window = NSWindow(
                contentRect: NSRect(x: 0, y: 0, width: 700, height: 500),
                styleMask: [.titled, .closable, .resizable, .miniaturizable],
                backing: .buffered,
                defer: false
            )
            window.center()
            window.title = "语录管理"
            window.contentView = NSHostingView(rootView: managerView)
            window.isReleasedWhenClosed = false
            window.delegate = self
            quoteManagerWindow = window
        }
        
        quoteManagerWindow?.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
    }
    
    @objc private func quit() {
        NSApplication.shared.terminate(nil)
    }
}

extension StatusBarManager: NSWindowDelegate {
    func windowWillClose(_ notification: Notification) {
        if let window = notification.object as? NSWindow {
            if window === settingsWindow {
                settingsWindow = nil
            } else if window === quoteManagerWindow {
                quoteManagerWindow = nil
            }
        }
    }
}
