import Foundation

struct AppSettings: Codable {
    var fontSize: CGFloat
    var textColorHex: String
    var backgroundColorHex: String
    var opacity: CGFloat
    var autoRefreshEnabled: Bool
    var refreshInterval: TimeInterval
    var selectedMood: MoodTag?
    var windowPosition: CodablePoint?
    var windowSize: CodableSize
    
    init(
        fontSize: CGFloat = 18,
        textColorHex: String = "#FFFFFF",
        backgroundColorHex: String = "#1E1E1E",
        opacity: CGFloat = 0.9,
        autoRefreshEnabled: Bool = true,
        refreshInterval: TimeInterval = 60,
        selectedMood: MoodTag? = nil,
        windowPosition: CGPoint? = nil,
        windowSize: CGSize = CGSize(width: 400, height: 200)
    ) {
        self.fontSize = fontSize
        self.textColorHex = textColorHex
        self.backgroundColorHex = backgroundColorHex
        self.opacity = opacity
        self.autoRefreshEnabled = autoRefreshEnabled
        self.refreshInterval = refreshInterval
        self.selectedMood = selectedMood
        self.windowPosition = windowPosition.map { CodablePoint(from: $0) }
        self.windowSize = CodableSize(from: windowSize)
    }
    
    var cgWindowPosition: CGPoint? {
        get { windowPosition?.toCGPoint() }
        set { windowPosition = newValue.map { CodablePoint(from: $0) } }
    }
    
    var cgWindowSize: CGSize {
        get { windowSize.toCGSize() }
        set { windowSize = CodableSize(from: newValue) }
    }
}

struct CodablePoint: Codable {
    let x: CGFloat
    let y: CGFloat
    
    init(from point: CGPoint) {
        self.x = point.x
        self.y = point.y
    }
    
    func toCGPoint() -> CGPoint {
        return CGPoint(x: x, y: y)
    }
}

struct CodableSize: Codable {
    let width: CGFloat
    let height: CGFloat
    
    init(from size: CGSize) {
        self.width = size.width
        self.height = size.height
    }
    
    func toCGSize() -> CGSize {
        return CGSize(width: width, height: height)
    }
}
