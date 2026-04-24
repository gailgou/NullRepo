import Foundation
import Combine

class QuoteStorage: ObservableObject {
    static let shared = QuoteStorage()
    
    @Published var quotes: [Quote] = []
    @Published var settings: AppSettings
    
    private let fileManager = FileManager.default
    private var quotesFileURL: URL?
    private var settingsFileURL: URL?
    
    private init() {
        self.settings = AppSettings()
        setupFileURLs()
        loadQuotes()
        loadSettings()
    }
    
    private func setupFileURLs() {
        guard let appSupportDir = fileManager.urls(for: .applicationSupportDirectory, in: .userDomainMask).first else {
            return
        }
        
        let appDir = appSupportDir.appendingPathComponent("QuoteWidget", isDirectory: true)
        
        do {
            try fileManager.createDirectory(at: appDir, withIntermediateDirectories: true)
            quotesFileURL = appDir.appendingPathComponent("quotes.json")
            settingsFileURL = appDir.appendingPathComponent("settings.json")
        } catch {
            print("Error creating app directory: \(error)")
        }
    }
    
    private func loadQuotes() {
        if let url = quotesFileURL, fileManager.fileExists(atPath: url.path) {
            do {
                let data = try Data(contentsOf: url)
                quotes = try JSONDecoder().decode([Quote].self, from: data)
                return
            } catch {
                print("Error loading quotes: \(error)")
            }
        }
        
        loadDefaultQuotes()
    }
    
    private func loadDefaultQuotes() {
        quotes = [
            Quote(text: "生活不止眼前的苟且，还有诗和远方。", author: "高晓松", tags: [.inspiring, .calm], isCustom: false),
            Quote(text: "每一个不曾起舞的日子，都是对生命的辜负。", author: "尼采", tags: [.inspiring, .energetic], isCustom: false),
            Quote(text: "人生就像一盒巧克力，你永远不知道下一块会是什么味道。", author: "阿甘正传", tags: [.thinking, .calm], isCustom: false),
            Quote(text: "明天又是新的一天。", author: "飘", tags: [.happy, .energetic], isCustom: false),
            Quote(text: "世界上只有一种真正的英雄主义，那就是认清生活的真相后依然热爱生活。", author: "罗曼·罗兰", tags: [.inspiring, .thinking], isCustom: false),
            Quote(text: "愿你出走半生，归来仍是少年。", author: "未知", tags: [.romantic, .calm], isCustom: false),
            Quote(text: "不乱于心，不困于情，不畏将来，不念过往。", author: "丰子恺", tags: [.calm, .thinking], isCustom: false),
            Quote(text: "人生没有白走的路，每一步都算数。", author: "李宗盛", tags: [.inspiring, .thinking], isCustom: false),
            Quote(text: "你若盛开，蝴蝶自来。", author: "佚名", tags: [.romantic, .calm], isCustom: false),
            Quote(text: "生活就是这样，痛并快乐着。", author: "佚名", tags: [.thinking, .calm], isCustom: false),
            Quote(text: "今天的努力是为了明天的自己。", author: "佚名", tags: [.inspiring, .energetic], isCustom: false),
            Quote(text: "保持热爱，奔赴山海。", author: "佚名", tags: [.energetic, .inspiring], isCustom: false),
            Quote(text: "知足且上进，温柔而坚定。", author: "佚名", tags: [.calm, .inspiring], isCustom: false),
            Quote(text: "万事胜意。", author: "佚名", tags: [.happy, .romantic], isCustom: false),
            Quote(text: "慢慢来，谁还没有一个努力的过程。", author: "佚名", tags: [.calm, .inspiring], isCustom: false),
            Quote(text: "别慌，月亮也正在大海某处迷茫。", author: "佚名", tags: [.sad, .calm], isCustom: false),
            Quote(text: "热爱漫无边际，生活自有分寸。", author: "佚名", tags: [.happy, .thinking], isCustom: false),
            Quote(text: "把快乐放进重点反复背诵。", author: "佚名", tags: [.happy, .funny], isCustom: false),
            Quote(text: "生活原本沉闷，但跑起来就有风。", author: "佚名", tags: [.energetic, .inspiring], isCustom: false),
            Quote(text: "温柔半两，从容一生。", author: "佚名", tags: [.calm, .romantic], isCustom: false),
        ]
        saveQuotes()
    }
    
    func saveQuotes() {
        guard let url = quotesFileURL else { return }
        
        do {
            let data = try JSONEncoder().encode(quotes)
            try data.write(to: url)
        } catch {
            print("Error saving quotes: \(error)")
        }
    }
    
    func addQuote(_ quote: Quote) {
        quotes.append(quote)
        saveQuotes()
    }
    
    func updateQuote(_ quote: Quote) {
        if let index = quotes.firstIndex(where: { $0.id == quote.id }) {
            quotes[index] = quote
            saveQuotes()
        }
    }
    
    func deleteQuote(_ quote: Quote) {
        quotes.removeAll { $0.id == quote.id }
        saveQuotes()
    }
    
    func importQuotes(from text: String, tags: [MoodTag] = []) {
        let lines = text.components(separatedBy: .newlines)
            .map { $0.trimmingCharacters(in: .whitespaces) }
            .filter { !$0.isEmpty }
        
        for line in lines {
            let quote = Quote(text: line, tags: tags, isCustom: true)
            addQuote(quote)
        }
    }
    
    func getRandomQuote(forMood mood: MoodTag? = nil) -> Quote? {
        var filteredQuotes = quotes
        
        if let mood = mood {
            filteredQuotes = quotes.filter { $0.tags.contains(mood) }
            if filteredQuotes.isEmpty {
                filteredQuotes = quotes
            }
        }
        
        return filteredQuotes.randomElement()
    }
    
    private func loadSettings() {
        guard let url = settingsFileURL, fileManager.fileExists(atPath: url.path) else {
            return
        }
        
        do {
            let data = try Data(contentsOf: url)
            settings = try JSONDecoder().decode(AppSettings.self, from: data)
        } catch {
            print("Error loading settings: \(error)")
        }
    }
    
    func saveSettings() {
        guard let url = settingsFileURL else { return }
        
        do {
            let data = try JSONEncoder().encode(settings)
            try data.write(to: url)
        } catch {
            print("Error saving settings: \(error)")
        }
    }
}
