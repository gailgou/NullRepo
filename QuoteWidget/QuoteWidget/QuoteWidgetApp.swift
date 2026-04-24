import SwiftUI
import AppKit

@main
struct QuoteWidgetApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) var appDelegate
    
    var body: some Scene {
        Settings {
            EmptyView()
        }
    }
}

class AppDelegate: NSObject, NSApplicationDelegate {
    private var windowController: FloatingWindowController?
    private let statusBarManager = StatusBarManager.shared
    
    func applicationDidFinishLaunching(_ notification: Notification) {
        statusBarManager.setup()
        
        windowController = FloatingWindowController()
        windowController?.showWindow()
        
        NSApp.setActivationPolicy(.accessory)
    }
    
    func applicationWillTerminate(_ notification: Notification) {
    }
}

struct ContentView: View {
    var body: some View {
        EmptyView()
    }
}
