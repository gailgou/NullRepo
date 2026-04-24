import Foundation

struct AppSettings: Codable {
    var fontSize: CGFloat
    var textColorHex: String
    var backgroundColorHex: String
    var opacity: CGFloat
    var autoRefreshEnabled: Bool
    var refreshInterval: TimeInterval
    var selectedMood: MoodTag?
    var windowPosition: CGPoint?
    var windowSize: CGSize
    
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
        self.windowPosition = windowPosition
        self.windowSize = windowSize
    }
}

extension CGPoint: Codable {
    public init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        let x = try container.decode(CGFloat.self, forKey: .x)
        let y = try container.decode(CGFloat.self, forKey: .y)
        self.init(x: x, y: y)
    }
    
    public func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(x, forKey: .x)
        try container.encode(y, forKey: .y)
    }
    
    enum CodingKeys: String, CodingKey {
        case x, y
    }
}

extension CGSize: Codable {
    public init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        let width = try container.decode(CGFloat.self, forKey: .width)
        let height = try container.decode(CGFloat.self, forKey: .height)
        self.init(width: width, height: height)
    }
    
    public func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(width, forKey: .width)
        try container.encode(height, forKey: .height)
    }
    
    enum CodingKeys: String, CodingKey {
        case width, height
    }
}
