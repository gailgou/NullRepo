let router = null;

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) {
        console.warn('Toast container not found');
        return;
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <span>${message}</span>
    `;

    container.appendChild(toast);

    requestAnimationFrame(() => {
        toast.classList.add('show');
    });

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 300);
    }, 3000);
}

function showLoading(show = true) {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.style.display = show ? 'flex' : 'none';
    }
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}

function formatDateTime(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getStatusBadgeClass(status) {
    const classes = {
        'available': 'status-available',
        'sold': 'status-sold',
        'exchanged': 'status-exchanged',
        'open': 'status-available',
        'in_progress': 'status-pending',
        'completed': 'status-sold',
        'closed': 'status-exchanged',
        'pending': 'status-pending',
        'approved': 'status-available',
        'rejected': 'status-exchanged',
        'published': 'status-available',
        'in_progress': 'status-pending',
        'completed': 'status-sold',
        'cancelled': 'status-exchanged',
        'registered': 'status-pending',
        'checked_in': 'status-available'
    };
    return classes[status] || 'status-pending';
}

function getStatusText(status) {
    const texts = {
        'available': '可用',
        'sold': '已售出',
        'exchanged': '已互换',
        'open': '待帮扶',
        'in_progress': '进行中',
        'completed': '已完成',
        'closed': '已关闭',
        'pending': '待处理',
        'approved': '已同意',
        'rejected': '已拒绝',
        'published': '报名中',
        'cancelled': '已取消',
        'registered': '已报名',
        'checked_in': '已签到'
    };
    return texts[status] || status;
}

function getNotificationCategoryClass(category) {
    const classes = {
        'general': 'notification-general',
        'important': 'notification-important',
        'emergency': 'notification-emergency'
    };
    return classes[category] || 'notification-general';
}

function getNotificationCategoryText(category) {
    const texts = {
        'general': '一般通知',
        'important': '重要通知',
        'emergency': '紧急通知'
    };
    return texts[category] || '通知';
}

function getExchangeDirectionText(direction) {
    return direction === 'sent' ? '我发起的' : '收到的';
}

document.addEventListener('DOMContentLoaded', async () => {
    console.log('社区邻里互助平台 - 应用初始化...');

    await auth.init();

    router = new Router();
    router.init();

    console.log('社区邻里互助平台 - 初始化完成');
});
