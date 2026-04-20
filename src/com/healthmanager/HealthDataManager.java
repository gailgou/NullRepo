package com.healthmanager;

import com.healthmanager.model.PersonInfo;
import com.healthmanager.model.DailyRecord;
import com.healthmanager.util.DataManager;
import com.healthmanager.service.HealthService;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.Comparator;
import java.util.List;
import java.util.Scanner;

public class HealthDataManager {
    private static final Scanner scanner = new Scanner(System.in);
    private static final DataManager dataManager = new DataManager();
    private static final HealthService healthService = new HealthService();
    private static final DateTimeFormatter dateFormatter = DateTimeFormatter.ofPattern("yyyy-MM-dd");
    
    private static PersonInfo currentPerson;
    private static List<DailyRecord> dailyRecords;
    
    public static void main(String[] args) {
        loadData();
        showWelcomeMessage();
        
        while (true) {
            showMainMenu();
            int choice = getUserChoice(1, 8);
            
            switch (choice) {
                case 1:
                    inputPersonInfo();
                    break;
                case 2:
                    inputDailyRecord();
                    break;
                case 3:
                    queryRecordsByDateRange();
                    break;
                case 4:
                    modifyRecord();
                    break;
                case 5:
                    weeklyStatistics();
                    break;
                case 6:
                    monthlyStatistics();
                    break;
                case 7:
                    showCurrentPersonInfo();
                    break;
                case 8:
                    System.out.println("感谢使用健康数据管理系统，再见！");
                    scanner.close();
                    System.exit(0);
                default:
                    System.out.println("无效选择，请重新输入");
            }
        }
    }
    
    private static void loadData() {
        currentPerson = dataManager.loadPersonInfo();
        dailyRecords = dataManager.loadDailyRecords();
    }
    
    private static void showWelcomeMessage() {
        System.out.println("========================================");
        System.out.println("      健康数据管理系统 v1.0");
        System.out.println("========================================");
        System.out.println();
    }
    
    private static void showMainMenu() {
        System.out.println("\n========== 主菜单 ==========");
        System.out.println("1. 录入/修改个人基本信息");
        System.out.println("2. 录入每日健康记录");
        System.out.println("3. 查询历史记录（按日期范围）");
        System.out.println("4. 修改历史记录");
        System.out.println("5. 周统计分析");
        System.out.println("6. 月统计分析");
        System.out.println("7. 查看当前个人信息");
        System.out.println("8. 退出系统");
        System.out.print("请选择操作（1-8）: ");
    }
    
    private static int getUserChoice(int min, int max) {
        while (true) {
            try {
                int choice = Integer.parseInt(scanner.nextLine());
                if (choice >= min && choice <= max) {
                    return choice;
                }
                System.out.printf("请输入 %d 到 %d 之间的数字: ", min, max);
            } catch (NumberFormatException e) {
                System.out.print("输入无效，请输入数字: ");
            }
        }
    }
    
    private static void inputPersonInfo() {
        System.out.println("\n========== 录入个人基本信息 ==========");
        
        System.out.print("请输入姓名: ");
        String name = scanner.nextLine();
        
        System.out.print("请输入年龄: ");
        int age = getPositiveInteger();
        
        System.out.print("请输入性别（男/女）: ");
        String gender;
        while (true) {
            gender = scanner.nextLine().trim();
            if (gender.equals("男") || gender.equals("女")) {
                break;
            }
            System.out.print("请输入'男'或'女': ");
        }
        
        System.out.print("请输入身高（厘米）: ");
        double height = getPositiveDouble();
        
        System.out.print("请输入当前体重（公斤）: ");
        double weight = getPositiveDouble();
        
        currentPerson = new PersonInfo(name, age, gender, height, weight);
        dataManager.savePersonInfo(currentPerson);
        
        double bmi = healthService.calculateBMI(weight, height);
        double metabolism = healthService.calculateDailyMetabolism(currentPerson, weight);
        
        System.out.println("\n个人信息录入成功！");
        System.out.println(currentPerson);
        System.out.printf("BMI: %.1f (%s)\n", bmi, healthService.getBMIStatus(bmi));
        System.out.printf("每日基础代谢量: %.1f 千卡\n", metabolism);
    }
    
    private static void inputDailyRecord() {
        if (currentPerson == null) {
            System.out.println("请先录入个人基本信息！");
            return;
        }
        
        System.out.println("\n========== 录入每日健康记录 ==========");
        System.out.println("提示：可以录入历史记录，日期格式为 yyyy-MM-dd");
        
        System.out.print("请输入记录日期（直接回车使用今天）: ");
        String dateStr = scanner.nextLine().trim();
        
        LocalDate date;
        if (dateStr.isEmpty()) {
            date = LocalDate.now();
        } else {
            try {
                date = LocalDate.parse(dateStr, dateFormatter);
            } catch (DateTimeParseException e) {
                System.out.println("日期格式错误，使用今天日期");
                date = LocalDate.now();
            }
        }
        
        DailyRecord existingRecord = findRecordByDate(date);
        if (existingRecord != null) {
            System.out.printf("该日期（%s）已有记录，是否覆盖？（y/n）: ", date);
            String confirm = scanner.nextLine().trim().toLowerCase();
            if (!confirm.equals("y")) {
                System.out.println("已取消录入");
                return;
            }
            dailyRecords.remove(existingRecord);
        }
        
        System.out.printf("请输入 %s 的体重（公斤）: ", date);
        double weight = getPositiveDouble();
        
        System.out.print("请输入运动时长（分钟）: ");
        double exerciseMinutes = getNonNegativeDouble();
        
        System.out.print("请输入摄入热量（千卡）: ");
        double calorieIntake = getNonNegativeDouble();
        
        DailyRecord record = new DailyRecord(date, weight, exerciseMinutes, calorieIntake);
        
        double bmi = healthService.calculateBMI(weight, currentPerson.getHeight());
        double metabolism = healthService.calculateDailyMetabolism(currentPerson, weight);
        
        record.setBmi(bmi);
        record.setDailyMetabolism(metabolism);
        
        dailyRecords.add(record);
        dataManager.saveDailyRecords(dailyRecords);
        
        System.out.println("\n记录录入成功！");
        System.out.println(record);
        System.out.printf("BMI状态: %s\n", healthService.getBMIStatus(bmi));
    }
    
    private static void queryRecordsByDateRange() {
        if (dailyRecords.isEmpty()) {
            System.out.println("暂无任何记录！");
            return;
        }
        
        System.out.println("\n========== 查询历史记录 ==========");
        System.out.println("日期格式: yyyy-MM-dd");
        
        System.out.print("请输入开始日期: ");
        String startStr = scanner.nextLine().trim();
        
        System.out.print("请输入结束日期: ");
        String endStr = scanner.nextLine().trim();
        
        try {
            LocalDate startDate = LocalDate.parse(startStr, dateFormatter);
            LocalDate endDate = LocalDate.parse(endStr, dateFormatter);
            
            if (startDate.isAfter(endDate)) {
                System.out.println("开始日期不能晚于结束日期！");
                return;
            }
            
            List<DailyRecord> results = healthService.getRecordsByDateRange(dailyRecords, startDate, endDate);
            
            if (results.isEmpty()) {
                System.out.println("该日期范围内暂无记录");
            } else {
                System.out.printf("\n查询到 %d 条记录:\n", results.size());
                System.out.println("----------------------------------------");
                for (DailyRecord record : results) {
                    System.out.println(record);
                }
                System.out.println("----------------------------------------");
                
                double avgWeight = healthService.calculateAverageWeight(results);
                System.out.printf("该时间段平均体重: %.1fkg\n", avgWeight);
            }
        } catch (DateTimeParseException e) {
            System.out.println("日期格式错误，请使用 yyyy-MM-dd 格式");
        }
    }
    
    private static void modifyRecord() {
        if (dailyRecords.isEmpty()) {
            System.out.println("暂无任何记录可修改！");
            return;
        }
        
        System.out.println("\n========== 修改历史记录 ==========");
        System.out.println("所有记录列表:");
        System.out.println("----------------------------------------");
        
        dailyRecords.sort(Comparator.comparing(DailyRecord::getDate).reversed());
        for (int i = 0; i < dailyRecords.size(); i++) {
            System.out.printf("%d. %s\n", i + 1, dailyRecords.get(i));
        }
        System.out.println("----------------------------------------");
        
        System.out.print("请选择要修改的记录编号（输入0取消）: ");
        int choice = getUserChoice(0, dailyRecords.size());
        
        if (choice == 0) {
            System.out.println("已取消修改");
            return;
        }
        
        DailyRecord recordToModify = dailyRecords.get(choice - 1);
        System.out.printf("\n当前记录: %s\n", recordToModify);
        System.out.println("请输入新值（直接回车保留原值）:");
        
        System.out.printf("体重 [%.1fkg]: ", recordToModify.getWeight());
        String weightStr = scanner.nextLine().trim();
        if (!weightStr.isEmpty()) {
            try {
                double newWeight = Double.parseDouble(weightStr);
                if (newWeight > 0) {
                    recordToModify.setWeight(newWeight);
                    double bmi = healthService.calculateBMI(newWeight, currentPerson.getHeight());
                    double metabolism = healthService.calculateDailyMetabolism(currentPerson, newWeight);
                    recordToModify.setBmi(bmi);
                    recordToModify.setDailyMetabolism(metabolism);
                }
            } catch (NumberFormatException ignored) {}
        }
        
        System.out.printf("运动时长 [%.1f分钟]: ", recordToModify.getExerciseMinutes());
        String exerciseStr = scanner.nextLine().trim();
        if (!exerciseStr.isEmpty()) {
            try {
                double newExercise = Double.parseDouble(exerciseStr);
                if (newExercise >= 0) {
                    recordToModify.setExerciseMinutes(newExercise);
                }
            } catch (NumberFormatException ignored) {}
        }
        
        System.out.printf("摄入热量 [%.1f千卡]: ", recordToModify.getCalorieIntake());
        String calorieStr = scanner.nextLine().trim();
        if (!calorieStr.isEmpty()) {
            try {
                double newCalorie = Double.parseDouble(calorieStr);
                if (newCalorie >= 0) {
                    recordToModify.setCalorieIntake(newCalorie);
                }
            } catch (NumberFormatException ignored) {}
        }
        
        dataManager.saveDailyRecords(dailyRecords);
        System.out.println("记录修改成功！");
        System.out.printf("修改后: %s\n", recordToModify);
    }
    
    private static void weeklyStatistics() {
        if (dailyRecords.isEmpty()) {
            System.out.println("暂无任何记录！");
            return;
        }
        
        System.out.println("\n========== 周统计分析 ==========");
        System.out.println("1. 本周统计");
        System.out.println("2. 指定周统计（输入周结束日期）");
        System.out.print("请选择: ");
        
        int choice = getUserChoice(1, 2);
        
        LocalDate weekEndDate;
        if (choice == 1) {
            weekEndDate = LocalDate.now();
        } else {
            System.out.print("请输入周结束日期（yyyy-MM-dd）: ");
            String dateStr = scanner.nextLine().trim();
            try {
                weekEndDate = LocalDate.parse(dateStr, dateFormatter);
            } catch (DateTimeParseException e) {
                System.out.println("日期格式错误，使用今天");
                weekEndDate = LocalDate.now();
            }
        }
        
        List<DailyRecord> currentWeek = healthService.getWeeklyRecords(dailyRecords, weekEndDate);
        LocalDate previousWeekEnd = weekEndDate.minusDays(7);
        List<DailyRecord> previousWeek = healthService.getWeeklyRecords(dailyRecords, previousWeekEnd);
        
        double currentAvg = healthService.calculateAverageWeight(currentWeek);
        double previousAvg = healthService.calculateAverageWeight(previousWeek);
        double weightChange = currentAvg - previousAvg;
        double changePercent = previousAvg > 0 ? (weightChange / previousAvg) * 100 : 0;
        
        System.out.println("\n========================================");
        System.out.println("              周统计报告");
        System.out.println("========================================");
        System.out.printf("统计周期: %s 至 %s\n", 
                weekEndDate.minusDays(6).format(dateFormatter),
                weekEndDate.format(dateFormatter));
        System.out.println("----------------------------------------");
        
        if (currentWeek.isEmpty()) {
            System.out.println("本周暂无记录");
        } else {
            System.out.printf("本周记录数: %d 条\n", currentWeek.size());
            System.out.printf("本周平均体重: %.1fkg\n", currentAvg);
            
            if (!previousWeek.isEmpty()) {
                System.out.printf("上周平均体重: %.1fkg\n", previousAvg);
                System.out.printf("体重变化: %+.1fkg (%.1f%%)\n", weightChange, changePercent);
                
                DailyRecord latestRecord = currentWeek.get(currentWeek.size() - 1);
                String advice = healthService.getHealthAdvice(weightChange, latestRecord.getBmi());
                System.out.println("\n健康建议: " + advice);
                
                System.out.println(healthService.generateWeightChart(currentWeek));
            } else {
                System.out.println("上周暂无记录，无法计算环比");
                System.out.println(healthService.generateWeightChart(currentWeek));
            }
        }
    }
    
    private static void monthlyStatistics() {
        if (dailyRecords.isEmpty()) {
            System.out.println("暂无任何记录！");
            return;
        }
        
        System.out.println("\n========== 月统计分析 ==========");
        System.out.println("1. 本月统计");
        System.out.println("2. 指定月份统计");
        System.out.print("请选择: ");
        
        int choice = getUserChoice(1, 2);
        
        int year, month;
        if (choice == 1) {
            year = LocalDate.now().getYear();
            month = LocalDate.now().getMonthValue();
        } else {
            System.out.print("请输入年份（如 2026）: ");
            year = getPositiveInteger();
            System.out.print("请输入月份（1-12）: ");
            month = getUserChoice(1, 12);
        }
        
        List<DailyRecord> currentMonth = healthService.getMonthlyRecords(dailyRecords, year, month);
        List<DailyRecord> previousMonth;
        
        if (month == 1) {
            previousMonth = healthService.getMonthlyRecords(dailyRecords, year - 1, 12);
        } else {
            previousMonth = healthService.getMonthlyRecords(dailyRecords, year, month - 1);
        }
        
        double currentAvg = healthService.calculateAverageWeight(currentMonth);
        double previousAvg = healthService.calculateAverageWeight(previousMonth);
        double weightChange = currentAvg - previousAvg;
        double changePercent = previousAvg > 0 ? (weightChange / previousAvg) * 100 : 0;
        
        System.out.println("\n========================================");
        System.out.println("              月统计报告");
        System.out.println("========================================");
        System.out.printf("统计月份: %d年%d月\n", year, month);
        System.out.println("----------------------------------------");
        
        if (currentMonth.isEmpty()) {
            System.out.println("本月暂无记录");
        } else {
            System.out.printf("本月记录数: %d 条\n", currentMonth.size());
            System.out.printf("本月平均体重: %.1fkg\n", currentAvg);
            
            if (!previousMonth.isEmpty()) {
                System.out.printf("上月平均体重: %.1fkg\n", previousAvg);
                System.out.printf("体重变化: %+.1fkg (%.1f%%)\n", weightChange, changePercent);
                
                DailyRecord latestRecord = currentMonth.get(currentMonth.size() - 1);
                String advice = healthService.getHealthAdvice(weightChange, latestRecord.getBmi());
                System.out.println("\n健康建议: " + advice);
                
                System.out.println(healthService.generateWeightChart(currentMonth));
            } else {
                System.out.println("上月暂无记录，无法计算环比");
                System.out.println(healthService.generateWeightChart(currentMonth));
            }
        }
    }
    
    private static void showCurrentPersonInfo() {
        if (currentPerson == null) {
            System.out.println("尚未录入个人信息，请先录入基本信息！");
            return;
        }
        
        System.out.println("\n========== 当前个人信息 ==========");
        System.out.println(currentPerson);
        
        double bmi = healthService.calculateBMI(currentPerson.getInitialWeight(), currentPerson.getHeight());
        double metabolism = healthService.calculateDailyMetabolism(currentPerson, currentPerson.getInitialWeight());
        
        System.out.printf("BMI: %.1f (%s)\n", bmi, healthService.getBMIStatus(bmi));
        System.out.printf("每日基础代谢量: %.1f 千卡\n", metabolism);
        System.out.printf("总记录数: %d 条\n", dailyRecords.size());
    }
    
    private static DailyRecord findRecordByDate(LocalDate date) {
        for (DailyRecord record : dailyRecords) {
            if (record.getDate().equals(date)) {
                return record;
            }
        }
        return null;
    }
    
    private static int getPositiveInteger() {
        while (true) {
            try {
                int value = Integer.parseInt(scanner.nextLine());
                if (value > 0) {
                    return value;
                }
                System.out.print("请输入大于0的数字: ");
            } catch (NumberFormatException e) {
                System.out.print("输入无效，请输入数字: ");
            }
        }
    }
    
    private static double getPositiveDouble() {
        while (true) {
            try {
                double value = Double.parseDouble(scanner.nextLine());
                if (value > 0) {
                    return value;
                }
                System.out.print("请输入大于0的数字: ");
            } catch (NumberFormatException e) {
                System.out.print("输入无效，请输入数字: ");
            }
        }
    }
    
    private static double getNonNegativeDouble() {
        while (true) {
            try {
                double value = Double.parseDouble(scanner.nextLine());
                if (value >= 0) {
                    return value;
                }
                System.out.print("请输入非负数字: ");
            } catch (NumberFormatException e) {
                System.out.print("输入无效，请输入数字: ");
            }
        }
    }
}