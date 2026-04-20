package com.library;

import com.library.dao.DataManager;
import com.library.model.Book;
import com.library.model.BorrowRecord;
import com.library.service.BookService;
import com.library.service.BorrowService;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Scanner;
import java.util.Set;

public class LibraryManagementSystem {
    private Scanner scanner;
    private BookService bookService;
    private BorrowService borrowService;
    private DateTimeFormatter dateFormatter;
    private boolean running;
    
    public LibraryManagementSystem() {
        scanner = new Scanner(System.in);
        dateFormatter = DateTimeFormatter.ofPattern("yyyy-MM-dd");
        DataManager dataManager = new DataManager();
        bookService = new BookService(dataManager);
        borrowService = new BorrowService(dataManager, bookService);
        running = true;
    }
    
    public void start() {
        printWelcomeMessage();
        while (running) {
            printMainMenu();
            int choice = getMenuChoice();
            handleMenuChoice(choice);
        }
        printExitMessage();
        scanner.close();
    }
    
    private void printWelcomeMessage() {
        System.out.println("\n================================================");
        System.out.println("      欢迎使用图书管理系统 V1.0");
        System.out.println("================================================");
        System.out.println("当前时间: " + LocalDate.now().format(dateFormatter));
        System.out.println("================================================");
    }
    
    private void printMainMenu() {
        System.out.println("\n================================================");
        System.out.println("              主菜单");
        System.out.println("================================================");
        System.out.println("【1】图书管理");
        System.out.println("【2】借阅管理");
        System.out.println("【3】查询服务");
        System.out.println("【0】退出系统");
        System.out.println("================================================");
        System.out.print("请选择功能编号: ");
    }
    
    private int getMenuChoice() {
        try {
            String input = scanner.nextLine().trim();
            return Integer.parseInt(input);
        } catch (NumberFormatException e) {
            return -1;
        }
    }
    
    private void handleMenuChoice(int choice) {
        switch (choice) {
            case 1:
                handleBookManagement();
                break;
            case 2:
                handleBorrowManagement();
                break;
            case 3:
                handleQueryService();
                break;
            case 0:
                running = false;
                break;
            default:
                System.out.println("无效的选择，请重新输入！");
        }
    }
    
    private void handleBookManagement() {
        while (true) {
            System.out.println("\n================================================");
            System.out.println("              图书管理");
            System.out.println("================================================");
            System.out.println("【1】添加图书");
            System.out.println("【2】更新库存");
            System.out.println("【3】查看所有图书");
            System.out.println("【4】按ISBN查询图书");
            System.out.println("【5】按书名/分类查询图书");
            System.out.println("【6】查看所有分类");
            System.out.println("【0】返回主菜单");
            System.out.println("================================================");
            System.out.print("请选择功能编号: ");
            
            int choice = getMenuChoice();
            if (choice == 0) {
                break;
            }
            
            switch (choice) {
                case 1:
                    addBook();
                    break;
                case 2:
                    updateBookCopies();
                    break;
                case 3:
                    listAllBooks();
                    break;
                case 4:
                    queryBookByIsbn();
                    break;
                case 5:
                    searchBooks();
                    break;
                case 6:
                    listAllCategories();
                    break;
                default:
                    System.out.println("无效的选择，请重新输入！");
            }
        }
    }
    
    private void handleBorrowManagement() {
        while (true) {
            System.out.println("\n================================================");
            System.out.println("              借阅管理");
            System.out.println("================================================");
            System.out.println("【1】借书");
            System.out.println("【2】还书");
            System.out.println("【3】查看当前在借图书");
            System.out.println("【4】查看超期图书");
            System.out.println("【0】返回主菜单");
            System.out.println("================================================");
            System.out.print("请选择功能编号: ");
            
            int choice = getMenuChoice();
            if (choice == 0) {
                break;
            }
            
            switch (choice) {
                case 1:
                    borrowBook();
                    break;
                case 2:
                    returnBook();
                    break;
                case 3:
                    listCurrentlyBorrowedBooks();
                    break;
                case 4:
                    listOverdueBooks();
                    break;
                default:
                    System.out.println("无效的选择，请重新输入！");
            }
        }
    }
    
    private void handleQueryService() {
        while (true) {
            System.out.println("\n================================================");
            System.out.println("              查询服务");
            System.out.println("================================================");
            System.out.println("【1】查询个人借阅历史");
            System.out.println("【2】查询全馆借阅记录");
            System.out.println("【0】返回主菜单");
            System.out.println("================================================");
            System.out.print("请选择功能编号: ");
            
            int choice = getMenuChoice();
            if (choice == 0) {
                break;
            }
            
            switch (choice) {
                case 1:
                    queryPersonalHistory();
                    break;
                case 2:
                    queryAllRecords();
                    break;
                default:
                    System.out.println("无效的选择，请重新输入！");
            }
        }
    }
    
    private void addBook() {
        System.out.println("\n--- 添加图书 ---");
        System.out.print("请输入ISBN: ");
        String isbn = scanner.nextLine().trim();
        
        if (bookService.isBookExists(isbn)) {
            System.out.println("错误：ISBN为 " + isbn + " 的图书已存在！");
            return;
        }
        
        System.out.print("请输入书名: ");
        String title = scanner.nextLine().trim();
        
        System.out.print("请输入作者: ");
        String author = scanner.nextLine().trim();
        
        System.out.print("请输入分类: ");
        String category = scanner.nextLine().trim();
        
        System.out.print("请输入出版日期 (格式: yyyy-MM-dd): ");
        String dateStr = scanner.nextLine().trim();
        LocalDate publishDate;
        try {
            publishDate = LocalDate.parse(dateStr, dateFormatter);
        } catch (DateTimeParseException e) {
            System.out.println("日期格式错误！");
            return;
        }
        
        System.out.print("请输入出版社: ");
        String publisher = scanner.nextLine().trim();
        
        System.out.print("请输入总数量: ");
        int totalCopies;
        try {
            totalCopies = Integer.parseInt(scanner.nextLine().trim());
            if (totalCopies <= 0) {
                System.out.println("数量必须大于0！");
                return;
            }
        } catch (NumberFormatException e) {
            System.out.println("数量格式错误！");
            return;
        }
        
        bookService.addBook(isbn, title, author, category, publishDate, publisher, totalCopies);
    }
    
    private void updateBookCopies() {
        List<Book> allBooks = bookService.getAllBooks();
        if (allBooks.isEmpty()) {
            System.out.println("\n⚠️  暂无图书数据，无法更新库存！");
            System.out.println("请先添加图书。");
            return;
        }
        
        System.out.println("\n--- 更新库存 ---");
        System.out.print("请输入ISBN: ");
        String isbn = scanner.nextLine().trim();
        
        System.out.print("请输入新增数量: ");
        int additionalCopies;
        try {
            additionalCopies = Integer.parseInt(scanner.nextLine().trim());
            if (additionalCopies <= 0) {
                System.out.println("新增数量必须大于0！");
                return;
            }
        } catch (NumberFormatException e) {
            System.out.println("数量格式错误！");
            return;
        }
        
        bookService.updateBookCopies(isbn, additionalCopies);
    }
    
    private void listAllBooks() {
        System.out.println("\n--- 所有图书列表 ---");
        List<Book> books = bookService.getAllBooks();
        if (books.isEmpty()) {
            System.out.println("暂无图书数据。");
            return;
        }
        for (int i = 0; i < books.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + books.get(i));
        }
        System.out.println("共 " + books.size() + " 本图书。");
    }
    
    private void queryBookByIsbn() {
        System.out.println("\n--- 按ISBN查询图书 ---");
        System.out.print("请输入ISBN: ");
        String isbn = scanner.nextLine().trim();
        
        Book book = bookService.findBookByIsbn(isbn);
        if (book != null) {
            System.out.println("查询结果：");
            System.out.println(book);
        } else {
            System.out.println("未找到ISBN为 " + isbn + " 的图书。");
        }
    }
    
    private void searchBooks() {
        System.out.println("\n--- 按书名/分类查询图书 ---");
        System.out.print("请输入查询关键词: ");
        String keyword = scanner.nextLine().trim();
        
        List<Book> books = bookService.searchBooks(keyword);
        if (books.isEmpty()) {
            System.out.println("未找到匹配的图书。");
            return;
        }
        System.out.println("查询结果（共 " + books.size() + " 本）：");
        for (int i = 0; i < books.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + books.get(i));
        }
    }
    
    private void listAllCategories() {
        System.out.println("\n--- 所有分类 ---");
        Set<String> categories = bookService.getAllCategories();
        if (categories.isEmpty()) {
            System.out.println("暂无分类数据。");
            return;
        }
        System.out.println("共 " + categories.size() + " 个分类：");
        for (String category : categories) {
            System.out.println("・ " + category);
        }
    }
    
    private void borrowBook() {
        System.out.println("\n--- 借书 ---");
        System.out.print("请输入图书ISBN: ");
        String isbn = scanner.nextLine().trim();
        
        System.out.print("请输入借阅人姓名: ");
        String borrowerName = scanner.nextLine().trim();
        
        System.out.print("是否手动录入借阅日期和应还日期？(y/n，默认n): ");
        String choice = scanner.nextLine().trim().toLowerCase();
        
        if ("y".equals(choice)) {
            LocalDate borrowDate = null;
            LocalDate dueDate = null;
            
            System.out.print("请输入借阅日期 (格式: yyyy-MM-dd，直接回车使用当前日期): ");
            String borrowDateStr = scanner.nextLine().trim();
            if (!borrowDateStr.isEmpty()) {
                try {
                    borrowDate = LocalDate.parse(borrowDateStr, dateFormatter);
                } catch (DateTimeParseException e) {
                    System.out.println("日期格式错误，将使用当前日期！");
                }
            }
            
            System.out.print("请输入应还日期 (格式: yyyy-MM-dd，直接回车使用默认30天后): ");
            String dueDateStr = scanner.nextLine().trim();
            if (!dueDateStr.isEmpty()) {
                try {
                    dueDate = LocalDate.parse(dueDateStr, dateFormatter);
                } catch (DateTimeParseException e) {
                    System.out.println("日期格式错误，将使用默认日期！");
                }
            }
            
            borrowService.borrowBook(isbn, borrowerName, borrowDate, dueDate);
        } else {
            borrowService.borrowBook(isbn, borrowerName);
        }
    }
    
    private void returnBook() {
        List<BorrowRecord> borrowedRecords = borrowService.getCurrentlyBorrowedBooks();
        if (borrowedRecords.isEmpty()) {
            System.out.println("\n⚠️  当前无在借图书，无法执行还书操作！");
            return;
        }
        
        System.out.println("\n--- 还书 ---");
        System.out.print("请输入图书ISBN: ");
        String isbn = scanner.nextLine().trim();
        
        System.out.print("请输入借阅人姓名: ");
        String borrowerName = scanner.nextLine().trim();
        
        borrowService.returnBook(isbn, borrowerName);
    }
    
    private void listCurrentlyBorrowedBooks() {
        System.out.println("\n--- 当前在借图书 ---");
        List<BorrowRecord> records = borrowService.getCurrentlyBorrowedBooks();
        if (records.isEmpty()) {
            System.out.println("当前无在借图书。");
            return;
        }
        System.out.println("共 " + records.size() + " 本在借图书：");
        for (int i = 0; i < records.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + records.get(i));
        }
    }
    
    private void listOverdueBooks() {
        System.out.println("\n--- 超期图书 ---");
        List<BorrowRecord> records = borrowService.getOverdueRecords();
        if (records.isEmpty()) {
            System.out.println("当前无超期图书。");
            return;
        }
        System.out.println("共 " + records.size() + " 本超期图书：");
        for (int i = 0; i < records.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + records.get(i));
        }
    }
    
    private void queryPersonalHistory() {
        System.out.println("\n--- 个人借阅历史 ---");
        System.out.print("请输入借阅人姓名: ");
        String borrowerName = scanner.nextLine().trim();
        
        List<BorrowRecord> records = borrowService.getBorrowHistoryByBorrower(borrowerName);
        if (records.isEmpty()) {
            System.out.println("未找到该借阅人的借阅记录。");
            return;
        }
        System.out.println("共 " + records.size() + " 条借阅记录：");
        for (int i = 0; i < records.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + records.get(i));
        }
    }
    
    private void queryAllRecords() {
        System.out.println("\n--- 全馆借阅记录 ---");
        List<BorrowRecord> records = borrowService.getAllRecords();
        if (records.isEmpty()) {
            System.out.println("暂无借阅记录。");
            return;
        }
        System.out.println("共 " + records.size() + " 条借阅记录：");
        for (int i = 0; i < records.size(); i++) {
            System.out.println("[" + (i + 1) + "] " + records.get(i));
        }
    }
    
    private void printExitMessage() {
        System.out.println("\n================================================");
        System.out.println("      感谢使用图书管理系统，再见！");
        System.out.println("================================================");
    }
    
    public static void main(String[] args) {
        LibraryManagementSystem system = new LibraryManagementSystem();
        system.start();
    }
}
