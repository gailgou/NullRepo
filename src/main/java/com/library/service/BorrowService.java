package com.library.service;

import com.library.dao.DataManager;
import com.library.model.Book;
import com.library.model.BorrowRecord;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

public class BorrowService {
    private DataManager dataManager;
    private BookService bookService;
    private List<BorrowRecord> records;
    private static final int DEFAULT_LOAN_DAYS = 30;
    
    public BorrowService(DataManager dataManager, BookService bookService) {
        this.dataManager = dataManager;
        this.bookService = bookService;
        this.records = dataManager.loadRecords();
    }
    
    public boolean borrowBook(String isbn, String borrowerName) {
        return borrowBook(isbn, borrowerName, null, null);
    }
    
    public boolean borrowBook(String isbn, String borrowerName, LocalDate borrowDate, LocalDate dueDate) {
        Book book = bookService.findBookByIsbn(isbn);
        if (book == null) {
            System.out.println("错误：未找到ISBN为 " + isbn + " 的图书！");
            return false;
        }
        
        if (book.getAvailableCopies() <= 0) {
            System.out.println("错误：图书《" + book.getTitle() + "》当前无可用副本！");
            return false;
        }
        
        if (hasUnreturnedBook(isbn, borrowerName)) {
            System.out.println("错误：您已借阅过此书且尚未归还！");
            return false;
        }
        
        LocalDate actualBorrowDate = (borrowDate != null) ? borrowDate : LocalDate.now();
        LocalDate actualDueDate;
        
        if (dueDate != null) {
            if (dueDate.isBefore(actualBorrowDate)) {
                System.out.println("错误：应还日期不能早于借阅日期！");
                return false;
            }
            actualDueDate = dueDate;
        } else {
            actualDueDate = actualBorrowDate.plusDays(DEFAULT_LOAN_DAYS);
        }
        
        String recordId = generateRecordId();
        
        BorrowRecord record = new BorrowRecord(
            recordId, isbn, book.getTitle(), borrowerName, actualBorrowDate, actualDueDate
        );
        
        if (bookService.decreaseAvailableCopies(isbn)) {
            records.add(record);
            dataManager.saveRecords(records);
            System.out.println("借阅成功！");
            System.out.println("书名：" + book.getTitle());
            System.out.println("借阅人：" + borrowerName);
            System.out.println("借阅日期：" + formatDate(actualBorrowDate));
            System.out.println("应还日期：" + formatDate(actualDueDate));
            return true;
        }
        
        return false;
    }
    
    public boolean returnBook(String isbn, String borrowerName) {
        BorrowRecord unreturnedRecord = findUnreturnedRecord(isbn, borrowerName);
        if (unreturnedRecord == null) {
            System.out.println("错误：未找到该借阅人对此书的未归还记录！");
            return false;
        }
        
        Book book = bookService.findBookByIsbn(isbn);
        if (book == null) {
            System.out.println("错误：未找到ISBN为 " + isbn + " 的图书！");
            return false;
        }
        
        unreturnedRecord.setReturned(true);
        unreturnedRecord.setReturnDate(LocalDate.now());
        
        if (bookService.increaseAvailableCopies(isbn)) {
            dataManager.saveRecords(records);
            System.out.println("归还成功！");
            System.out.println("书名：" + book.getTitle());
            System.out.println("借阅人：" + borrowerName);
            System.out.println("实际归还日期：" + formatDate(LocalDate.now()));
            
            long overdueDays = unreturnedRecord.getOverdueDays();
            if (overdueDays > 0) {
                System.out.println("⚠️  超期归还，超期天数：" + overdueDays + " 天");
            }
            
            return true;
        }
        
        return false;
    }
    
    private boolean hasUnreturnedBook(String isbn, String borrowerName) {
        for (BorrowRecord record : records) {
            if (!record.isReturned() && 
                record.getIsbn().equals(isbn) && 
                record.getBorrowerName().equals(borrowerName)) {
                return true;
            }
        }
        return false;
    }
    
    private BorrowRecord findUnreturnedRecord(String isbn, String borrowerName) {
        for (BorrowRecord record : records) {
            if (!record.isReturned() && 
                record.getIsbn().equals(isbn) && 
                record.getBorrowerName().equals(borrowerName)) {
                return record;
            }
        }
        return null;
    }
    
    public List<BorrowRecord> getCurrentlyBorrowedBooks() {
        List<BorrowRecord> result = new ArrayList<>();
        for (BorrowRecord record : records) {
            if (!record.isReturned()) {
                result.add(record);
            }
        }
        return result;
    }
    
    public List<BorrowRecord> getBorrowHistoryByBorrower(String borrowerName) {
        List<BorrowRecord> result = new ArrayList<>();
        for (BorrowRecord record : records) {
            if (record.getBorrowerName().equals(borrowerName)) {
                result.add(record);
            }
        }
        return result;
    }
    
    public List<BorrowRecord> getAllRecords() {
        return new ArrayList<>(records);
    }
    
    public List<BorrowRecord> getOverdueRecords() {
        List<BorrowRecord> result = new ArrayList<>();
        for (BorrowRecord record : records) {
            if (record.isOverdue()) {
                result.add(record);
            }
        }
        return result;
    }
    
    private String generateRecordId() {
        return "BR" + System.currentTimeMillis() + UUID.randomUUID().toString().substring(0, 4).toUpperCase();
    }
    
    private String formatDate(LocalDate date) {
        return date.format(DateTimeFormatter.ofPattern("yyyy-MM-dd"));
    }
    
    public void saveData() {
        dataManager.saveRecords(records);
    }
}
