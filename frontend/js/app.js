const API_BASE = '/api';

let currentUser = null;
let currentPollId = null;
let selectedOptions = [];

document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    try {
        const response = await fetch(`${API_BASE}/user`, {
            method: 'GET',
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            currentUser = data.user;
            updateNavigation();
            showPage('polls');
        } else {
            showPage('login');
        }
    } catch (error) {
        console.error('Error checking login status:', error);
        showPage('login');
    }
}

function setupEventListeners() {
    document.getElementById('login-form').addEventListener('submit', handleLogin);
    document.getElementById('register-form').addEventListener('submit', handleRegister);
    document.getElementById('create-poll-form').addEventListener('submit', handleCreatePoll);
    document.getElementById('edit-poll-form').addEventListener('submit', handleEditPoll);
    document.getElementById('poll-type').addEventListener('change', handlePollTypeChange);
    document.getElementById('edit-poll-type').addEventListener('change', handleEditPollTypeChange);
    document.getElementById('add-option-btn').addEventListener('click', addOptionInput);
    document.getElementById('edit-add-option-btn').addEventListener('click', addEditOptionInput);
}

function showPage(pageName) {
    if (pageName === 'create-poll') {
        if (!currentUser || !currentUser.is_admin) {
            showAlert('只有管理员可以创建投票');
            return;
        }
    }
    
    if (pageName === 'edit-poll') {
        if (!currentUser || !currentUser.is_admin) {
            showAlert('只有管理员可以编辑投票');
            return;
        }
    }
    
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.add('hidden'));
    
    const targetPage = document.getElementById(`${pageName}-page`);
    if (targetPage) {
        targetPage.classList.remove('hidden');
    }
    
    if (pageName === 'polls') {
        loadPolls();
    }
}

function updateNavigation() {
    const navLinks = document.getElementById('nav-links');
    
    if (currentUser) {
        let html = '';
        
        if (currentUser.is_admin) {
            html += `<span class="user-info">
                <span class="user-badge admin-badge">管理员</span>
                <span class="user-badge">${currentUser.username}</span>
            </span>`;
        } else {
            html += `<span class="user-info">
                <span class="user-badge">${currentUser.username}</span>
            </span>`;
        }
        
        html += `<a href="#" onclick="showPage('polls'); return false;">投票列表</a>`;
        
        if (currentUser.is_admin) {
            html += `<button onclick="handleLogout()">退出登录</button>`;
        } else {
            html += `<button onclick="handleLogout()">退出登录</button>`;
        }
        
        navLinks.innerHTML = html;
        
        const createPollBtn = document.getElementById('create-poll-btn');
        if (currentUser.is_admin) {
            createPollBtn.classList.remove('hidden');
        } else {
            createPollBtn.classList.add('hidden');
        }
    } else {
        navLinks.innerHTML = `
            <a href="#" onclick="showPage('login'); return false;">登录</a>
            <a href="#" onclick="showPage('register'); return false;">注册</a>
        `;
    }
}

function showAlert(message, type = 'danger') {
    const container = document.getElementById('alert-container');
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = `
        <span>${message}</span>
        <button class="alert-close" onclick="this.parentElement.remove()">&times;</button>
    `;
    container.appendChild(alertDiv);
    
    setTimeout(() => {
        if (alertDiv.parentElement) {
            alertDiv.remove();
        }
    }, 5000);
}

async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentUser = data.user;
            updateNavigation();
            showAlert('登录成功', 'success');
            showPage('polls');
        } else {
            showAlert(data.message || '登录失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('register-username').value;
    const password = document.getElementById('register-password').value;
    const confirmPassword = document.getElementById('register-confirm-password').value;
    
    if (password !== confirmPassword) {
        showAlert('两次密码输入不一致');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                username, 
                password
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('注册成功，请登录', 'success');
            showPage('login');
        } else {
            showAlert(data.message || '注册失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

async function handleLogout() {
    try {
        await fetch(`${API_BASE}/logout`, {
            method: 'POST',
            credentials: 'include'
        });
        
        currentUser = null;
        updateNavigation();
        showAlert('已退出登录', 'success');
        showPage('login');
    } catch (error) {
        showAlert('退出登录失败');
    }
}

async function loadPolls() {
    try {
        const response = await fetch(`${API_BASE}/polls`, {
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            renderPollsList(data.polls);
        } else {
            showAlert(data.message || '加载投票列表失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

function renderPollsList(polls) {
    const container = document.getElementById('polls-list');
    
    if (!polls || polls.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/>
                </svg>
                <p>暂无投票</p>
            </div>
        `;
        return;
    }
    
    let html = '';
    
    polls.forEach(poll => {
        const statusClass = getPollStatusClass(poll);
        const statusText = getPollStatusText(poll);
        const pollTypeText = poll.poll_type === 'single' ? '单选' : '多选';
        
        let actionsHtml = '';
        
        if (currentUser && currentUser.is_admin) {
            const isOwner = poll.created_by === currentUser.id;
            
            if (isOwner) {
                actionsHtml = `
                    <div class="poll-actions">
                        <button class="btn btn-primary btn-sm" onclick="viewPoll(${poll.id})">查看</button>
                        <button class="btn btn-secondary btn-sm" onclick="editPoll(${poll.id})">编辑</button>
                        ${poll.is_active ? `<button class="btn btn-danger btn-sm" onclick="deactivatePoll(${poll.id})">下架</button>` : ''}
                    </div>
                `;
            } else {
                actionsHtml = `
                    <div class="poll-actions">
                        <button class="btn btn-secondary btn-sm" onclick="viewPoll(${poll.id})">查看</button>
                    </div>
                `;
            }
        } else if (currentUser) {
            if (poll.has_voted) {
                actionsHtml = `
                    <div class="poll-actions">
                        <button class="btn btn-secondary btn-sm" onclick="viewPoll(${poll.id})">查看结果</button>
                    </div>
                `;
            } else if (poll.is_started && !poll.is_expired && poll.is_active) {
                actionsHtml = `
                    <div class="poll-actions">
                        <button class="btn btn-primary btn-sm" onclick="viewPoll(${poll.id})">参与投票</button>
                    </div>
                `;
            } else {
                actionsHtml = `
                    <div class="poll-actions">
                        <button class="btn btn-secondary btn-sm" onclick="viewPoll(${poll.id})">查看</button>
                    </div>
                `;
            }
        } else {
            actionsHtml = `
                <div class="poll-actions">
                    <button class="btn btn-secondary btn-sm" onclick="viewPoll(${poll.id})">查看</button>
                </div>
            `;
        }
        
        html += `
            <div class="poll-card">
                <div class="poll-card-header">
                    <div>
                        <h3 class="poll-card-title">${escapeHtml(poll.title)}</h3>
                        <div class="poll-card-meta">
                            <span>类型: ${pollTypeText}</span>
                            <span>开始: ${formatDateTime(poll.start_time)}</span>
                            <span>结束: ${formatDateTime(poll.end_time)}</span>
                        </div>
                    </div>
                    <span class="poll-status ${statusClass}">${statusText}</span>
                </div>
                ${poll.description ? `<p>${escapeHtml(poll.description)}</p>` : ''}
                <div class="poll-card-footer">
                    ${poll.has_voted ? '<span style="color: #28a745;">✓ 已投票</span>' : ''}
                    ${actionsHtml}
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function getPollStatusClass(poll) {
    if (!poll.is_active) return 'status-inactive';
    if (poll.is_expired) return 'status-expired';
    if (!poll.is_started) return 'status-pending';
    return 'status-active';
}

function getPollStatusText(poll) {
    if (!poll.is_active) return '已下架';
    if (poll.is_expired) return '已结束';
    if (!poll.is_started) return '未开始';
    return '进行中';
}

function formatDateTime(isoString) {
    if (!isoString) return '-';
    const date = new Date(isoString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

async function viewPoll(pollId) {
    currentPollId = pollId;
    selectedOptions = [];
    
    try {
        const response = await fetch(`${API_BASE}/polls/${pollId}`, {
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            renderPollDetail(data.poll);
            showPage('poll-detail');
        } else {
            showAlert(data.message || '加载投票详情失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

function renderPollDetail(poll) {
    const container = document.getElementById('poll-detail-content');
    const statusClass = getPollStatusClass(poll);
    const statusText = getPollStatusText(poll);
    const pollTypeText = poll.poll_type === 'single' ? '单选' : '多选';
    
    const canVote = currentUser && 
                   currentPollId && 
                   poll.is_active && 
                   poll.is_started && 
                   !poll.is_expired && 
                   !poll.has_voted;

    let optionsHtml = '';

    if (canVote) {
        if (poll.poll_type === 'single') {
            poll.options.forEach(option => {
                optionsHtml += `
                    <label class="option-item">
                        <input type="radio" name="vote-option" class="option-radio" value="${option.id}" onchange="handleOptionSelect(${option.id}, true)">
                        <span class="option-text">${escapeHtml(option.text)}</span>
                    </label>
                `;
            });
        } else {
            poll.options.forEach(option => {
                optionsHtml += `
                    <label class="option-item">
                        <input type="checkbox" class="option-checkbox" value="${option.id}" onchange="handleOptionSelect(${option.id}, false)">
                        <span class="option-text">${escapeHtml(option.text)}</span>
                    </label>
                `;
            });
        }
    } else {
        poll.options.forEach((option, index) => {
            const isVoted = poll.user_voted_options && poll.user_voted_options.includes(option.id);
            const votedClass = isVoted ? 'voted' : '';
            
            optionsHtml += `
                <div class="option-item ${votedClass} disabled">
                    <span class="option-text">
                        ${escapeHtml(option.text)}
                        ${isVoted ? '<span style="color: #28a745; margin-left: 0.5rem;">✓ 已选</span>' : ''}
                    </span>
                    <div class="option-results">
                        <span class="option-vote-count">${option.vote_count} 票</span>
                        <span class="option-percentage">${option.percentage}%</span>
                    </div>
                </div>
            `;
        });
    }

    let resultsHtml = '';
    
    if (poll.has_voted || poll.is_expired || !poll.is_active || !currentUser) {
        const totalVotes = poll.total_votes || 0;
        
        resultsHtml = `
            <div class="results-section">
                <h3>投票结果</h3>
                <div class="total-votes-info">
                    <div class="count">${totalVotes}</div>
                    <div>总投票数</div>
                </div>
                <div class="ranking-list">
                    ${renderRankingList(poll.options)}
                </div>
            </div>
        `;
    }

    let submitBtnHtml = '';
    if (canVote) {
        submitBtnHtml = `
            <button class="btn btn-primary submit-vote-btn btn-block" onclick="submitVote()">
                提交投票
            </button>
        `;
    }

    let maxSelectionsInfo = '';
    if (poll.poll_type === 'multiple' && canVote) {
        maxSelectionsInfo = `
            <p style="margin-bottom: 1rem; color: #666; font-size: 0.875rem;">
                最多可选择 ${poll.max_selections} 个选项
            </p>
        `;
    }

    container.innerHTML = `
        <div class="poll-detail-container">
            <div class="poll-detail-header">
                <h2 class="poll-detail-title">${escapeHtml(poll.title)}</h2>
                ${poll.description ? `<p class="poll-detail-description">${escapeHtml(poll.description)}</p>` : ''}
                <div class="poll-detail-info">
                    <span>类型: ${pollTypeText}</span>
                    <span>状态: <span class="poll-status ${statusClass}">${statusText}</span></span>
                    <span>开始: ${formatDateTime(poll.start_time)}</span>
                    <span>结束: ${formatDateTime(poll.end_time)}</span>
                </div>
            </div>
            
            ${canVote ? `
                <div class="voting-section">
                    <h3>${poll.poll_type === 'single' ? '请选择一个选项' : '请选择选项'}</h3>
                    ${maxSelectionsInfo}
                    <div class="options-container">
                        ${optionsHtml}
                    </div>
                    ${submitBtnHtml}
                </div>
            ` : ''}
            
            ${resultsHtml}
        </div>
    `;
}

function renderRankingList(options) {
    if (!options || options.length === 0) return '';
    
    const sortedOptions = [...options].sort((a, b) => b.vote_count - a.vote_count);
    
    let html = '';
    
    sortedOptions.forEach((option, index) => {
        const rank = index + 1;
        let rankClass = 'rank-other';
        
        if (rank === 1) rankClass = 'rank-1';
        else if (rank === 2) rankClass = 'rank-2';
        else if (rank === 3) rankClass = 'rank-3';
        
        html += `
            <div class="ranking-item">
                <div class="ranking-rank ${rankClass}">${rank}</div>
                <div class="ranking-info">
                    <div class="ranking-option">${escapeHtml(option.text)}</div>
                    <div class="ranking-stats">${option.vote_count} 票 (${option.percentage}%)</div>
                </div>
                <div class="ranking-bar-container">
                    <div class="ranking-bar" style="width: ${option.percentage}%"></div>
                </div>
            </div>
        `;
    });
    
    return html;
}

function handleOptionSelect(optionId, isSingle) {
    if (isSingle) {
        selectedOptions = [optionId];
    } else {
        const index = selectedOptions.indexOf(optionId);
        if (index > -1) {
            selectedOptions.splice(index, 1);
        } else {
            selectedOptions.push(optionId);
        }
    }
}

async function submitVote() {
    if (selectedOptions.length === 0) {
        showAlert('请至少选择一个选项');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/polls/${currentPollId}/vote`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ option_ids: selectedOptions })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('投票成功', 'success');
            viewPoll(currentPollId);
        } else {
            showAlert(data.message || '投票失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

function handlePollTypeChange(e) {
    const pollType = e.target.value;
    const maxSelectionsGroup = document.getElementById('max-selections-group');
    
    if (pollType === 'multiple') {
        maxSelectionsGroup.classList.remove('hidden');
    } else {
        maxSelectionsGroup.classList.add('hidden');
    }
}

function handleEditPollTypeChange(e) {
    const pollType = e.target.value;
    const maxSelectionsGroup = document.getElementById('edit-max-selections-group');
    
    if (pollType === 'multiple') {
        maxSelectionsGroup.classList.remove('hidden');
    } else {
        maxSelectionsGroup.classList.add('hidden');
    }
}

function addOptionInput() {
    const container = document.getElementById('poll-options-container');
    const optionGroups = container.querySelectorAll('.option-input-group');
    const newIndex = optionGroups.length + 1;
    
    const newGroup = document.createElement('div');
    newGroup.className = 'option-input-group';
    newGroup.innerHTML = `
        <input type="text" class="option-input" placeholder="选项 ${newIndex}" required>
        <button type="button" class="btn btn-danger btn-sm remove-option-btn" onclick="removeOptionInput(this)">-</button>
    `;
    
    container.appendChild(newGroup);
    
    updateRemoveButtons();
}

function removeOptionInput(btn) {
    const group = btn.parentElement;
    group.remove();
    updatePlaceholders();
    updateRemoveButtons();
}

function updatePlaceholders() {
    const container = document.getElementById('poll-options-container');
    const inputs = container.querySelectorAll('.option-input');
    inputs.forEach((input, index) => {
        input.placeholder = `选项 ${index + 1}`;
    });
}

function updateRemoveButtons() {
    const container = document.getElementById('poll-options-container');
    const removeBtns = container.querySelectorAll('.remove-option-btn');
    
    if (removeBtns.length <= 2) {
        removeBtns.forEach(btn => {
            btn.disabled = true;
        });
    } else {
        removeBtns.forEach(btn => {
            btn.disabled = false;
        });
    }
}

async function handleCreatePoll(e) {
    e.preventDefault();
    
    const title = document.getElementById('poll-title').value;
    const description = document.getElementById('poll-description').value;
    const pollType = document.getElementById('poll-type').value;
    const maxSelections = document.getElementById('poll-max-selections').value;
    const startTime = document.getElementById('poll-start-time').value;
    const endTime = document.getElementById('poll-end-time').value;
    
    const optionInputs = document.querySelectorAll('.option-input');
    const options = [];
    optionInputs.forEach(input => {
        if (input.value.trim()) {
            options.push(input.value.trim());
        }
    });
    
    if (options.length < 2) {
        showAlert('至少需要2个有效选项');
        return;
    }
    
    const pollData = {
        title,
        description,
        poll_type: pollType,
        options
    };
    
    if (pollType === 'multiple') {
        pollData.max_selections = parseInt(maxSelections) || 2;
    }
    
    if (startTime) {
        pollData.start_time = new Date(startTime).toISOString();
    }
    
    if (endTime) {
        pollData.end_time = new Date(endTime).toISOString();
    } else {
        const defaultEndTime = new Date();
        defaultEndTime.setDate(defaultEndTime.getDate() + 7);
        pollData.end_time = defaultEndTime.toISOString();
    }
    
    try {
        const response = await fetch(`${API_BASE}/polls`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(pollData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('投票创建成功', 'success');
            document.getElementById('create-poll-form').reset();
            resetOptionsContainer();
            showPage('polls');
        } else {
            showAlert(data.message || '创建投票失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

function resetOptionsContainer() {
    const container = document.getElementById('poll-options-container');
    container.innerHTML = `
        <div class="option-input-group">
            <input type="text" class="option-input" placeholder="选项 1" required>
            <button type="button" class="btn btn-danger btn-sm remove-option-btn" disabled>-</button>
        </div>
        <div class="option-input-group">
            <input type="text" class="option-input" placeholder="选项 2" required>
            <button type="button" class="btn btn-danger btn-sm remove-option-btn" disabled>-</button>
        </div>
    `;
}

async function editPoll(pollId) {
    currentPollId = pollId;
    
    try {
        const response = await fetch(`${API_BASE}/polls/${pollId}`, {
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            const poll = data.poll;
            
            document.getElementById('edit-poll-title').value = poll.title;
            document.getElementById('edit-poll-description').value = poll.description || '';
            document.getElementById('edit-poll-type').value = poll.poll_type;
            document.getElementById('edit-poll-is-active').checked = poll.is_active;
            
            const maxSelectionsGroup = document.getElementById('edit-max-selections-group');
            if (poll.poll_type === 'multiple') {
                maxSelectionsGroup.classList.remove('hidden');
                document.getElementById('edit-poll-max-selections').value = poll.max_selections;
            } else {
                maxSelectionsGroup.classList.add('hidden');
            }
            
            if (poll.start_time) {
                const startDate = new Date(poll.start_time);
                document.getElementById('edit-poll-start-time').value = formatDateTimeLocal(startDate);
            }
            
            if (poll.end_time) {
                const endDate = new Date(poll.end_time);
                document.getElementById('edit-poll-end-time').value = formatDateTimeLocal(endDate);
            }
            
            const totalVotes = poll.total_votes || 0;
            const hasVotes = totalVotes > 0;
            
            const optionsContainer = document.getElementById('edit-poll-options-container');
            optionsContainer.innerHTML = '';
            
            if (poll.options && poll.options.length > 0) {
                poll.options.forEach((option, index) => {
                    const optionGroup = document.createElement('div');
                    optionGroup.className = 'option-input-group';
                    
                    const removeBtnDisabled = hasVotes ? 'disabled' : '';
                    
                    optionGroup.innerHTML = `
                        <input type="text" class="option-input" value="${escapeHtml(option.text)}" data-option-id="${option.id}" required>
                        <button type="button" class="btn btn-danger btn-sm remove-edit-option-btn" ${removeBtnDisabled}>-</button>
                    `;
                    
                    optionsContainer.appendChild(optionGroup);
                });
            }
            
            const noteElement = document.getElementById('edit-options-note');
            if (hasVotes) {
                noteElement.textContent = '注意：该投票已有投票记录，只能修改选项文本或添加新选项，无法删除现有选项。';
                noteElement.style.color = '#856404';
            } else {
                noteElement.textContent = '该投票暂无投票记录，可以自由添加、修改和删除选项。';
                noteElement.style.color = '#155724';
            }
            
            document.querySelectorAll('.remove-edit-option-btn').forEach(btn => {
                btn.addEventListener('click', function() {
                    if (!this.disabled) {
                        this.parentElement.remove();
                    }
                });
            });
            
            showPage('edit-poll');
        } else {
            showAlert(data.message || '加载投票详情失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

function addEditOptionInput() {
    const container = document.getElementById('edit-poll-options-container');
    const optionGroups = container.querySelectorAll('.option-input-group');
    const newIndex = optionGroups.length + 1;
    
    const newGroup = document.createElement('div');
    newGroup.className = 'option-input-group';
    newGroup.innerHTML = `
        <input type="text" class="option-input" placeholder="新选项 ${newIndex}" data-option-id="new" required>
        <button type="button" class="btn btn-danger btn-sm remove-edit-option-btn">-</button>
    `;
    
    const removeBtn = newGroup.querySelector('.remove-edit-option-btn');
    removeBtn.addEventListener('click', function() {
        this.parentElement.remove();
    });
    
    container.appendChild(newGroup);
}

function formatDateTimeLocal(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    
    return `${year}-${month}-${day}T${hours}:${minutes}`;
}

async function handleEditPoll(e) {
    e.preventDefault();
    
    const title = document.getElementById('edit-poll-title').value;
    const description = document.getElementById('edit-poll-description').value;
    const pollType = document.getElementById('edit-poll-type').value;
    const maxSelections = document.getElementById('edit-poll-max-selections').value;
    const startTime = document.getElementById('edit-poll-start-time').value;
    const endTime = document.getElementById('edit-poll-end-time').value;
    const isActive = document.getElementById('edit-poll-is-active').checked;
    
    const pollData = {
        title,
        description,
        poll_type: pollType,
        is_active: isActive
    };
    
    if (pollType === 'multiple') {
        pollData.max_selections = parseInt(maxSelections) || 2;
    }
    
    if (startTime) {
        pollData.start_time = new Date(startTime).toISOString();
    }
    
    if (endTime) {
        pollData.end_time = new Date(endTime).toISOString();
    }
    
    const optionInputs = document.querySelectorAll('#edit-poll-options-container .option-input');
    const options = [];
    
    optionInputs.forEach(input => {
        const optionId = input.dataset.optionId;
        const optionText = input.value.trim();
        
        if (optionText) {
            if (optionId && optionId !== 'new') {
                options.push({
                    id: parseInt(optionId),
                    text: optionText
                });
            } else {
                options.push({
                    text: optionText
                });
            }
        }
    });
    
    if (options.length > 0) {
        pollData.options = options;
    }
    
    try {
        const response = await fetch(`${API_BASE}/polls/${currentPollId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(pollData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('投票更新成功', 'success');
            showPage('polls');
        } else {
            showAlert(data.message || '更新投票失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}

async function deactivatePoll(pollId) {
    if (!confirm('确定要下架这个投票吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/polls/${pollId}/deactivate`, {
            method: 'POST',
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('投票已下架', 'success');
            loadPolls();
        } else {
            showAlert(data.message || '下架投票失败');
        }
    } catch (error) {
        showAlert('网络错误，请重试');
    }
}
