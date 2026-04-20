package com.library.service;

import com.library.dao.DataManager;
import com.library.model.Book;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class BookService {
    private DataManager dataManager;
    private List<Book> books;
    
    public BookService(DataManager dataManager) {
        this.dataManager = dataManager;
        this.books = dataManager.loadBooks();
    }
    
    public boolean addBook(String isbn, String title, String author, String category,
                           LocalDate publishDate, String publisher, int totalCopies) {
        if (isBookExists(isbn)) {
            System.out.println("错误：ISBN为 " + isbn + " 的图书已存在！");
            return false;
        }
        
        Book book = new Book(isbn, title, author, category, publishDate, publisher, totalCopies);
        books.add(book);
        dataManager.saveBooks(books);
        System.out.println("图书添加成功：" + title);
        return true;
    }
    
    public boolean updateBookCopies(String isbn, int additionalCopies) {
        Book book = findBookByIsbn(isbn);
        if (book == null) {
            System.out.println("错误：未找到ISBN为 " + isbn + " 的图书！");
            return false;
        }
        
        book.setTotalCopies(book.getTotalCopies() + additionalCopies);
        book.setAvailableCopies(book.getAvailableCopies() + additionalCopies);
        dataManager.saveBooks(books);
        System.out.println("图书库存更新成功，新增 " + additionalCopies + " 本");
        return true;
    }
    
    public Book findBookByIsbn(String isbn) {
        for (Book book : books) {
            if (book.getIsbn().equals(isbn)) {
                return book;
            }
        }
        return null;
    }
    
    public boolean isBookExists(String isbn) {
        return findBookByIsbn(isbn) != null;
    }
    
    public List<Book> searchBooksByTitle(String keyword) {
        List<Book> result = new ArrayList<>();
        for (Book book : books) {
            if (book.getTitle().toLowerCase().contains(keyword.toLowerCase())) {
                result.add(book);
            }
        }
        return result;
    }
    
    public List<Book> searchBooksByCategory(String keyword) {
        List<Book> result = new ArrayList<>();
        for (Book book : books) {
            if (book.getCategory().toLowerCase().contains(keyword.toLowerCase())) {
                result.add(book);
            }
        }
        return result;
    }
    
    public List<Book> searchBooks(String keyword) {
        List<Book> result = new ArrayList<>();
        Set<String> addedIsbns = new HashSet<>();
        
        for (Book book : books) {
            String isbn = book.getIsbn();
            if (!addedIsbns.contains(isbn) && 
                (book.getTitle().toLowerCase().contains(keyword.toLowerCase()) ||
                 book.getCategory().toLowerCase().contains(keyword.toLowerCase()))) {
                result.add(book);
                addedIsbns.add(isbn);
            }
        }
        return result;
    }
    
    public Set<String> getAllCategories() {
        Set<String> categories = new HashSet<>();
        for (Book book : books) {
            categories.add(book.getCategory());
        }
        return categories;
    }
    
    public List<Book> getAllBooks() {
        return new ArrayList<>(books);
    }
    
    public boolean decreaseAvailableCopies(String isbn) {
        Book book = findBookByIsbn(isbn);
        if (book == null || book.getAvailableCopies() <= 0) {
            return false;
        }
        book.setAvailableCopies(book.getAvailableCopies() - 1);
        dataManager.saveBooks(books);
        return true;
    }
    
    public boolean increaseAvailableCopies(String isbn) {
        Book book = findBookByIsbn(isbn);
        if (book == null) {
            return false;
        }
        book.setAvailableCopies(book.getAvailableCopies() + 1);
        dataManager.saveBooks(books);
        return true;
    }
    
    public void saveData() {
        dataManager.saveBooks(books);
    }
}
