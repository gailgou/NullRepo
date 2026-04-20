package com.wordmem.manager;

import com.wordmem.entity.StudyReport;
import com.wordmem.entity.Word;

import java.util.*;

public class RecitationManager {
    private WordBookManager wordBookManager;
    private DataManager dataManager;
    private List<Word> currentWordList;
    private int currentIndex;
    private StudyReport currentReport;

    public enum RecitationMode {
        SEQUENTIAL("顺序背诵"),
        RANDOM("随机背诵"),
        WRONG_WORDS("错题重背");

        private final String description;

        RecitationMode(String description) {
            this.description = description;
        }

        public String getDescription() {
            return description;
        }
    }

    public RecitationManager(WordBookManager wordBookManager, DataManager dataManager) {
        this.wordBookManager = wordBookManager;
        this.dataManager = dataManager;
        this.currentIndex = 0;
    }

    public void startRecitation(RecitationMode mode, int count) {
        List<Word> allWords = wordBookManager.getAllWords();

        if (allWords.isEmpty()) {
            throw new IllegalStateException("没有可用的单词，请先加载单词本");
        }

        switch (mode) {
            case SEQUENTIAL:
                currentWordList = getSequentialWords(allWords, count);
                break;
            case RANDOM:
                currentWordList = getRandomWords(allWords, count);
                break;
            case WRONG_WORDS:
                currentWordList = getWrongWords(count);
                break;
        }

        if (currentWordList.isEmpty()) {
            throw new IllegalStateException("当前模式下没有可用的单词");
        }

        currentIndex = 0;
        currentReport = new StudyReport();
        currentReport.setMode(mode.getDescription());
        currentReport.setTotalWords(currentWordList.size());
    }

    private List<Word> getSequentialWords(List<Word> allWords, int count) {
        int startIndex = 0;
        int endIndex = Math.min(startIndex + count, allWords.size());
        return new ArrayList<>(allWords.subList(startIndex, endIndex));
    }

    private List<Word> getRandomWords(List<Word> allWords, int count) {
        List<Word> shuffled = new ArrayList<>(allWords);
        Collections.shuffle(shuffled);
        int endIndex = Math.min(count, shuffled.size());
        return new ArrayList<>(shuffled.subList(0, endIndex));
    }

    private List<Word> getWrongWords(int count) {
        Set<String> wrongWordSet = dataManager.getUserProgress().getWrongWords();
        List<Word> result = new ArrayList<>();

        for (String wordText : wrongWordSet) {
            Word word = wordBookManager.getWord(wordText);
            if (word != null) {
                result.add(word);
            }
        }

        Collections.shuffle(result);
        int endIndex = Math.min(count, result.size());
        return new ArrayList<>(result.subList(0, endIndex));
    }

    public boolean hasNextWord() {
        return currentWordList != null && currentIndex < currentWordList.size();
    }

    public Word getCurrentWord() {
        if (currentWordList == null || currentIndex >= currentWordList.size()) {
            return null;
        }
        return currentWordList.get(currentIndex);
    }

    public void submitAnswer(boolean isCorrect) {
        if (currentWordList == null || currentIndex >= currentWordList.size()) {
            return;
        }

        Word word = currentWordList.get(currentIndex);

        if (isCorrect) {
            currentReport.setCorrectWords(currentReport.getCorrectWords() + 1);
            dataManager.getUserProgress().incrementCorrect();
            dataManager.getUserProgress().addMasteredWord(word.getWord());
        } else {
            currentReport.setWrongWords(currentReport.getWrongWords() + 1);
            dataManager.getUserProgress().incrementWrong();
            dataManager.getUserProgress().addWrongWord(word.getWord());
        }

        dataManager.getUserProgress().incrementLearned();
        currentIndex++;

        if (!hasNextWord()) {
            finishRecitation();
        }
    }

    private void finishRecitation() {
        if (currentReport != null) {
            currentReport.endReport();
            dataManager.saveReport(currentReport);
            dataManager.saveProgress();
        }
    }

    public StudyReport getCurrentReport() {
        return currentReport;
    }

    public int getCurrentIndex() {
        return currentIndex + 1;
    }

    public int getTotalWordsInSession() {
        return currentWordList != null ? currentWordList.size() : 0;
    }
}
