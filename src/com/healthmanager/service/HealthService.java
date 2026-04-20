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
        StringBuilder chart = new StringBuilder("\n体重趋势图\n");
        chart.append("----------------------------------------\n");
        
        for (int i = chartHeight; i >= 0; i--) {
            double weightValue = maxWeight - (range * i / chartHeight);
            chart.append(String.format("%5.1fkg | ", weightValue));
            
            for (DailyRecord record : sortedRecords) {
                int position = (int) ((maxWeight - record.getWeight()) * chartHeight / range);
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