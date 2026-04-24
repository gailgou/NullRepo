import Foundation

struct Quote: Codable, Identifiable, Equatable {
    let id: UUID
    var text: String
    var author: String?
    var tags: [MoodTag]
    var isCustom: Bool
    
    init(id: UUID = UUID(), text: String, author: String? = nil, tags: [MoodTag] = [], isCustom: Bool = false) {
        self.id = id
        self.text = text
        self.author = author
        self.tags = tags
        self.isCustom = isCustom
    }
    
    static func == (lhs: Quote, rhs: Quote) -> Bool {
        return lhs.id == rhs.id
    }
}

enum MoodTag: String, Codable, CaseIterable, Identifiable {
    case happy = "开心"
    case sad = "伤感"
    case inspiring = "励志"
    case calm = "平静"
    case romantic = "浪漫"
    case funny = "搞笑"
    case thinking = "思考"
    case energetic = "活力"
    
    var id: String { rawValue }
    
    var icon: String {
        switch self {
        case .happy: return "😊"
        case .sad: return "😢"
        case .inspiring: return "💪"
        case .calm: return "🧘"
        case .romantic: return "💕"
        case .funny: return "😂"
        case .thinking: return "🤔"
        case .energetic: return "⚡"
        }
    }
    
    var color: String {
        switch self {
        case .happy: return "#FFD700"
        case .sad: return "#6B7280"
        case .inspiring: return "#EF4444"
        case .calm: return "#3B82F6"
        case .romantic: return "#EC4899"
        case .funny: return "#F59E0B"
        case .thinking: return "#8B5CF6"
        case .energetic: return "#10B981"
        }
    }
}
