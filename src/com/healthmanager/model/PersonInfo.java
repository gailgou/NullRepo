package com.healthmanager.model;

import java.io.Serializable;

public class PersonInfo implements Serializable {
    private static final long serialVersionUID = 1L;
    
    private String name;
    private int age;
    private String gender;
    private double height;
    private double initialWeight;
    
    public PersonInfo() {}
    
    public PersonInfo(String name, int age, String gender, double height, double initialWeight) {
        this.name = name;
        this.age = age;
        this.gender = gender;
        this.height = height;
        this.initialWeight = initialWeight;
    }
    
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    
    public int getAge() { return age; }
    public void setAge(int age) { this.age = age; }
    
    public String getGender() { return gender; }
    public void setGender(String gender) { this.gender = gender; }
    
    public double getHeight() { return height; }
    public void setHeight(double height) { this.height = height; }
    
    public double getInitialWeight() { return initialWeight; }
    public void setInitialWeight(double initialWeight) { this.initialWeight = initialWeight; }
    
    @Override
    public String toString() {
        return String.format("姓名: %s, 年龄: %d岁, 性别: %s, 身高: %.1fcm, 初始体重: %.1fkg",
                name, age, gender, height, initialWeight);
    }
}