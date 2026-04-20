package com.healthmanager.util;

import com.healthmanager.model.PersonInfo;
import com.healthmanager.model.DailyRecord;

import java.io.*;
import java.util.ArrayList;
import java.util.List;

public class DataManager {
    private static final String DATA_DIR = "health_data";
    private static final String PERSON_INFO_FILE = DATA_DIR + File.separator + "person_info.dat";
    private static final String DAILY_RECORDS_FILE = DATA_DIR + File.separator + "daily_records.dat";
    
    public DataManager() {
        ensureDataDirectoryExists();
    }
    
    private void ensureDataDirectoryExists() {
        File dir = new File(DATA_DIR);
        if (!dir.exists()) {
            dir.mkdirs();
        }
    }
    
    public void savePersonInfo(PersonInfo personInfo) {
        try (ObjectOutputStream oos = new ObjectOutputStream(new FileOutputStream(PERSON_INFO_FILE))) {
            oos.writeObject(personInfo);
            System.out.println("个人信息已保存");
        } catch (IOException e) {
            System.err.println("保存个人信息失败: " + e.getMessage());
        }
    }
    
    public PersonInfo loadPersonInfo() {
        File file = new File(PERSON_INFO_FILE);
        if (!file.exists()) {
            return null;
        }
        
        try (ObjectInputStream ois = new ObjectInputStream(new FileInputStream(PERSON_INFO_FILE))) {
            return (PersonInfo) ois.readObject();
        } catch (IOException | ClassNotFoundException e) {
            System.err.println("加载个人信息失败: " + e.getMessage());
            return null;
        }
    }
    
    public void saveDailyRecords(List<DailyRecord> records) {
        try (ObjectOutputStream oos = new ObjectOutputStream(new FileOutputStream(DAILY_RECORDS_FILE))) {
            oos.writeObject(records);
            System.out.println("每日记录已保存");
        } catch (IOException e) {
            System.err.println("保存每日记录失败: " + e.getMessage());
        }
    }
    
    @SuppressWarnings("unchecked")
    public List<DailyRecord> loadDailyRecords() {
        File file = new File(DAILY_RECORDS_FILE);
        if (!file.exists()) {
            return new ArrayList<>();
        }
        
        try (ObjectInputStream ois = new ObjectInputStream(new FileInputStream(DAILY_RECORDS_FILE))) {
            return (List<DailyRecord>) ois.readObject();
        } catch (IOException | ClassNotFoundException e) {
            System.err.println("加载每日记录失败: " + e.getMessage());
            return new ArrayList<>();
        }
    }
}