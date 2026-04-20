package com.healthmanager.service;

import com.healthmanager.model.PersonInfo;
import com.healthmanager.model.DailyRecord;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;

public class HealthService {
    
    public double calculateBMI(double weight, double height) {
        double heightInMeters = height / 100.0;
        return weight / (heightInMeters * heightInMeters);
    }
    
    public double calculateDailyMetabolism(PersonInfo person, double weight) {
        if (person.getGender().equalsIgnoreCase("男")) {
            return 88.362 + (13.397 * weight) + (4.799 * person.getHeight()) - (5.677 * person.getAge());
        } else {
            return 447.593 + (9.247 * weight) + (3.098 * person.getHeight()) - (4.330 * person.getAge());
        }
    }
    
    public String getBMIStatus(double bmi) {
        if (bmi < 18.5) {
            return "偏瘦";
        } else if (bmi < 24) {
            return "正常";
        } else if (bmi < 28) {
            return "偏胖";
        } else {
            return "肥胖";
        }
    }
    
    public double calculateExerciseCalories(double weight, double exerciseMinutes) {
        return weight * (exerciseMinutes / 60.0) * 5.0;
    }
    
    public String getDetailedHealthAdvice(PersonInfo person, DailyRecord currentRecord, 
                                            double weeklyWeightChange, List<DailyRecord> weeklyRecords) {
        StringBuilder advice = new StringBuilder("\n========== 详细健康分析 ==========\n\n");
        
        double currentWeight = currentRecord.getWeight();
        double calorieIntake = currentRecord.getCalorieIntake();
        double exerciseMinutes = currentRecord.getExerciseMinutes();
        double bmr = currentRecord.getDailyMetabolism();
        double exerciseCalories = calculateExerciseCalories(currentWeight, exerciseMinutes);
        double totalExpenditure = bmr + exerciseCalories;
        double calorieBalance = calorieIntake - totalExpenditure;
        
        advice.append(String.format("【热量平衡分析】\n"));
        advice.append(String.format("  基础代谢率(BMR): %.1f 千卡/天\n", bmr));
        advice.append(String.format("  运动消耗估算: %.1f 千卡\n", exerciseCalories));
        advice.append(String.format("  今日总消耗估算: %.1f 千卡\n", totalExpenditure));
        advice.append(String.format("  今日摄入热量: %.1f 千卡\n", calorieIntake));
        advice.append(String.format("  热量平衡: %+.1f 千卡\n", calorieBalance));
        
        if (calorieBalance > 500) {
            advice.append(String.format("  ⚠️ 热量盈余过高(+%.1f千卡)，约可增重 %.1f 公斤\n", 
                    calorieBalance, calorieBalance / 7700.0));
            advice.append("  建议: 减少高热量食物摄入，或增加运动消耗\n");
        } else if (calorieBalance > 200) {
            advice.append(String.format("  ℹ️ 轻微热量盈余(+%.1f千卡)，长期可能导致体重缓慢增加\n", calorieBalance));
            advice.append("  建议: 可适当减少摄入或增加运动\n");
        } else if (calorieBalance > -300) {
            advice.append(String.format("  ✅ 热量接近平衡(%+.1f千卡)，有助于维持当前体重\n", calorieBalance));
        } else if (calorieBalance > -800) {
            advice.append(String.format("  ℹ️ 热量缺口(-%.1f千卡)，约可每周减重 %.1f 公斤\n", 
                    -calorieBalance, (-calorieBalance * 7) / 7700.0));
            advice.append("  建议: 这个减重速度是健康可持续的\n");
        } else {
            advice.append(String.format("  ⚠️ 热量缺口过大(-%.1f千卡)，减重速度过快\n", -calorieBalance));
            advice.append("  建议: 请保证基础营养摄入，避免损害健康\n");
        }
        
        advice.append("\n【运动分析】\n");
        if (exerciseMinutes <= 0) {
            advice.append("  ⚠️ 今日无运动记录\n");
            advice.append("  建议: 世界卫生组织推荐每周至少150分钟中等强度运动\n");
            advice.append("  可尝试每天30分钟快走、慢跑、骑车等有氧运动\n");
        } else if (exerciseMinutes < 30) {
            advice.append(String.format("  ℹ️ 今日运动 %.1f 分钟，略低于推荐量\n", exerciseMinutes));
            advice.append("  建议: 每天运动30-60分钟效果更佳\n");
        } else if (exerciseMinutes < 90) {
            advice.append(String.format("  ✅ 今日运动 %.1f 分钟，运动时长良好\n", exerciseMinutes));
        } else {
            advice.append(String.format("  ℹ️ 今日运动 %.1f 分钟，运动量较大\n", exerciseMinutes));
            advice.append("  建议: 注意运动后恢复，避免过度训练\n");
        }
        
        advice.append("\n【体重变化分析】\n");
        if (Math.abs(weeklyWeightChange) > 0.01) {
            advice.append(String.format("  本周体重变化: %+.1f 公斤\n", weeklyWeightChange));
            
            double monthlyEstimate = weeklyWeightChange * 4;
            if (Math.abs(monthlyEstimate) > 4) {
                advice.append(String.format("  ⚠️ 按此趋势，每月可能变化约 %+.1f 公斤，速度过快\n", monthlyEstimate));
                if (weeklyWeightChange > 0) {
                    advice.append("  建议: 体重增长过快，需控制饮食并增加运动\n");
                } else {
                    advice.append("  建议: 体重下降过快，需注意营养摄入，避免节食\n");
                }
            } else if (Math.abs(monthlyEstimate) > 1) {
                advice.append(String.format("  ℹ️ 按此趋势，每月可能变化约 %+.1f 公斤\n", monthlyEstimate));
                if (weeklyWeightChange > 0) {
                    advice.append("  建议: 体重缓慢增加，注意保持运动习惯\n");
                } else {
                    advice.append("  建议: 体重缓慢下降，这是健康的减重速度\n");
                }
            } else {
                advice.append("  ✅ 体重基本稳定，继续保持\n");
            }
        } else {
            advice.append("  本周体重无明显变化\n");
        }
        
        advice.append("\n【BMI分析】\n");
        double bmi = currentRecord.getBmi();
        String bmiStatus = getBMIStatus(bmi);
        advice.append(String.format("  当前BMI: %.1f (%s)\n", bmi, bmiStatus));
        
        if (bmiStatus.equals("偏瘦")) {
            advice.append("  建议: 可适当增加力量训练，促进肌肉增长，同时保证营养摄入\n");
            advice.append("  目标BMI范围: 18.5-23.9\n");
        } else if (bmiStatus.equals("正常")) {
            advice.append("  ✅ BMI处于正常范围，继续保持健康的生活方式\n");
        } else if (bmiStatus.equals("偏胖")) {
            advice.append("  建议: 控制饮食，增加有氧运动，逐步减轻体重\n");
            advice.append("  目标BMI范围: 18.5-23.9\n");
        } else {
            advice.append("  ⚠️ BMI处于肥胖范围，建议咨询医生或营养师\n");
            advice.append("  制定个性化的健康管理计划\n");
        }
        
        advice.append("\n【综合建议】\n");
        
        if (bmi > 28) {
            advice.append("  1. 建议优先咨询医生，了解肥胖相关的健康风险\n");
            advice.append("  2. 在专业指导下制定减重计划，避免盲目节食\n");
            advice.append("  3. 从低强度运动开始，如每天步行30分钟\n");
        } else if (bmi > 24) {
            advice.append("  1. 每天保持30-60分钟中等强度有氧运动\n");
            advice.append("  2. 控制精制碳水和高糖食物摄入\n");
            advice.append("  3. 每周监测体重，目标每月减重1-2公斤\n");
        } else if (bmi < 18.5) {
            advice.append("  1. 适当增加热量摄入，每天比基础代谢多摄入300-500千卡\n");
            advice.append("  2. 增加力量训练，促进肌肉增长\n");
            advice.append("  3. 保证蛋白质摄入，每公斤体重1.6-2.2克蛋白质\n");
        } else {
            advice.append("  1. 继续保持规律运动，每周150分钟中等强度运动\n");
            advice.append("  2. 均衡饮食，保证蛋白质、碳水、脂肪的合理比例\n");
            advice.append("  3. 保持良好睡眠，充足睡眠有助于体重管理\n");
        }
        
        if (calorieIntake > totalExpenditure + 300 && weeklyWeightChange > 0) {
            advice.append("  4. 当前热量摄入高于消耗，这可能是体重增加的原因\n");
            advice.append("  建议减少高油高糖食物，或增加运动消耗\n");
        } else if (calorieIntake < totalExpenditure - 300 && weeklyWeightChange < -1) {
            advice.append("  4. 当前热量缺口较大，体重下降明显\n");
            advice.append("  如果是刻意减重，这个速度是健康的；如果不是，请适当增加摄入\n");
        }
        
        advice.append("========================================\n");
        
        return advice.toString();
    }
    
    public String getHealthAdvice(double weightChange, double currentBMI) {
        StringBuilder advice = new StringBuilder();
        
        if (Math.abs(weightChange) > 2) {
            if (weightChange > 0) {
                advice.append("体重增长过快，建议控制饮食并增加运动。");
            } else {
                advice.append("体重下降过快，请注意营养均衡，适当增加摄入。");
            }
        } else if (Math.abs(weightChange) > 0.5) {
            if (weightChange > 0) {
                advice.append("体重略有增加，建议保持运动习惯。");
            } else {
                advice.append("体重略有下降，继续保持良好的生活习惯。");
            }
        } else {
            advice.append("体重保持稳定，继续保持当前的生活方式。");
        }
        
        String bmiStatus = getBMIStatus(currentBMI);
        if (!bmiStatus.equals("正常")) {
            if (bmiStatus.equals("偏瘦")) {
                advice.append(" 当前BMI偏瘦，建议适当增加营养摄入。");
            } else if (bmiStatus.equals("偏胖")) {
                advice.append(" 当前BMI偏胖，建议控制饮食并增加运动。");
            } else {
                advice.append(" 当前BMI处于肥胖范围，建议咨询医生制定健康计划。");
            }
        }
        
        return advice.toString();
    }
    
    public List<DailyRecord> getRecordsByDateRange(List<DailyRecord> records, LocalDate startDate, LocalDate endDate) {
        return records.stream()
                .filter(r -> !r.getDate().isBefore(startDate) && !r.getDate().isAfter(endDate))
                .sorted(Comparator.comparing(DailyRecord::getDate))
                .collect(Collectors.toList());
    }
    
    public double calculateAverageWeight(List<DailyRecord> records) {
        if (records.isEmpty()) return 0.0;
        return records.stream().mapToDouble(DailyRecord::getWeight).average().orElse(0.0);
    }
    
    public double calculateWeightChange(List<DailyRecord> currentPeriod, List<DailyRecord> previousPeriod) {
        double currentAvg = calculateAverageWeight(currentPeriod);
        double previousAvg = calculateAverageWeight(previousPeriod);
        return currentAvg - previousAvg;
    }
    
    public String generateWeightChart(List<DailyRecord> records) {
        if (records.isEmpty()) {
            return "暂无数据可展示";
        }
        
        List<DailyRecord> sortedRecords = records.stream()
                .sorted(Comparator.comparing(DailyRecord::getDate))
                .collect(Collectors.toList());
        
        double minWeight = sortedRecords.stream().mapToDouble(DailyRecord::getWeight).min().orElse(0);
        double maxWeight = sortedRecords.stream().mapToDouble(DailyRecord::getWeight).max().orElse(0);
        double range = maxWeight - minWeight;
        if (range == 0) range = 1;
        
        int chartHeight = 10;
        StringBuilder chart = new StringBuilder("\n体重趋势图（向上=增重，向下=减重）\n");
        chart.append("----------------------------------------\n");
        
        for (int i = chartHeight; i >= 0; i--) {
            double weightValue = minWeight + (range * i / chartHeight);
            chart.append(String.format("%5.1fkg | ", weightValue));
            
            for (DailyRecord record : sortedRecords) {
                int position = (int) ((record.getWeight() - minWeight) * chartHeight / range);
                if (position == i) {
                    chart.append("●  ");
                } else {
                    chart.append("   ");
                }
            }
            chart.append("\n");
        }
        
        chart.append("----------------------------------------\n");
        chart.append("        ");
        for (DailyRecord record : sortedRecords) {
            chart.append(String.format("%02d ", record.getDate().getDayOfMonth()));
        }
        chart.append("\n        ");
        for (DailyRecord record : sortedRecords) {
            chart.append(String.format("%02d ", record.getDate().getMonthValue()));
        }
        chart.append(" (日/月)\n");
        
        return chart.toString();
    }
    
    public List<DailyRecord> getWeeklyRecords(List<DailyRecord> records, LocalDate weekEndDate) {
        LocalDate weekStartDate = weekEndDate.minusDays(6);
        return getRecordsByDateRange(records, weekStartDate, weekEndDate);
    }
    
    public List<DailyRecord> getMonthlyRecords(List<DailyRecord> records, int year, int month) {
        LocalDate monthStart = LocalDate.of(year, month, 1);
        LocalDate monthEnd = monthStart.plusMonths(1).minusDays(1);
        return getRecordsByDateRange(records, monthStart, monthEnd);
    }
}