import SwiftUI
import UniformTypeIdentifiers

struct QuoteManagerView: View {
    @EnvironmentObject var storage: QuoteStorage
    @State private var selectedQuote: Quote?
    @State private var isAddingQuote = false
    @State private var isEditingQuote = false
    @State private var showImportSheet = false
    @State private var importText = ""
    @State private var importTags: [MoodTag] = []
    @State private var searchText = ""
    
    private var filteredQuotes: [Quote] {
        let quotes = storage.quotes
        
        if searchText.isEmpty {
            return quotes
        }
        
        return quotes.filter { quote in
            quote.text.localizedCaseInsensitiveContains(searchText) ||
            (quote.author?.localizedCaseInsensitiveContains(searchText) ?? false)
        }
    }
    
    var body: some View {
        NavigationSplitView {
            VStack(spacing: 0) {
                HStack {
                    Image(systemName: "magnifyingglass")
                        .foregroundColor(.secondary)
                    TextField("搜索语录...", text: $searchText)
                        .textFieldStyle(.roundedBorder)
                }
                .padding()
                
                List(selection: $selectedQuote) {
                    ForEach(filteredQuotes) { quote in
                        QuoteListItemView(quote: quote)
                            .tag(quote)
                    }
                }
                .listStyle(.sidebar)
            }
            .toolbar {
                ToolbarItemGroup(placement: .primaryAction) {
                    Button(action: { isAddingQuote = true }) {
                        Image(systemName: "plus")
                    }
                    .help("添加语录")
                    
                    Button(action: { showImportSheet = true }) {
                        Image(systemName: "square.and.arrow.down")
                    }
                    .help("导入语录")
                    
                    Button(action: deleteSelectedQuote) {
                        Image(systemName: "trash")
                    }
                    .help("删除选中语录")
                    .disabled(selectedQuote == nil)
                }
            }
        } detail: {
            if let quote = selectedQuote {
                QuoteDetailView(quote: quote)
                    .environmentObject(storage)
            } else {
                Text("选择一个语录查看详情")
                    .foregroundColor(.secondary)
            }
        }
        .sheet(isPresented: $isAddingQuote) {
            AddQuoteView(isPresented: $isAddingQuote)
                .environmentObject(storage)
        }
        .sheet(isPresented: $showImportSheet) {
            ImportQuotesView(
                isPresented: $showImportSheet,
                importText: $importText,
                importTags: $importTags
            )
            .environmentObject(storage)
        }
    }
    
    private func deleteSelectedQuote() {
        if let quote = selectedQuote {
            storage.deleteQuote(quote)
            selectedQuote = nil
        }
    }
}

struct QuoteListItemView: View {
    let quote: Quote
    
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(quote.text)
                .lineLimit(2)
                .font(.system(size: 13))
            
            HStack {
                if let author = quote.author, !author.isEmpty {
                    Text(author)
                        .font(.system(size: 11))
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                if quote.isCustom {
                    Text("自定义")
                        .font(.system(size: 9))
                        .padding(.horizontal, 6)
                        .padding(.vertical, 2)
                        .background(Color.blue.opacity(0.2))
                        .cornerRadius(4)
                }
                
                ForEach(quote.tags.prefix(2), id: \.self) { tag in
                    Text(tag.icon)
                        .font(.system(size: 11))
                }
            }
        }
        .padding(.vertical, 6)
    }
}

struct QuoteDetailView: View {
    @EnvironmentObject var storage: QuoteStorage
    let quote: Quote
    
    @State private var isEditing = false
    @State private var editText = ""
    @State private var editAuthor = ""
    @State private var editTags: [MoodTag] = []
    
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                if isEditing {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("语录内容")
                            .font(.headline)
                        TextEditor(text: $editText)
                            .frame(minHeight: 100)
                            .border(Color.gray.opacity(0.3))
                        
                        Text("作者 (可选)")
                            .font(.headline)
                        TextField("作者", text: $editAuthor)
                            .textFieldStyle(.roundedBorder)
                        
                        Text("标签")
                            .font(.headline)
                        MoodMultiSelectorView(selectedTags: $editTags)
                    }
                    .padding()
                    
                    HStack {
                        Button("取消") {
                            isEditing = false
                            resetEditFields()
                        }
                        .keyboardShortcut(.cancelAction)
                        
                        Spacer()
                        
                        Button("保存") {
                            saveChanges()
                        }
                        .keyboardShortcut(.defaultAction)
                        .disabled(editText.isEmpty)
                    }
                    .padding()
                } else {
                    VStack(alignment: .leading, spacing: 12) {
                        Text("\"")
                            .font(.system(size: 40, weight: .bold))
                            .foregroundColor(.secondary.opacity(0.5))
                        
                        Text(quote.text)
                            .font(.system(size: 18, weight: .medium, design: .serif))
                            .lineSpacing(8)
                            .fixedSize(horizontal: false, vertical: true)
                        
                        if let author = quote.author, !author.isEmpty {
                            Text("—— \(author)")
                                .font(.system(size: 14, weight: .light))
                                .foregroundColor(.secondary)
                                .frame(maxWidth: .infinity, alignment: .trailing)
                        }
                    }
                    .padding()
                    
                    if !quote.tags.isEmpty {
                        VStack(alignment: .leading, spacing: 8) {
                            Text("标签")
                                .font(.headline)
                            
                            HStack(spacing: 8) {
                                ForEach(quote.tags, id: \.self) { tag in
                                    HStack(spacing: 4) {
                                        Text(tag.icon)
                                        Text(tag.rawValue)
                                    }
                                    .font(.system(size: 12))
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 5)
                                    .background(Color(hex: tag.color)?.opacity(0.2) ?? Color.gray.opacity(0.2))
                                    .cornerRadius(8)
                                }
                            }
                        }
                        .padding()
                    }
                    
                    HStack {
                        Spacer()
                        
                        Button("编辑") {
                            isEditing = true
                            resetEditFields()
                        }
                        .disabled(!quote.isCustom)
                    }
                    .padding()
                }
            }
        }
        .navigationTitle("语录详情")
    }
    
    private func resetEditFields() {
        editText = quote.text
        editAuthor = quote.author ?? ""
        editTags = quote.tags
    }
    
    private func saveChanges() {
        let updatedQuote = Quote(
            id: quote.id,
            text: editText,
            author: editAuthor.isEmpty ? nil : editAuthor,
            tags: editTags,
            isCustom: true
        )
        storage.updateQuote(updatedQuote)
        isEditing = false
    }
}

struct AddQuoteView: View {
    @EnvironmentObject var storage: QuoteStorage
    @Binding var isPresented: Bool
    
    @State private var text = ""
    @State private var author = ""
    @State private var tags: [MoodTag] = []
    
    var body: some View {
        VStack(spacing: 16) {
            Text("添加新语录")
                .font(.headline)
            
            VStack(alignment: .leading, spacing: 8) {
                Text("语录内容")
                    .font(.subheadline)
                TextEditor(text: $text)
                    .frame(minHeight: 120)
                    .border(Color.gray.opacity(0.3))
            }
            
            VStack(alignment: .leading, spacing: 8) {
                Text("作者 (可选)")
                    .font(.subheadline)
                TextField("作者", text: $author)
                    .textFieldStyle(.roundedBorder)
            }
            
            VStack(alignment: .leading, spacing: 8) {
                Text("标签")
                    .font(.subheadline)
                MoodMultiSelectorView(selectedTags: $tags)
            }
            
            HStack {
                Button("取消") {
                    isPresented = false
                }
                .keyboardShortcut(.cancelAction)
                
                Spacer()
                
                Button("添加") {
                    addQuote()
                }
                .keyboardShortcut(.defaultAction)
                .disabled(text.isEmpty)
            }
        }
        .padding()
        .frame(width: 450)
    }
    
    private func addQuote() {
        let quote = Quote(
            text: text,
            author: author.isEmpty ? nil : author,
            tags: tags,
            isCustom: true
        )
        storage.addQuote(quote)
        isPresented = false
    }
}

struct ImportQuotesView: View {
    @EnvironmentObject var storage: QuoteStorage
    @Binding var isPresented: Bool
    @Binding var importText: String
    @Binding var importTags: [MoodTag]
    
    var body: some View {
        VStack(spacing: 16) {
            Text("导入语录")
                .font(.headline)
            
            Text("每行一个语录，粘贴到下方文本框中")
                .font(.subheadline)
                .foregroundColor(.secondary)
            
            TextEditor(text: $importText)
                .frame(minHeight: 200)
                .border(Color.gray.opacity(0.3))
            
            VStack(alignment: .leading, spacing: 8) {
                Text("为导入的语录添加标签")
                    .font(.subheadline)
                MoodMultiSelectorView(selectedTags: $importTags)
            }
            
            HStack {
                Button("取消") {
                    isPresented = false
                }
                .keyboardShortcut(.cancelAction)
                
                Spacer()
                
                Button("导入") {
                    importQuotes()
                }
                .keyboardShortcut(.defaultAction)
                .disabled(importText.isEmpty)
            }
        }
        .padding()
        .frame(width: 500, height: 450)
    }
    
    private func importQuotes() {
        storage.importQuotes(from: importText, tags: importTags)
        importText = ""
        importTags = []
        isPresented = false
    }
}
