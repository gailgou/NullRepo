package com.library.dao;

import com.library.model.Book;
import com.library.model.BorrowRecord;

import java.io.*;
import java.util.ArrayList;
import java.util.List;

public class DataManager {
    private static final String BOOKS_FILE = "data/books.dat";
    private static final String RECORDS_FILE = "data/records.dat";
    
    public DataManager() {
        ensureDataDirectoryExists();
    }
    
    private void ensureDataDirectoryExists() {
        File dataDir = new File("data");
        if (!dataDir.exists()) {
            dataDir.mkdirs();
        }
    }
    
    public void saveBooks(List<Book> books) {
        try (ObjectOutputStream oos = new ObjectOutputStream(new FileOutputStream(BOOKS_FILE))) {
            oos.writeObject(books);
        } catch (IOException e) {
            System.err.println("保存图书数据失败: " + e.getMessage());
        }
    }
    
    @SuppressWarnings("unchecked")
    public List<Book> loadBooks() {
        List<Book> books = new ArrayList<>();
        File file = new File(BOOKS_FILE);
        if (!file.exists()) {
            return books;
        }
        
        try (ObjectInputStream ois = new ObjectInputStream(new FileInputStream(file))) {
            Object obj = ois.readObject();
            if (obj instanceof List) {
                books = (List<Book>) obj;
            }
        } catch (IOException | ClassNotFoundException e) {
            System.err.println("加载图书数据失败: " + e.getMessage());
        }
        
        return books;
    }
    
    public void saveRecords(List<BorrowRecord> records) {
        try (ObjectOutputStream oos = new ObjectOutputStream(new FileOutputStream(RECORDS_FILE))) {
            oos.writeObject(records);
        } catch (IOException e) {
            System.err.println("保存借阅记录失败: " + e.getMessage());
        }
    }
    
    @SuppressWarnings("unchecked")
    public List<BorrowRecord> loadRecords() {
        List<BorrowRecord> records = new ArrayList<>();
        File file = new File(RECORDS_FILE);
        if (!file.exists()) {
            return records;
        }
        
        try (ObjectInputStream ois = new ObjectInputStream(new FileInputStream(file))) {
            Object obj = ois.readObject();
            if (obj instanceof List) {
                records = (List<BorrowRecord>) obj;
            }
        } catch (IOException | ClassNotFoundException e) {
            System.err.println("加载借阅记录失败: " + e.getMessage());
        }
        
        return records;
    }
}
