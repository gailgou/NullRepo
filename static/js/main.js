// 全局变量
let records = [];
let categories = { income: [], expense: [] };

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    init();
});

// 初始化函数
async function init() {
    // 设置默认日期为今天
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('recordDate').value = today;
    
    // 加载分类数据
    await loadCategories();
    
    // 加载记录数据
    await loadRecords();
    
    // 绑定事件
    bindEvents();
}

// 加载分类数据
async function loadCategories() {
    try {
        const response = await fetch('/api/categories');
        const data = await response.json();
        categories = data;
        
        // 初始化分类下拉菜单
        initCategorySelects();
    } catch (error) {
        console.error('加载分类失败:', error);
        alert('加载分类失败，请刷新页面重试');
    }
}

// 初始化分类下拉菜单
function initCategorySelects() {
    const recordTypeSelect = document.getElementById('recordType');
    const recordCategorySelect = document.getElementById('recordCategory');
    const filterCategorySelect = document.getElementById('filterCategory');
    
    // 记录表单的分类下拉菜单
    recordTypeSelect.addEventListener('change', function() {
        const type = this.value;
        updateCategorySelect(recordCategorySelect, type);
    });
    
    // 筛选表单的分类下拉菜单
    const filterTypeSelect = document.getElementById('filterType');
    filterTypeSelect.addEventListener('change', function() {
        const type = this.value;
        updateCategorySelect(filterCategorySelect, type, true);
    });
    
    // 初始化筛选表单的分类下拉菜单
    updateCategorySelect(filterCategorySelect, '', true);
}

// 更新分类下拉菜单
function updateCategorySelect(selectElement, type, includeAll = false) {
    // 清空现有选项
    selectElement.innerHTML = '';
    
    // 添加默认选项
    if (includeAll) {
        const allOption = document.createElement('option');
        allOption.value = '';
        allOption.textContent = '全部';
        selectElement.appendChild(allOption);
    } else {
        const defaultOption = document.createElement('option');
        defaultOption.value = '';
        defaultOption.textContent = '请选择';
        selectElement.appendChild(defaultOption);
    }
    
    // 添加对应类型的分类选项
    let categoryList = [];
    if (type === 'income') {
        categoryList = categories.income;
    } else if (type === 'expense') {
        categoryList = categories.expense;
    }
    
    categoryList.forEach(category => {
        const option = document.createElement('option');
        option.value = category;
        option.textContent = category;
        selectElement.appendChild(option);
    });
}

// 加载记录数据
async function loadRecords(filters = {}) {
    try {
        // 构建查询参数
        const params = new URLSearchParams();
        if (filters.start_date) params.append('start_date', filters.start_date);
        if (filters.end_date) params.append('end_date', filters.end_date);
        if (filters.type) params.append('type', filters.type);
        if (filters.category) params.append('category', filters.category);
        
        const url = params.toString() ? `/api/records?${params.toString()}` : '/api/records';
        const response = await fetch(url);
        const data = await response.json();
        
        records = data.records;
        
        // 更新UI
        updateRecordsList();
        updateStatistics(data.statistics);
        updateReports(data.statistics);
    } catch (error) {
        console.error('加载记录失败:', error);
        alert('加载记录失败，请刷新页面重试');
    }
}

// 更新记录列表
function updateRecordsList() {
    const recordsList = document.getElementById('recordsList');
    const noRecords = document.getElementById('noRecords');
    
    if (records.length === 0) {
        recordsList.innerHTML = '';
        noRecords.style.display = 'block';
        return;
    }
    
    noRecords.style.display = 'none';
    
    recordsList.innerHTML = records.map(record => {
        const isIncome = record.type === 'income';
        const recordClass = isIncome ? 'income' : 'expense';
        const iconClass = isIncome ? 'fa-arrow-down' : 'fa-arrow-up';
        const amountSign = isIncome ? '+' : '-';
        
        return `
            <div class="record-item ${recordClass}" data-id="${record.id}">
                <div class="record-category">
                    <i class="fas ${iconClass}"></i>
                    <span>${record.category}</span>
                </div>
                <div class="record-details">
                    <div class="record-date">${record.date}</div>
                    ${record.remark ? `<div class="record-remark">${record.remark}</div>` : ''}
                </div>
                <div class="record-amount">${amountSign}¥${record.amount.toFixed(2)}</div>
                <div class="record-actions">
                    <button class="btn btn-edit" onclick="editRecord(${record.id})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-danger" onclick="deleteRecord(${record.id})">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

// 更新统计数据
function updateStatistics(statistics) {
    // 更新总收支
    document.getElementById('totalIncome').textContent = `¥${statistics.total_income.toFixed(2)}`;
    document.getElementById('totalExpense').textContent = `¥${statistics.total_expense.toFixed(2)}`;
    
    const balance = statistics.total_income - statistics.total_expense;
    document.getElementById('balance').textContent = `¥${balance.toFixed(2)}`;
    
    // 更新余额颜色
    const balanceElement = document.getElementById('balance');
    if (balance >= 0) {
        balanceElement.style.color = '#28a745';
    } else {
        balanceElement.style.color = '#dc3545';
    }
}

// 更新报表
function updateReports(statistics) {
    updateMonthlyStats(statistics.monthly_stats);
    updateCategoryStats(statistics.category_stats);
}

// 更新月度统计报表
function updateMonthlyStats(monthlyStats) {
    const monthlyStatsContainer = document.getElementById('monthlyStats');
    
    if (!monthlyStats || Object.keys(monthlyStats).length === 0) {
        monthlyStatsContainer.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-calendar-alt"></i>
                <p>暂无月度统计数据</p>
            </div>
        `;
        return;
    }
    
    // 按月份排序
    const sortedMonths = Object.keys(monthlyStats).sort().reverse();
    
    monthlyStatsContainer.innerHTML = `
        <div class="stat-row stat-row-header">
            <div class="stat-name">月份</div>
            <div class="stat-income">收入</div>
            <div class="stat-expense">支出</div>
        </div>
        ${sortedMonths.map(month => {
            const stats = monthlyStats[month];
            return `
                <div class="stat-row">
                    <div class="stat-name">${month}</div>
                    <div class="stat-income">¥${stats.income.toFixed(2)}</div>
                    <div class="stat-expense">¥${stats.expense.toFixed(2)}</div>
                </div>
            `;
        }).join('')}
    `;
}

// 更新分类统计报表
function updateCategoryStats(categoryStats) {
    const categoryStatsContainer = document.getElementById('categoryStats');
    
    if (!categoryStats || Object.keys(categoryStats).length === 0) {
        categoryStatsContainer.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-list-alt"></i>
                <p>暂无分类统计数据</p>
            </div>
        `;
        return;
    }
    
    // 按分类名称排序
    const sortedCategories = Object.keys(categoryStats).sort();
    
    categoryStatsContainer.innerHTML = `
        <div class="stat-row stat-row-header">
            <div class="stat-name">分类</div>
            <div class="stat-income">收入</div>
            <div class="stat-expense">支出</div>
        </div>
        ${sortedCategories.map(category => {
            const stats = categoryStats[category];
            return `
                <div class="stat-row">
                    <div class="stat-name">${category}</div>
                    <div class="stat-income">¥${stats.income.toFixed(2)}</div>
                    <div class="stat-expense">¥${stats.expense.toFixed(2)}</div>
                </div>
            `;
        }).join('')}
    `;
}

// 绑定事件
function bindEvents() {
    // 表单提交事件
    document.getElementById('accountForm').addEventListener('submit', function(e) {
        e.preventDefault();
        saveRecord();
    });
    
    // 取消按钮事件
    document.getElementById('cancelBtn').addEventListener('click', function() {
        resetForm();
    });
    
    // 筛选表单提交事件
    document.getElementById('filterForm').addEventListener('submit', function(e) {
        e.preventDefault();
        applyFilters();
    });
    
    // 重置筛选按钮事件
    document.getElementById('resetFilterBtn').addEventListener('click', function() {
        resetFilters();
    });
}

// 保存记录
async function saveRecord() {
    try {
        const recordId = document.getElementById('recordId').value;
        const recordType = document.getElementById('recordType').value;
        const recordCategory = document.getElementById('recordCategory').value;
        const recordAmount = document.getElementById('recordAmount').value;
        const recordDate = document.getElementById('recordDate').value;
        const recordRemark = document.getElementById('recordRemark').value;
        
        // 验证数据
        if (!recordType || !recordCategory || !recordAmount || !recordDate) {
            alert('请填写所有必填字段');
            return;
        }
        
        if (parseFloat(recordAmount) <= 0) {
            alert('金额必须大于0');
            return;
        }
        
        // 构建请求数据
        const recordData = {
            id: recordId ? parseInt(recordId) : 0,
            type: recordType,
            category: recordCategory,
            amount: recordAmount,
            date: recordDate,
            remark: recordRemark
        };
        
        // 发送请求
        const response = await fetch('/api/records', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(recordData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert(recordId ? '记录更新成功' : '记录保存成功');
            resetForm();
            
            // 重新加载记录数据
            const filters = getCurrentFilters();
            await loadRecords(filters);
        } else {
            alert('保存失败: ' + (result.error || '未知错误'));
        }
    } catch (error) {
        console.error('保存记录失败:', error);
        alert('保存记录失败，请重试');
    }
}

// 编辑记录
function editRecord(recordId) {
    const record = records.find(r => r.id === recordId);
    
    if (!record) {
        alert('未找到记录');
        return;
    }
    
    // 填充表单
    document.getElementById('recordId').value = record.id;
    document.getElementById('recordType').value = record.type;
    updateCategorySelect(document.getElementById('recordCategory'), record.type);
    document.getElementById('recordCategory').value = record.category;
    document.getElementById('recordAmount').value = record.amount;
    document.getElementById('recordDate').value = record.date;
    document.getElementById('recordRemark').value = record.remark;
    
    // 切换按钮状态
    document.getElementById('submitBtn').innerHTML = '<i class="fas fa-save"></i> 更新';
    document.getElementById('cancelBtn').style.display = 'inline-flex';
    
    // 滚动到表单
    document.querySelector('.form-section').scrollIntoView({ behavior: 'smooth' });
}

// 删除记录
async function deleteRecord(recordId) {
    if (!confirm('确定要删除这条记录吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/records/${recordId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('记录删除成功');
            
            // 重新加载记录数据
            const filters = getCurrentFilters();
            await loadRecords(filters);
        } else {
            alert('删除失败: ' + (result.error || '未知错误'));
        }
    } catch (error) {
        console.error('删除记录失败:', error);
        alert('删除记录失败，请重试');
    }
}

// 重置表单
function resetForm() {
    document.getElementById('accountForm').reset();
    document.getElementById('recordId').value = '';
    document.getElementById('recordDate').value = new Date().toISOString().split('T')[0];
    
    // 切换按钮状态
    document.getElementById('submitBtn').innerHTML = '<i class="fas fa-save"></i> 保存';
    document.getElementById('cancelBtn').style.display = 'none';
    
    // 重置分类下拉菜单
    updateCategorySelect(document.getElementById('recordCategory'), '');
}

// 应用筛选
function applyFilters() {
    const filters = getCurrentFilters();
    loadRecords(filters);
}

// 获取当前筛选条件
function getCurrentFilters() {
    return {
        start_date: document.getElementById('filterStartDate').value,
        end_date: document.getElementById('filterEndDate').value,
        type: document.getElementById('filterType').value,
        category: document.getElementById('filterCategory').value
    };
}

// 重置筛选
function resetFilters() {
    document.getElementById('filterForm').reset();
    updateCategorySelect(document.getElementById('filterCategory'), '', true);
    loadRecords();
}