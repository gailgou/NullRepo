package com.healthmanager.model;

import java.io.Serializable;
import java.time.LocalDate;

public class DailyRecord implements Serializable {
    private static final long serialVersionUID = 1L;
    
    private LocalDate date;
    private double weight;
    private double exerciseMinutes;
    private double calorieIntake;
    private double bmi;
    private double dailyMetabolism;
    
    public DailyRecord() {}
    
    public DailyRecord(LocalDate date, double weight, double exerciseMinutes, double calorieIntake) {
        this.date = date;
        this.weight = weight;
        this.exerciseMinutes = exerciseMinutes;
        this.calorieIntake = calorieIntake;
    }
    
    public LocalDate getDate() { return date; }
    public void setDate(LocalDate date) { this.date = date; }
    
    public double getWeight() { return weight; }
    public void setWeight(double weight) { this.weight = weight; }
    
    public double getExerciseMinutes() { return exerciseMinutes; }
    public void setExerciseMinutes(double exerciseMinutes) { this.exerciseMinutes = exerciseMinutes; }
    
    public double getCalorieIntake() { return calorieIntake; }
    public void setCalorieIntake(double calorieIntake) { this.calorieIntake = calorieIntake; }
    
    public double getBmi() { return bmi; }
    public void setBmi(double bmi) { this.bmi = bmi; }
    
    public double getDailyMetabolism() { return dailyMetabolism; }
    public void setDailyMetabolism(double dailyMetabolism) { this.dailyMetabolism = dailyMetabolism; }
    
    @Override
    public String toString() {
        return String.format("日期: %s, 体重: %.1fkg, 运动时长: %.1f分钟, 摄入热量: %.1f千卡, BMI: %.1f, 代谢量: %.1f千卡",
                date, weight, exerciseMinutes, calorieIntake, bmi, dailyMetabolism);
    }
}