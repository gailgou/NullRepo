package com.wordmem.manager;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import com.wordmem.entity.StudyReport;
import com.wordmem.entity.UserProgress;
import com.wordmem.entity.Word;

import java.io.*;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

public class DataManager {
    private static final String DATA_DIR = ".wordmem";
    private static final String PROGRESS_FILE = "progress.json";
    private static final String WORDBOOK_FILE = "wordbook.json";
    private static final String REPORTS_DIR = "reports";

    private UserProgress userProgress;
    private List<StudyReport> studyReports;
    private Gson gson;

    public DataManager() {
        this.gson = new GsonBuilder()
                .setPrettyPrinting()
                .create();
        this.studyReports = new ArrayList<>();
        initDataDirectory();
        loadProgress();
        loadReports();
    }

    private void initDataDirectory() {
        try {
            Path dataDir = Paths.get(DATA_DIR);
            if (!Files.exists(dataDir)) {
                Files.createDirectories(dataDir);
            }

            Path reportsDir = Paths.get(DATA_DIR, REPORTS_DIR);
            if (!Files.exists(reportsDir)) {
                Files.createDirectories(reportsDir);
            }
        } catch (IOException e) {
            System.err.println("初始化数据目录失败: " + e.getMessage());
        }
    }

    public void loadProgress() {
        Path progressPath = Paths.get(DATA_DIR, PROGRESS_FILE);
        if (!Files.exists(progressPath)) {
            userProgress = new UserProgress();
            return;
        }

        try (Reader reader = new InputStreamReader(
                new FileInputStream(progressPath.toFile()), StandardCharsets.UTF_8)) {
            userProgress = gson.fromJson(reader, UserProgress.class);
            if (userProgress == null) {
                userProgress = new UserProgress();
            }
        } catch (Exception e) {
            System.err.println("加载进度数据失败: " + e.getMessage());
            userProgress = new UserProgress();
        }
    }

    public void saveProgress() {
        if (userProgress == null) {
            return;
        }

        try (Writer writer = new OutputStreamWriter(
                new FileOutputStream(Paths.get(DATA_DIR, PROGRESS_FILE).toFile()),
                StandardCharsets.UTF_8)) {
            gson.toJson(userProgress, writer);
        } catch (Exception e) {
            System.err.println("保存进度数据失败: " + e.getMessage());
        }
    }

    private void loadReports() {
        Path reportsDir = Paths.get(DATA_DIR, REPORTS_DIR);
        if (!Files.exists(reportsDir)) {
            return;
        }

        try {
            Files.list(reportsDir)
                    .filter(path -> path.toString().endsWith(".json"))
                    .forEach(path -> {
                        try (Reader reader = new InputStreamReader(
                                new FileInputStream(path.toFile()), StandardCharsets.UTF_8)) {
                            StudyReport report = gson.fromJson(reader, StudyReport.class);
                            if (report != null) {
                                studyReports.add(report);
                            }
                        } catch (Exception e) {
                            System.err.println("加载报告失败: " + path);
                        }
                    });
        } catch (IOException e) {
            System.err.println("加载报告列表失败: " + e.getMessage());
        }
    }

    public void saveReport(StudyReport report) {
        if (report == null) {
            return;
        }

        String fileName = report.getSessionId() + ".json";
        Path reportPath = Paths.get(DATA_DIR, REPORTS_DIR, fileName);

        try (Writer writer = new OutputStreamWriter(
                new FileOutputStream(reportPath.toFile()), StandardCharsets.UTF_8)) {
            gson.toJson(report, writer);
            studyReports.add(report);
        } catch (Exception e) {
            System.err.println("保存报告失败: " + e.getMessage());
        }
    }

    public UserProgress getUserProgress() {
        return userProgress;
    }

    public List<StudyReport> getStudyReports() {
        return new ArrayList<>(studyReports);
    }

    public Set<Word> loadWordBook() {
        Set<Word> words = new LinkedHashSet<>();
        Path wordbookPath = Paths.get(DATA_DIR, WORDBOOK_FILE);

        if (!Files.exists(wordbookPath)) {
            return words;
        }

        try (Reader reader = new InputStreamReader(
                new FileInputStream(wordbookPath.toFile()), StandardCharsets.UTF_8)) {
            Type wordSetType = new TypeToken<Set<Word>>(){}.getType();
            Set<Word> loadedWords = gson.fromJson(reader, wordSetType);
            if (loadedWords != null) {
                words.addAll(loadedWords);
            }
        } catch (Exception e) {
            System.err.println("加载单词本数据失败: " + e.getMessage());
        }

        return words;
    }

    public void saveWordBook(Set<Word> words) {
        if (words == null) {
            return;
        }

        try (Writer writer = new OutputStreamWriter(
                new FileOutputStream(Paths.get(DATA_DIR, WORDBOOK_FILE).toFile()),
                StandardCharsets.UTF_8)) {
            gson.toJson(words, writer);
            System.out.println("单词本已保存");
        } catch (Exception e) {
            System.err.println("保存单词本数据失败: " + e.getMessage());
        }
    }

    public void resetProgress() {
        userProgress = new UserProgress();
        saveProgress();
    }

    public void resetWordBook() {
        try {
            Path wordbookPath = Paths.get(DATA_DIR, WORDBOOK_FILE);
            Files.deleteIfExists(wordbookPath);
            System.out.println("单词本已重置");
        } catch (Exception e) {
            System.err.println("重置单词本失败: " + e.getMessage());
        }
    }
}
