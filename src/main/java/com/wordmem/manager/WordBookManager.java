package com.wordmem.manager;

import com.wordmem.entity.Word;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class WordBookManager {
    private Set<Word> words;
    private Map<String, Word> wordMap;
    private DataManager dataManager;

    public WordBookManager(DataManager dataManager) {
        this.dataManager = dataManager;
        this.words = new LinkedHashSet<>();
        this.wordMap = new HashMap<>();
        loadFromPersistence();
    }

    public void loadFromPersistence() {
        Set<Word> loadedWords = dataManager.loadWordBook();
        if (loadedWords != null && !loadedWords.isEmpty()) {
            for (Word word : loadedWords) {
                words.add(word);
                wordMap.put(word.getWord(), word);
            }
            if (!words.isEmpty()) {
                System.out.printf("已从本地加载 %d 个单词\n", words.size());
            }
        }
    }

    public void saveToPersistence() {
        dataManager.saveWordBook(words);
    }

    public int loadWordBook(String filePath) throws IOException {
        File file = new File(filePath);
        if (!file.exists()) {
            throw new FileNotFoundException("单词本文件不存在: " + filePath);
        }

        int loadedCount = 0;
        int duplicateCount = 0;

        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(new FileInputStream(file), StandardCharsets.UTF_8))) {

            String line;
            while ((line = reader.readLine()) != null) {
                line = line.trim();
                if (line.isEmpty() || line.startsWith("#")) {
                    continue;
                }

                Word word = parseWordLine(line);
                if (word != null) {
                    if (wordMap.containsKey(word.getWord())) {
                        duplicateCount++;
                    } else {
                        words.add(word);
                        wordMap.put(word.getWord(), word);
                        loadedCount++;
                    }
                }
            }
        }

        System.out.printf("加载完成: 新增 %d 个单词，跳过 %d 个重复单词\n", loadedCount, duplicateCount);

        if (loadedCount > 0) {
            saveToPersistence();
        }

        return loadedCount;
    }

    private Word parseWordLine(String line) {
        String[] parts = line.split("\\|");
        if (parts.length < 3) {
            return null;
        }

        String word = parts[0].trim();
        String phonetic = parts.length > 1 ? parts[1].trim() : "";
        String meaning = parts.length > 2 ? parts[2].trim() : "";
        String example = parts.length > 3 ? parts[3].trim() : "";

        if (word.isEmpty() || meaning.isEmpty()) {
            return null;
        }

        return new Word(word, phonetic, meaning, example);
    }

    public Word getWord(String wordText) {
        return wordMap.get(wordText);
    }

    public List<Word> getAllWords() {
        return new ArrayList<>(words);
    }

    public List<Word> getWordsByIds(List<Integer> ids) {
        List<Word> result = new ArrayList<>();
        List<Word> wordList = new ArrayList<>(words);
        for (int id : ids) {
            if (id >= 0 && id < wordList.size()) {
                result.add(wordList.get(id));
            }
        }
        return result;
    }

    public int getTotalWords() {
        return words.size();
    }

    public void clear() {
        words.clear();
        wordMap.clear();
    }

    public boolean containsWord(String wordText) {
        return wordMap.containsKey(wordText);
    }
}
