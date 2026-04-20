package com.wordmem.entity;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

public class StudyReport {
    private String sessionId;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private int totalWords;
    private int correctWords;
    private int wrongWords;
    private double accuracy;
    private long durationSeconds;
    private String mode;

    public StudyReport() {
        this.sessionId = generateSessionId();
        this.startTime = LocalDateTime.now();
    }

    private String generateSessionId() {
        return LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"));
    }

    public void endReport() {
        this.endTime = LocalDateTime.now();
        this.durationSeconds = java.time.Duration.between(startTime, endTime).getSeconds();
        this.accuracy = totalWords > 0 ? (double) correctWords / totalWords * 100 : 0.0;
    }

    public String formatDuration() {
        long minutes = durationSeconds / 60;
        long seconds = durationSeconds % 60;
        if (minutes > 0) {
            return String.format("%d分%d秒", minutes, seconds);
        }
        return String.format("%d秒", seconds);
    }

    public String getSessionId() {
        return sessionId;
    }

    public void setSessionId(String sessionId) {
        this.sessionId = sessionId;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getEndTime() {
        return endTime;
    }

    public void setEndTime(LocalDateTime endTime) {
        this.endTime = endTime;
    }

    public int getTotalWords() {
        return totalWords;
    }

    public void setTotalWords(int totalWords) {
        this.totalWords = totalWords;
    }

    public int getCorrectWords() {
        return correctWords;
    }

    public void setCorrectWords(int correctWords) {
        this.correctWords = correctWords;
    }

    public int getWrongWords() {
        return wrongWords;
    }

    public void setWrongWords(int wrongWords) {
        this.wrongWords = wrongWords;
    }

    public double getAccuracy() {
        return accuracy;
    }

    public void setAccuracy(double accuracy) {
        this.accuracy = accuracy;
    }

    public long getDurationSeconds() {
        return durationSeconds;
    }

    public void setDurationSeconds(long durationSeconds) {
        this.durationSeconds = durationSeconds;
    }

    public String getMode() {
        return mode;
    }

    public void setMode(String mode) {
        this.mode = mode;
    }
}
