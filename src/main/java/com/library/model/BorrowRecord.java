package com.library.model;

import java.io.Serializable;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

public class BorrowRecord implements Serializable {
    private static final long serialVersionUID = 1L;
    
    private String recordId;
    private String isbn;
    private String bookTitle;
    private String borrowerName;
    private LocalDate borrowDate;
    private LocalDate dueDate;
    private LocalDate returnDate;
    private boolean isReturned;
    
    public BorrowRecord() {
    }
    
    public BorrowRecord(String recordId, String isbn, String bookTitle, 
                        String borrowerName, LocalDate borrowDate, LocalDate dueDate) {
        this.recordId = recordId;
        this.isbn = isbn;
        this.bookTitle = bookTitle;
        this.borrowerName = borrowerName;
        this.borrowDate = borrowDate;
        this.dueDate = dueDate;
        this.isReturned = false;
        this.returnDate = null;
    }
    
    public boolean isOverdue() {
        if (isReturned || dueDate == null) {
            return false;
        }
        return LocalDate.now().isAfter(dueDate);
    }
    
    public long getOverdueDays() {
        if (!isOverdue()) {
            return 0;
        }
        LocalDate referenceDate = returnDate != null ? returnDate : LocalDate.now();
        return ChronoUnit.DAYS.between(dueDate, referenceDate);
    }
    
    public String getRecordId() {
        return recordId;
    }
    
    public void setRecordId(String recordId) {
        this.recordId = recordId;
    }
    
    public String getIsbn() {
        return isbn;
    }
    
    public void setIsbn(String isbn) {
        this.isbn = isbn;
    }
    
    public String getBookTitle() {
        return bookTitle;
    }
    
    public void setBookTitle(String bookTitle) {
        this.bookTitle = bookTitle;
    }
    
    public String getBorrowerName() {
        return borrowerName;
    }
    
    public void setBorrowerName(String borrowerName) {
        this.borrowerName = borrowerName;
    }
    
    public LocalDate getBorrowDate() {
        return borrowDate;
    }
    
    public void setBorrowDate(LocalDate borrowDate) {
        this.borrowDate = borrowDate;
    }
    
    public LocalDate getDueDate() {
        return dueDate;
    }
    
    public void setDueDate(LocalDate dueDate) {
        this.dueDate = dueDate;
    }
    
    public LocalDate getReturnDate() {
        return returnDate;
    }
    
    public void setReturnDate(LocalDate returnDate) {
        this.returnDate = returnDate;
    }
    
    public boolean isReturned() {
        return isReturned;
    }
    
    public void setReturned(boolean returned) {
        isReturned = returned;
    }
    
    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        sb.append("借阅记录{");
        sb.append("记录编号='").append(recordId).append('\'');
        sb.append(", ISBN='").append(isbn).append('\'');
        sb.append(", 书名='").append(bookTitle).append('\'');
        sb.append(", 借阅人='").append(borrowerName).append('\'');
        sb.append(", 借阅日期=").append(borrowDate);
        sb.append(", 应还日期=").append(dueDate);
        sb.append(", 状态=").append(isReturned ? "已归还" : "借阅中");
        
        if (isReturned) {
            sb.append(", 实际归还日期=").append(returnDate);
        } else if (isOverdue()) {
            sb.append(", 超期状态=已超期, 超期天数=").append(getOverdueDays());
        } else {
            sb.append(", 超期状态=正常");
        }
        
        sb.append('}');
        return sb.toString();
    }
}
