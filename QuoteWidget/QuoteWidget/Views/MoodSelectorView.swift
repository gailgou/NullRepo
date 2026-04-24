import SwiftUI

struct MoodSelectorView: View {
    @Binding var selectedMood: MoodTag?
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("选择心情（自动轮播对应标签的语录）")
                .font(.caption)
                .foregroundColor(.secondary)
            
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    Button(action: {
                        selectedMood = nil
                    }) {
                        HStack(spacing: 4) {
                            Image(systemName: "infinity")
                            Text("全部")
                        }
                        .font(.system(size: 12, weight: .medium))
                        .padding(.horizontal, 12)
                        .padding(.vertical, 6)
                        .background(
                            RoundedRectangle(cornerRadius: 8)
                                .fill(selectedMood == nil ? Color.accentColor : Color.gray.opacity(0.2))
                        )
                        .foregroundColor(selectedMood == nil ? .white : .primary)
                    }
                    .buttonStyle(PlainButtonStyle())
                    
                    ForEach(MoodTag.allCases) { mood in
                        Button(action: {
                            selectedMood = mood
                        }) {
                            HStack(spacing: 4) {
                                Text(mood.icon)
                                Text(mood.rawValue)
                            }
                            .font(.system(size: 12, weight: .medium))
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(
                                RoundedRectangle(cornerRadius: 8)
                                    .fill(selectedMood == mood ? Color(hex: mood.color) ?? Color.accentColor : Color.gray.opacity(0.2))
                            )
                            .foregroundColor(selectedMood == mood ? .white : .primary)
                        }
                        .buttonStyle(PlainButtonStyle())
                    }
                }
            }
        }
    }
}

struct MoodMultiSelectorView: View {
    @Binding var selectedTags: [MoodTag]
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("可选择多个标签")
                .font(.caption)
                .foregroundColor(.secondary)
            
            LazyVGrid(columns: [
                GridItem(.adaptive(minimum: 80), spacing: 8)
            ], spacing: 8) {
                ForEach(MoodTag.allCases) { mood in
                    Button(action: {
                        toggleTag(mood)
                    }) {
                        HStack(spacing: 4) {
                            Text(mood.icon)
                            Text(mood.rawValue)
                        }
                        .font(.system(size: 11, weight: .medium))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 5)
                        .background(
                            RoundedRectangle(cornerRadius: 8)
                                .fill(selectedTags.contains(mood) ? Color(hex: mood.color) ?? Color.accentColor : Color.gray.opacity(0.2))
                        )
                        .foregroundColor(selectedTags.contains(mood) ? .white : .primary)
                    }
                    .buttonStyle(PlainButtonStyle())
                }
            }
        }
    }
    
    private func toggleTag(_ tag: MoodTag) {
        if let index = selectedTags.firstIndex(of: tag) {
            selectedTags.remove(at: index)
        } else {
            selectedTags.append(tag)
        }
    }
}
