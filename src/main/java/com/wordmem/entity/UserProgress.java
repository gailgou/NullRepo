package com.wordmem.entity;

import java.util.HashSet;
import java.util.Set;

public class UserProgress {
    private int totalWords;
    private int learnedWords;
    private int correctAnswers;
    private int totalAttempts;
    private Set<String> wrongWords;
    private Set<String> masteredWords;

    public UserProgress() {
        this.wrongWords = new HashSet<>();
        this.masteredWords = new HashSet<>();
    }

    public int getTotalWords() {
        return totalWords;
    }

    public void setTotalWords(int totalWords) {
        this.totalWords = totalWords;
    }

    public int getLearnedWords() {
        return learnedWords;
    }

    public void setLearnedWords(int learnedWords) {
        this.learnedWords = learnedWords;
    }

    public int getCorrectAnswers() {
        return correctAnswers;
    }

    public void setCorrectAnswers(int correctAnswers) {
        this.correctAnswers = correctAnswers;
    }

    public int getTotalAttempts() {
        return totalAttempts;
    }

    public void setTotalAttempts(int totalAttempts) {
        this.totalAttempts = totalAttempts;
    }

    public Set<String> getWrongWords() {
        return wrongWords;
    }

    public void setWrongWords(Set<String> wrongWords) {
        this.wrongWords = wrongWords;
    }

    public Set<String> getMasteredWords() {
        return masteredWords;
    }

    public void setMasteredWords(Set<String> masteredWords) {
        this.masteredWords = masteredWords;
    }

    public void addWrongWord(String word) {
        wrongWords.add(word);
        masteredWords.remove(word);
    }

    public void addMasteredWord(String word) {
        masteredWords.add(word);
        wrongWords.remove(word);
    }

    public void incrementCorrect() {
        correctAnswers++;
        totalAttempts++;
    }

    public void incrementWrong() {
        totalAttempts++;
    }

    public void incrementLearned() {
        learnedWords++;
    }

    public double getAccuracy() {
        if (totalAttempts == 0) return 0.0;
        return (double) correctAnswers / totalAttempts * 100;
    }
}
