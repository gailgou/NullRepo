package com.wordmem;

import com.wordmem.entity.StudyReport;
import com.wordmem.entity.UserProgress;
import com.wordmem.entity.Word;
import com.wordmem.manager.DataManager;
import com.wordmem.manager.RecitationManager;
import com.wordmem.manager.WordBookManager;

import java.util.List;
import java.util.Scanner;

public class Main {
    private WordBookManager wordBookManager;
    private DataManager dataManager;
    private RecitationManager recitationManager;
    private Scanner scanner;

    public Main() {
        dataManager = new DataManager();
        wordBookManager = new WordBookManager(dataManager);
        recitationManager = new RecitationManager(wordBookManager, dataManager);
        scanner = new Scanner(System.in);
    }

    public void start() {
        System.out.println("========================================");
        System.out.println("       英文单词记忆工具 v1.0");
        System.out.println("========================================");
        System.out.println();

        while (true) {
            showMainMenu();
            int choice = getIntInput("请选择功能: ");

            switch (choice) {
                case 1:
                    loadWordBook();
                    break;
                case 2:
                    startRecitation();
                    break;
                case 3:
                    queryWord();
                    break;
                case 4:
                    showProgress();
                    break;
                case 5:
                    showReports();
                    break;
                case 6:
                    resetProgress();
                    break;
                case 7:
                    resetWordBook();
                    break;
                case 0:
                    System.out.println("感谢使用，再见！");
                    return;
                default:
                    System.out.println("无效的选择，请重新输入！");
            }
        }
    }

    private void showMainMenu() {
        System.out.println("\n========== 主菜单 ==========");
        System.out.println("1. 加载单词本");
        System.out.println("2. 开始背诵");
        System.out.println("3. 查询单词");
        System.out.println("4. 查看学习进度");
        System.out.println("5. 查看学习报告");
        System.out.println("6. 重置学习进度");
        System.out.println("7. 重置单词本");
        System.out.println("0. 退出程序");
        System.out.println("============================");
    }

    private void loadWordBook() {
        System.out.println("\n--- 加载单词本 ---");
        System.out.print("请输入单词本文件路径: ");
        String path = scanner.nextLine().trim();

        if (path.isEmpty()) {
            System.out.println("路径不能为空！");
            return;
        }

        try {
            int loaded = wordBookManager.loadWordBook(path);
            System.out.printf("当前共有 %d 个单词\n", wordBookManager.getTotalWords());
        } catch (Exception e) {
            System.out.println("加载失败: " + e.getMessage());
        }
    }

    private void startRecitation() {
        if (wordBookManager.getTotalWords() == 0) {
            System.out.println("请先加载单词本！");
            return;
        }

        System.out.println("\n--- 选择背诵模式 ---");
        System.out.println("1. 顺序背诵");
        System.out.println("2. 随机背诵");
        System.out.println("3. 错题重背");
        System.out.println("0. 返回");

        int modeChoice = getIntInput("请选择模式: ");
        if (modeChoice == 0) return;

        RecitationManager.RecitationMode mode;
        switch (modeChoice) {
            case 1:
                mode = RecitationManager.RecitationMode.SEQUENTIAL;
                break;
            case 2:
                mode = RecitationManager.RecitationMode.RANDOM;
                break;
            case 3:
                mode = RecitationManager.RecitationMode.WRONG_WORDS;
                if (dataManager.getUserProgress().getWrongWords().isEmpty()) {
                    System.out.println("当前没有错题！");
                    return;
                }
                break;
            default:
                System.out.println("无效的选择！");
                return;
        }

        int count = getIntInput("请输入每次背诵的单词数量: ");
        if (count <= 0) {
            System.out.println("数量必须大于0！");
            return;
        }

        try {
            recitationManager.startRecitation(mode, count);
            runRecitationSession();
        } catch (Exception e) {
            System.out.println("启动背诵失败: " + e.getMessage());
        }
    }

    private void runRecitationSession() {
        System.out.println("\n--- 开始背诵 (输入 quit 可随时退出) ---");
        System.out.println("说明: 先看单词5秒，然后根据释义拼写单词");

        while (recitationManager.hasNextWord()) {
            Word word = recitationManager.getCurrentWord();
            int current = recitationManager.getCurrentIndex();
            int total = recitationManager.getTotalWordsInSession();

            System.out.printf("\n========================================");
            System.out.printf("\n[%d/%d] 【记单词】请记住这个单词\n", current, total);
            System.out.printf("----------------------------------------\n");
            System.out.printf("单词: %s\n", word.getWord());
            System.out.printf("音标: %s\n", word.getPhonetic());
            System.out.printf("释义: %s\n", word.getMeaning());
            if (!word.getExample().isEmpty()) {
                System.out.printf("例句: %s\n", word.getExample());
            }
            System.out.printf("----------------------------------------\n");

            System.out.print("倒计时: ");
            for (int i = 5; i >= 1; i--) {
                System.out.print(i + " ");
                try {
                    Thread.sleep(1000);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
            System.out.println();

            System.out.printf("\n----------------------------------------\n");
            System.out.printf("[%d/%d] 【背单词】请根据释义拼写单词\n", current, total);
            System.out.printf("----------------------------------------\n");
            System.out.printf("释义: %s\n", word.getMeaning());
            System.out.printf("音标: %s\n", word.getPhonetic());
            System.out.printf("----------------------------------------\n");
            System.out.print("请输入单词: ");

            String input = scanner.nextLine().trim();

            if (input.equalsIgnoreCase("quit")) {
                System.out.println("已退出背诵");
                return;
            }

            boolean isCorrect = input.equalsIgnoreCase(word.getWord());
            recitationManager.submitAnswer(isCorrect);

            System.out.println();
            if (isCorrect) {
                System.out.println("✓ 拼写正确！");
            } else {
                System.out.println("✗ 拼写错误！");
                System.out.printf("正确答案: %s\n", word.getWord());
            }

            System.out.printf("音标: %s\n", word.getPhonetic());
            System.out.printf("释义: %s\n", word.getMeaning());
            if (!word.getExample().isEmpty()) {
                System.out.printf("例句: %s\n", word.getExample());
            }

            System.out.println("按 Enter 继续...");
            scanner.nextLine();
        }

        showReport(recitationManager.getCurrentReport());
    }

    private void showReport(StudyReport report) {
        System.out.println("\n========================================");
        System.out.println("           学习报告");
        System.out.println("========================================");
        System.out.printf("背诵模式: %s\n", report.getMode());
        System.out.printf("开始时间: %s\n", report.getStartTime().toString().replace('T', ' '));
        System.out.printf("用时: %s\n", report.formatDuration());
        System.out.println("----------------------------------------");
        System.out.printf("总单词数: %d\n", report.getTotalWords());
        System.out.printf("正确: %d\n", report.getCorrectWords());
        System.out.printf("错误: %d\n", report.getWrongWords());
        System.out.printf("正确率: %.1f%%\n", report.getAccuracy());
        System.out.println("========================================");
    }

    private void queryWord() {
        System.out.println("\n--- 单词查询 ---");
        System.out.print("请输入要查询的单词: ");
        String wordText = scanner.nextLine().trim();

        if (wordText.isEmpty()) {
            System.out.println("输入不能为空！");
            return;
        }

        Word word = wordBookManager.getWord(wordText);
        if (word != null) {
            System.out.println("\n查询结果:");
            System.out.println("----------------------------------------");
            System.out.printf("单词: %s\n", word.getWord());
            System.out.printf("音标: %s\n", word.getPhonetic());
            System.out.printf("释义: %s\n", word.getMeaning());
            if (!word.getExample().isEmpty()) {
                System.out.printf("例句: %s\n", word.getExample());
            }
            System.out.println("----------------------------------------");
        } else {
            System.out.println("未找到该单词");
        }
    }

    private void showProgress() {
        UserProgress progress = dataManager.getUserProgress();
        int totalWords = wordBookManager.getTotalWords();
        int masteredCount = progress.getMasteredWords().size();

        System.out.println("\n========================================");
        System.out.println("           学习进度");
        System.out.println("========================================");
        System.out.printf("单词本总单词数: %d\n", totalWords);
        System.out.printf("已掌握单词数: %d\n", masteredCount);
        System.out.printf("错题数量: %d\n", progress.getWrongWords().size());
        System.out.printf("总答题数: %d\n", progress.getTotalAttempts());
        System.out.printf("总正确率: %.1f%%\n", progress.getAccuracy());

        if (totalWords > 0) {
            double progressPercent = (double) masteredCount / totalWords * 100;
            System.out.printf("学习进度: %.1f%%\n", progressPercent);
        }
        System.out.println("========================================");
    }

    private void showReports() {
        List<StudyReport> reports = dataManager.getStudyReports();

        if (reports.isEmpty()) {
            System.out.println("\n暂无学习报告");
            return;
        }

        System.out.println("\n--- 学习报告列表 ---");
        for (int i = 0; i < reports.size(); i++) {
            StudyReport report = reports.get(i);
            System.out.printf("%d. [%s] %s - 正确率: %.1f%%, 用时: %s\n",
                    i + 1,
                    report.getSessionId(),
                    report.getMode(),
                    report.getAccuracy(),
                    report.formatDuration());
        }

        System.out.print("\n输入序号查看详情 (0 返回): ");
        int choice = getIntInput("");

        if (choice > 0 && choice <= reports.size()) {
            showReport(reports.get(choice - 1));
        }
    }

    private void resetProgress() {
        System.out.print("\n确定要重置所有学习进度吗？(y/n): ");
        String confirm = scanner.nextLine().trim().toLowerCase();

        if (confirm.equals("y")) {
            dataManager.resetProgress();
            System.out.println("学习进度已重置！");
        } else {
            System.out.println("已取消重置");
        }
    }

    private void resetWordBook() {
        System.out.print("\n确定要重置单词本吗？这将删除所有已加载的单词。(y/n): ");
        String confirm = scanner.nextLine().trim().toLowerCase();

        if (confirm.equals("y")) {
            dataManager.resetWordBook();
            wordBookManager.clear();
            System.out.println("单词本已重置！");
        } else {
            System.out.println("已取消重置");
        }
    }

    private int getIntInput(String prompt) {
        while (true) {
            try {
                System.out.print(prompt);
                String input = scanner.nextLine().trim();
                if (input.isEmpty()) return 0;
                return Integer.parseInt(input);
            } catch (NumberFormatException e) {
                System.out.println("请输入有效的数字！");
            }
        }
    }

    public static void main(String[] args) {
        Main app = new Main();
        app.start();
    }
}
