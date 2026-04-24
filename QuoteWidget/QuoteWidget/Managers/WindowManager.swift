import Foundation
import Combine
import AppKit

class WindowManager: ObservableObject {
    static let shared = WindowManager()
    
    @Published var currentQuote: Quote?
    @Published var isAutoRefreshing = true
    
    private var timer: Timer?
    private let storage = QuoteStorage.shared
    private var cancellables = Set<AnyCancellable>()
    
    private init() {
        isAutoRefreshing = storage.settings.autoRefreshEnabled
        loadCurrentQuote()
        setupTimer()
        
        storage.objectWillChange
            .sink { [weak self] _ in
                DispatchQueue.main.async {
                    self?.isAutoRefreshing = self?.storage.settings.autoRefreshEnabled ?? true
                    if self?.isAutoRefreshing == true {
                        self?.setupTimer()
                    } else {
                        self?.stopTimer()
                    }
                }
            }
            .store(in: &cancellables)
    }
    
    private func loadCurrentQuote() {
        currentQuote = storage.getRandomQuote(forMood: storage.settings.selectedMood)
    }
    
    func nextQuote() {
        currentQuote = storage.getRandomQuote(forMood: storage.settings.selectedMood)
    }
    
    func toggleAutoRefresh() {
        isAutoRefreshing.toggle()
        storage.settings.autoRefreshEnabled = isAutoRefreshing
        storage.saveSettings()
        
        if isAutoRefreshing {
            setupTimer()
        } else {
            stopTimer()
        }
    }
    
    private func setupTimer() {
        stopTimer()
        
        guard isAutoRefreshing else { return }
        
        let interval = max(1, storage.settings.refreshInterval)
        timer = Timer.scheduledTimer(withTimeInterval: interval, repeats: true) { [weak self] _ in
            DispatchQueue.main.async {
                self?.nextQuote()
            }
        }
    }
    
    private func stopTimer() {
        timer?.invalidate()
        timer = nil
    }
    
    func refreshTimer() {
        if isAutoRefreshing {
            setupTimer()
        }
    }
}
