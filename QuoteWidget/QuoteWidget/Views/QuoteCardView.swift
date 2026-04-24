import SwiftUI
import AppKit

struct QuoteCardView: View {
    @EnvironmentObject var windowManager: WindowManager
    @EnvironmentObject var storage: QuoteStorage
    
    @State private var isHovering = false
    @State private var showControls = false
    
    private var settings: AppSettings {
        storage.settings
    }
    
    private var textColor: Color {
        Color(hex: settings.textColorHex) ?? .white
    }
    
    private var backgroundColor: Color {
        Color(hex: settings.backgroundColorHex) ?? .black.opacity(0.8)
    }
    
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 16)
                .fill(backgroundColor)
                .opacity(settings.opacity)
                .shadow(radius: isHovering ? 12 : 8)
                .animation(.easeInOut, value: isHovering)
            
            VStack(alignment: .leading, spacing: 12) {
                if let quote = windowManager.currentQuote {
                    Text("\"")
                        .font(.system(size: settings.fontSize * 1.5, weight: .bold))
                        .foregroundColor(textColor.opacity(0.5))
                        .padding(.top, 8)
                    
                    Text(quote.text)
                        .font(.system(size: settings.fontSize, weight: .medium, design: .default))
                        .foregroundColor(textColor)
                        .lineLimit(nil)
                        .multilineTextAlignment(.leading)
                        .fixedSize(horizontal: false, vertical: true)
                        .transition(.opacity.combined(with: .scale).animation(.easeInOut(duration: 0.3)))
                    
                    if let author = quote.author, !author.isEmpty {
                        Text("—— \(author)")
                            .font(.system(size: settings.fontSize * 0.8))
                            .foregroundColor(textColor.opacity(0.7))
                            .frame(maxWidth: .infinity, alignment: .trailing)
                    }
                    
                    if !quote.tags.isEmpty {
                        HStack(spacing: 6) {
                            ForEach(quote.tags, id: \.self) { tag in
                                Text("\(tag.icon) \(tag.rawValue)")
                                    .font(.system(size: settings.fontSize * 0.65, weight: .medium))
                                    .padding(.horizontal, 8)
                                    .padding(.vertical, 4)
                                    .background(Color(hex: tag.color)?.opacity(0.3) ?? Color.gray.opacity(0.3))
                                    .cornerRadius(8)
                            }
                        }
                        .padding(.top, 4)
                    }
                    
                    Spacer()
                    
                    HStack(spacing: 16) {
                        Button(action: {
                            windowManager.nextQuote()
                        }) {
                            Image(systemName: "arrow.right.circle.fill")
                                .font(.system(size: 20))
                                .foregroundColor(textColor)
                                .opacity(isHovering ? 1 : 0)
                        }
                        .buttonStyle(PlainButtonStyle())
                        .help("下一条")
                        
                        Button(action: {
                            windowManager.toggleAutoRefresh()
                        }) {
                            Image(systemName: windowManager.isAutoRefreshing ? "pause.circle.fill" : "play.circle.fill")
                                .font(.system(size: 20))
                                .foregroundColor(textColor)
                                .opacity(isHovering ? 1 : 0)
                        }
                        .buttonStyle(PlainButtonStyle())
                        .help(windowManager.isAutoRefreshing ? "暂停" : "播放")
                        
                        Spacer()
                        
                        if let selectedMood = settings.selectedMood {
                            Text("\(selectedMood.icon) \(selectedMood.rawValue)")
                                .font(.system(size: settings.fontSize * 0.7))
                                .foregroundColor(textColor.opacity(0.6))
                        }
                        
                        if windowManager.isAutoRefreshing {
                            Text("自动刷新中")
                                .font(.system(size: settings.fontSize * 0.6))
                                .foregroundColor(textColor.opacity(0.5))
                        }
                    }
                    .animation(.easeInOut, value: isHovering)
                } else {
                    Text("暂无语录")
                        .font(.system(size: settings.fontSize))
                        .foregroundColor(textColor.opacity(0.5))
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                }
            }
            .padding(20)
        }
        .onHover { hovering in
            isHovering = hovering
        }
        .gesture(
            DragGesture(minimumDistance: 0)
                .onEnded { value in
                    if value.translation.width < 50 && abs(value.translation.height) < 50 {
                        windowManager.nextQuote()
                    }
                }
        )
        .frame(minWidth: 300, minHeight: 150)
    }
}

extension Color {
    init?(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        guard Scanner(string: hex).scanHexInt64(&int) else {
            return nil
        }
        
        let a, r, g, b: UInt64
        switch hex.count {
        case 3:
            (a, r, g, b) = (255, (int >> 8) * 17, (int >> 4 & 0xF) * 17, (int & 0xF) * 17)
        case 6:
            (a, r, g, b) = (255, int >> 16, int >> 8 & 0xFF, int & 0xFF)
        case 8:
            (a, r, g, b) = (int >> 24, int >> 16 & 0xFF, int >> 8 & 0xFF, int & 0xFF)
        default:
            return nil
        }
        
        self.init(
            .sRGB,
            red: Double(r) / 255,
            green: Double(g) / 255,
            blue: Double(b) / 255,
            opacity: Double(a) / 255
        )
    }
}
