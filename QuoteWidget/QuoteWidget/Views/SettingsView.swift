import SwiftUI

struct SettingsView: View {
    @EnvironmentObject var storage: QuoteStorage
    @EnvironmentObject var windowManager: WindowManager
    @Environment(\.presentationMode) var presentationMode
    
    @State private var textColor: Color = .white
    @State private var backgroundColor: Color = .black.opacity(0.8)
    @State private var showColorPicker = false
    
    private var settings: AppSettings {
        storage.settings
    }
    
    var body: some View {
        Form {
            Section(header: Text("显示设置")) {
                HStack {
                    Text("字体大小")
                    Spacer()
                    Slider(value: Binding(
                        get: { settings.fontSize },
                        set: { 
                            storage.settings.fontSize = $0
                            storage.saveSettings()
                        }
                    ), in: 12...36, step: 1)
                    Text("\(Int(settings.fontSize))pt")
                        .frame(width: 50, alignment: .trailing)
                }
                
                HStack {
                    Text("文字颜色")
                    Spacer()
                    ColorPicker("", selection: Binding(
                        get: { Color(hex: settings.textColorHex) ?? .white },
                        set: {
                            storage.settings.textColorHex = $0.toHex() ?? "#FFFFFF"
                            storage.saveSettings()
                        }
                    ))
                    .labelsHidden()
                }
                
                HStack {
                    Text("背景颜色")
                    Spacer()
                    ColorPicker("", selection: Binding(
                        get: { Color(hex: settings.backgroundColorHex) ?? .black.opacity(0.8) },
                        set: {
                            storage.settings.backgroundColorHex = $0.toHex() ?? "#1E1E1E"
                            storage.saveSettings()
                        }
                    ))
                    .labelsHidden()
                }
                
                HStack {
                    Text("透明度")
                    Spacer()
                    Slider(value: Binding(
                        get: { settings.opacity },
                        set: { 
                            storage.settings.opacity = $0
                            storage.saveSettings()
                        }
                    ), in: 0.5...1.0, step: 0.05)
                    Text("\(Int(settings.opacity * 100))%")
                        .frame(width: 50, alignment: .trailing)
                }
            }
            
            Section(header: Text("轮播设置")) {
                Toggle("自动刷新", isOn: Binding(
                    get: { settings.autoRefreshEnabled },
                    set: {
                        storage.settings.autoRefreshEnabled = $0
                        storage.saveSettings()
                        windowManager.refreshTimer()
                    }
                ))
                
                if settings.autoRefreshEnabled {
                    HStack {
                        Text("刷新间隔")
                        Spacer()
                        VStack {
                            Slider(value: Binding(
                                get: { settings.refreshInterval },
                                set: {
                                    storage.settings.refreshInterval = $0
                                    storage.saveSettings()
                                    windowManager.refreshTimer()
                                }
                            ), in: 1...3600, step: 1)
                            
                            HStack {
                                if settings.refreshInterval < 60 {
                                    Text("\(Int(settings.refreshInterval)) 秒")
                                } else if settings.refreshInterval < 3600 {
                                    Text("\(Int(settings.refreshInterval / 60)) 分钟")
                                } else {
                                    Text("\(Int(settings.refreshInterval / 3600)) 小时")
                                }
                            }
                            .font(.caption)
                            .foregroundColor(.secondary)
                        }
                        .frame(width: 200)
                    }
                }
            }
            
            Section(header: Text("心情筛选")) {
                MoodSelectorView(selectedMood: Binding(
                    get: { settings.selectedMood },
                    set: {
                        storage.settings.selectedMood = $0
                        storage.saveSettings()
                        windowManager.nextQuote()
                    }
                ))
            }
            
            Section(header: Text("预览")) {
                QuotePreviewView()
                    .environmentObject(storage)
                    .environmentObject(windowManager)
                    .frame(height: 150)
            }
        }
        .formStyle(.grouped)
        .padding()
        .frame(width: 500, height: 600)
    }
}

struct QuotePreviewView: View {
    @EnvironmentObject var storage: QuoteStorage
    @EnvironmentObject var windowManager: WindowManager
    
    private var settings: AppSettings {
        storage.settings
    }
    
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 12)
                .fill(Color(hex: settings.backgroundColorHex) ?? .black.opacity(0.8))
                .opacity(settings.opacity)
            
            VStack(alignment: .leading, spacing: 8) {
                if let quote = windowManager.currentQuote {
                    Text("\"")
                        .font(.system(size: settings.fontSize * 1.2, weight: .bold))
                        .foregroundColor(Color(hex: settings.textColorHex)?.opacity(0.5) ?? .white.opacity(0.5))
                    
                    Text(quote.text)
                        .font(.system(size: settings.fontSize * 0.8, weight: .medium))
                        .foregroundColor(Color(hex: settings.textColorHex) ?? .white)
                        .lineLimit(2)
                    
                    if let author = quote.author {
                        Text("—— \(author)")
                            .font(.system(size: settings.fontSize * 0.6))
                            .foregroundColor(Color(hex: settings.textColorHex)?.opacity(0.7) ?? .white.opacity(0.7))
                            .frame(maxWidth: .infinity, alignment: .trailing)
                    }
                }
            }
            .padding(16)
        }
    }
}

extension Color {
    func toHex() -> String? {
        let nsColor = NSColor(self)
        guard let rgb = nsColor.usingColorSpace(.deviceRGB) else {
            return nil
        }
        
        let r = Int(round(rgb.redComponent * 255))
        let g = Int(round(rgb.greenComponent * 255))
        let b = Int(round(rgb.blueComponent * 255))
        let a = Int(round(rgb.alphaComponent * 255))
        
        if a < 255 {
            return String(format: "#%02X%02X%02X%02X", a, r, g, b)
        } else {
            return String(format: "#%02X%02X%02X", r, g, b)
        }
    }
}
