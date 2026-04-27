class Router {
    constructor() {
        this.currentPage = 'home';
        this.currentParams = {};
        this.pageContent = document.getElementById('page-content');
        this.headerRight = document.getElementById('header-right');
        this._dropdownClickHandler = null;
    }

    init() {
        this.setupNavigation();
        
        window.addEventListener('auth:login', () => {
            this.renderHeaderRight();
        });
        
        window.addEventListener('auth:logout', () => {
            this.renderHeaderRight();
            this.navigate('home');
        });

        this.renderHeaderRight();
        this.navigate('home');
    }

    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = link.dataset.page;
                if (page) {
                    this.navigate(page);
                }
            });
        });
    }

    navigate(page, params = {}) {
        this.currentPage = page;
        this.currentParams = params;
        
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.classList.toggle('active', link.dataset.page === page);
        });

        this.renderPage(page, params);
    }

    _removeDropdownHandler() {
        if (this._dropdownClickHandler) {
            document.removeEventListener('click', this._dropdownClickHandler);
            this._dropdownClickHandler = null;
        }
    }

    renderHeaderRight() {
        this._removeDropdownHandler();

        if (auth.isAuthenticated) {
            const user = auth.getCurrentUser();
            const isAdmin = auth.isAdmin();
            
            this.headerRight.innerHTML = `
                <div class="user-dropdown" id="user-dropdown">
                    <button class="user-btn" id="user-btn">
                        <div class="user-avatar">${user ? user.name.charAt(0).toUpperCase() : 'U'}</div>
                        <span>${user ? user.name : '用户'}</span>
                        ${isAdmin ? '<span class="admin-badge">管理员</span>' : ''}
                        <i class="ri-arrow-down-s-line"></i>
                    </button>
                    <div class="user-dropdown-menu">
                        <button class="dropdown-item" data-action="profile">
                            <i class="ri-user-line"></i> 个人中心
                        </button>
                        <button class="dropdown-item" data-action="my-items">
                            <i class="ri-shopping-bag-line"></i> 我的物品
                        </button>
                        <button class="dropdown-item" data-action="exchange-requests">
                            <i class="ri-exchange-line"></i> 互换请求
                        </button>
                        <button class="dropdown-item" data-action="my-helps">
                            <i class="ri-hand-heart-line"></i> 我的求助
                        </button>
                        <button class="dropdown-item" data-action="my-activities">
                            <i class="ri-calendar-event-line"></i> 我的活动
                        </button>
                        <div class="dropdown-divider"></div>
                        <button class="dropdown-item danger" data-action="logout">
                            <i class="ri-logout-box-line"></i> 退出登录
                        </button>
                    </div>
                </div>
            `;

            const dropdown = document.getElementById('user-dropdown');
            const btn = document.getElementById('user-btn');
            
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                dropdown.classList.toggle('active');
            });

            this._dropdownClickHandler = (e) => {
                if (!dropdown.contains(e.target)) {
                    dropdown.classList.remove('active');
                }
            };
            document.addEventListener('click', this._dropdownClickHandler);

            dropdown.querySelectorAll('.dropdown-item').forEach(item => {
                item.addEventListener('click', (e) => {
                    e.stopPropagation();
                    const action = item.dataset.action;
                    dropdown.classList.remove('active');
                    
                    switch (action) {
                        case 'profile':
                            this.navigate('profile');
                            break;
                        case 'my-items':
                            this.navigate('my-items');
                            break;
                        case 'exchange-requests':
                            this.navigate('exchange-requests');
                            break;
                        case 'my-helps':
                            this.navigate('my-helps');
                            break;
                        case 'my-activities':
                            this.navigate('my-activities');
                            break;
                        case 'logout':
                            auth.logout();
                            break;
                    }
                });
            });
        } else {
            this.headerRight.innerHTML = `
                <button class="btn btn-secondary" id="login-btn">登录</button>
                <button class="btn btn-primary" id="register-btn">注册</button>
            `;

            document.getElementById('login-btn').addEventListener('click', () => {
                this.showLoginModal();
            });

            document.getElementById('register-btn').addEventListener('click', () => {
                this.showRegisterModal();
            });
        }
    }

    async renderPage(page, params = {}) {
        this.pageContent.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

        switch (page) {
            case 'home':
                await this.renderHomePage();
                break;
            case 'items':
                await this.renderItemsPage();
                break;
            case 'item-detail':
                await this.renderItemDetailPage(params.id);
                break;
            case 'my-items':
                await this.renderMyItemsPage();
                break;
            case 'exchange-requests':
                await this.renderExchangeRequestsPage();
                break;
            case 'help':
                await this.renderHelpPage();
                break;
            case 'help-detail':
                await this.renderHelpDetailPage(params.id);
                break;
            case 'my-helps':
                await this.renderMyHelpsPage();
                break;
            case 'notifications':
                await this.renderNotificationsPage();
                break;
            case 'activities':
                await this.renderActivitiesPage();
                break;
            case 'activity-detail':
                await this.renderActivityDetailPage(params.id);
                break;
            case 'my-activities':
                await this.renderMyActivitiesPage();
                break;
            case 'profile':
                await this.renderProfilePage();
                break;
            case 'admin-manage':
                await this.renderAdminManagePage();
                break;
            default:
                await this.renderHomePage();
        }
    }

    async renderHomePage() {
        try {
            const [itemsData, helpData, notificationsData, activitiesData] = await Promise.all([
                api.getItems({ status: 'available' }),
                api.getHelpRequests({ status: 'open' }),
                api.getNotifications(),
                api.getActivities()
            ]);

            const items = itemsData.items || [];
            const helps = helpData.help_requests || [];
            const notifications = notificationsData.notifications || [];
            const activities = activitiesData.activities || [];

            const pinnedNotifications = notifications.filter(n => n.is_pinned);

            this.pageContent.innerHTML = `
                ${pinnedNotifications.length > 0 ? `
                    <div class="card mb-4">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-notification-badge-line"></i> 置顶通知</h3>
                        </div>
                        <div class="card-body" style="padding: 0;">
                            ${pinnedNotifications.map(n => `
                                <div class="notification-card pinned" style="box-shadow: none; border-radius: 0; border-bottom: 1px solid var(--border-color); cursor: pointer;" data-id="${n.id}">
                                    <div class="notification-header">
                                        <h4 class="notification-title">${n.title}</h4>
                                        <span class="badge badge-danger">置顶</span>
                                    </div>
                                    <p style="color: var(--text-muted); font-size: 14px;">${this.formatDate(n.created_at)}</p>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}

                <div class="hero mb-4">
                    <div class="container">
                        <h2>欢迎来到邻里互助平台</h2>
                        <p>邻里互助，共建和谐社区。在这里，您可以发布闲置物品、寻求帮助、参与社区活动。</p>
                    </div>
                </div>

                <div class="stats mb-4">
                    <div class="stat-card">
                        <div class="stat-icon primary">
                            <i class="ri-shopping-bag-line"></i>
                        </div>
                        <div class="stat-info">
                            <h3>${items.length}</h3>
                            <p>闲置物品</p>
                        </div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon success">
                            <i class="ri-hand-heart-line"></i>
                        </div>
                        <div class="stat-info">
                            <h3>${helps.length}</h3>
                            <p>求助信息</p>
                        </div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon warning">
                            <i class="ri-notification-3-line"></i>
                        </div>
                        <div class="stat-info">
                            <h3>${notifications.length}</h3>
                            <p>社区通知</p>
                        </div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon danger">
                            <i class="ri-calendar-event-line"></i>
                        </div>
                        <div class="stat-info">
                            <h3>${activities.length}</h3>
                            <p>邻里活动</p>
                        </div>
                    </div>
                </div>

                <div class="grid grid-2 gap-4">
                    <div class="card">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-shopping-bag-line"></i> 最新闲置物品</h3>
                            <button class="btn btn-sm btn-secondary" data-page="items">查看全部</button>
                        </div>
                        <div class="card-body">
                            ${items.slice(0, 3).length > 0 ? `
                                <div class="grid" style="grid-template-columns: repeat(3, 1fr);">
                                    ${items.slice(0, 3).map(item => this.renderItemCard(item)).join('')}
                                </div>
                            ` : this.renderEmptyState('暂无闲置物品')}
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-hand-heart-line"></i> 最新求助信息</h3>
                            <button class="btn btn-sm btn-secondary" data-page="help">查看全部</button>
                        </div>
                        <div class="card-body">
                            ${helps.slice(0, 3).length > 0 ? helps.slice(0, 3).map(help => this.renderHelpCard(help)).join('') : this.renderEmptyState('暂无求助信息')}
                        </div>
                    </div>
                </div>

                <div class="card mt-4">
                    <div class="card-header">
                        <h3 class="card-title"><i class="ri-calendar-event-line"></i> 即将举行的活动</h3>
                        <button class="btn btn-sm btn-secondary" data-page="activities">查看全部</button>
                    </div>
                    <div class="card-body">
                        ${activities.slice(0, 3).length > 0 ? activities.slice(0, 3).map(activity => this.renderActivityCard(activity)).join('') : this.renderEmptyState('暂无活动')}
                    </div>
                </div>
            `;

            this.pageContent.querySelectorAll('[data-page]').forEach(btn => {
                btn.addEventListener('click', () => {
                    this.navigate(btn.dataset.page);
                });
            });

            this.pageContent.querySelectorAll('.item-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('item-detail', { id });
                });
            });

            this.pageContent.querySelectorAll('.help-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('help-detail', { id });
                });
            });

            this.pageContent.querySelectorAll('.activity-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('activity-detail', { id });
                });
            });

            this.pageContent.querySelectorAll('.notification-card[data-id]').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('notifications', { id });
                });
            });

        } catch (error) {
            showToast('加载首页失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败，请稍后重试');
        }
    }

    async renderItemsPage() {
        try {
            const data = await api.getItems({ status: 'available' });
            const items = data.items || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">闲置物品</h2>
                    <div class="page-actions">
                        ${auth.isAuthenticated ? `
                            <button class="btn btn-primary" id="publish-item-btn">
                                <i class="ri-add-line"></i> 发布物品
                            </button>
                        ` : ''}
                    </div>
                </div>

                <div class="filter-bar">
                    <div class="form-group">
                        <select class="form-control" id="filter-type">
                            <option value="">全部类型</option>
                            <option value="sell">仅售卖</option>
                            <option value="exchange">仅互换</option>
                            <option value="both">可售可换</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <select class="form-control" id="filter-category">
                            <option value="">全部分类</option>
                            <option value="电子数码">电子数码</option>
                            <option value="家居用品">家居用品</option>
                            <option value="图书文具">图书文具</option>
                            <option value="服饰鞋包">服饰鞋包</option>
                            <option value="母婴用品">母婴用品</option>
                            <option value="运动户外">运动户外</option>
                            <option value="其他">其他</option>
                        </select>
                    </div>
                    <div class="form-group" style="flex: 2;">
                        <input type="text" class="form-control" id="search-items" placeholder="搜索物品...">
                    </div>
                </div>

                <div class="grid grid-4" id="items-grid">
                    ${items.length > 0 ? items.map(item => this.renderItemCard(item)).join('') : this.renderEmptyState('暂无闲置物品')}
                </div>
            `;

            if (auth.isAuthenticated) {
                document.getElementById('publish-item-btn').addEventListener('click', () => {
                    this.showPublishItemModal();
                });
            }

            this.setupItemsFilters();

            this.pageContent.querySelectorAll('.item-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('item-detail', { id });
                });
            });

        } catch (error) {
            showToast('加载物品列表失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    setupItemsFilters() {
        const filterType = document.getElementById('filter-type');
        const filterCategory = document.getElementById('filter-category');
        const searchInput = document.getElementById('search-items');

        const filterItems = async () => {
            const params = { status: 'available' };
            if (filterType.value) params.item_type = filterType.value;
            if (filterCategory.value) params.category = filterCategory.value;
            if (searchInput.value) params.search = searchInput.value;

            try {
                const data = await api.getItems(params);
                const items = data.items || [];
                const grid = document.getElementById('items-grid');
                
                if (items.length > 0) {
                    grid.innerHTML = items.map(item => this.renderItemCard(item)).join('');
                    grid.querySelectorAll('.item-card').forEach(card => {
                        card.addEventListener('click', () => {
                            const id = card.dataset.id;
                            if (id) this.navigate('item-detail', { id });
                        });
                    });
                } else {
                    grid.innerHTML = this.renderEmptyState('暂无符合条件的物品');
                }
            } catch (error) {
                showToast('筛选失败', 'error');
            }
        };

        filterType.addEventListener('change', filterItems);
        filterCategory.addEventListener('change', filterItems);
        
        let searchTimeout;
        searchInput.addEventListener('input', () => {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(filterItems, 300);
        });
    }

    renderItemCard(item) {
        const images = item.images || [];
        const hasImages = images.length > 0;

        const typeBadges = [];
        if (item.item_type === 'sell' || item.item_type === 'both') {
            typeBadges.push('<span class="badge badge-primary">售卖</span>');
        }
        if (item.item_type === 'exchange' || item.item_type === 'both') {
            typeBadges.push('<span class="badge badge-success">互换</span>');
        }

        return `
            <div class="item-card" data-id="${item.id}" style="cursor: pointer;">
                <div class="item-image">
                    ${hasImages ? `<img src="${images[0]}" alt="${item.title}" onerror="this.parentElement.innerHTML='<i class=\\'ri-image-line\\'></i>'">` : '<i class="ri-image-line"></i>'}
                </div>
                <div class="item-content">
                    <h4 class="item-title">${item.title}</h4>
                    <div class="item-price">${item.price ? `¥${item.price}` : '面议'}</div>
                    <div class="item-meta">
                        <div class="item-type">
                            ${typeBadges.join('')}
                        </div>
                        <span>${this.formatDate(item.created_at)}</span>
                    </div>
                </div>
            </div>
        `;
    }

    async renderItemDetailPage(itemId) {
        try {
            const data = await api.getItem(itemId);
            const item = data.item;
            const images = item.images || [];

            const typeBadges = [];
            if (item.item_type === 'sell' || item.item_type === 'both') {
                typeBadges.push('<span class="badge badge-primary">售卖</span>');
            }
            if (item.item_type === 'exchange' || item.item_type === 'both') {
                typeBadges.push('<span class="badge badge-success">互换</span>');
            }

            const isOwner = auth.isAuthenticated && auth.getCurrentUser().id === item.user_id;
            const canBuy = auth.isAuthenticated && !isOwner && item.status === 'available' && (item.item_type === 'sell' || item.item_type === 'both');
            const canExchange = auth.isAuthenticated && !isOwner && item.status === 'available' && (item.item_type === 'exchange' || item.item_type === 'both');

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <button class="btn btn-secondary" id="back-btn">
                        <i class="ri-arrow-left-line"></i> 返回
                    </button>
                </div>

                <div class="detail-view">
                    <div class="detail-header">
                        <h2 class="detail-title">${item.title}</h2>
                        <div class="detail-meta">
                            <span><i class="ri-user-line"></i> 发布者: ${item.owner_name}</span>
                            <span><i class="ri-phone-line"></i> ${item.owner_phone || '未提供'}</span>
                            <span><i class="ri-time-line"></i> ${this.formatDate(item.created_at)}</span>
                            ${typeBadges.join('')}
                            <span class="badge ${item.status === 'available' ? 'badge-success' : 'badge-secondary'}">
                                ${item.status === 'available' ? '可用' : item.status === 'sold' ? '已售出' : '已互换'}
                            </span>
                        </div>
                    </div>
                    <div class="detail-body">
                        ${images.length > 0 ? `
                            <div class="detail-section">
                                <h4 class="detail-section-title">物品图片</h4>
                                <div class="grid grid-4">
                                    ${images.map(img => `
                                        <div class="item-image" style="height: 150px; border-radius: var(--radius);">
                                            <img src="${img}" alt="物品图片" style="width: 100%; height: 100%; object-fit: cover;">
                                        </div>
                                    `).join('')}
                                </div>
                            </div>
                        ` : ''}

                        <div class="detail-section">
                            <h4 class="detail-section-title">价格</h4>
                            <p style="font-size: 2rem; font-weight: 700; color: var(--primary-color);">
                                ${item.price ? `¥${item.price}` : '面议'}
                            </p>
                        </div>

                        <div class="detail-section">
                            <h4 class="detail-section-title">物品描述</h4>
                            <p style="line-height: 1.8;">${item.description || '暂无描述'}</p>
                        </div>

                        <div class="detail-section">
                            <h4 class="detail-section-title">物品信息</h4>
                            <div class="grid grid-2">
                                <div>
                                    <span style="color: var(--text-muted);">分类：</span>
                                    <span>${item.category || '未分类'}</span>
                                </div>
                                <div>
                                    <span style="color: var(--text-muted);">新旧程度：</span>
                                    <span>${item.condition || '未说明'}</span>
                                </div>
                            </div>
                        </div>

                        <div class="detail-section">
                            <div class="page-actions" style="justify-content: flex-start;">
                                ${isOwner ? `
                                    <button class="btn btn-secondary" id="edit-item-btn">
                                        <i class="ri-edit-line"></i> 编辑物品
                                    </button>
                                    <button class="btn btn-danger" id="delete-item-btn">
                                        <i class="ri-delete-bin-line"></i> 删除物品
                                    </button>
                                ` : ''}
                                ${canBuy ? `
                                    <button class="btn btn-primary" id="buy-item-btn">
                                        <i class="ri-shopping-cart-line"></i> 立即购买
                                    </button>
                                ` : ''}
                                ${canExchange ? `
                                    <button class="btn btn-success" id="exchange-item-btn">
                                        <i class="ri-exchange-line"></i> 发起互换
                                    </button>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                </div>
            `;

            document.getElementById('back-btn').addEventListener('click', () => {
                this.navigate('items');
            });

            if (isOwner) {
                document.getElementById('edit-item-btn')?.addEventListener('click', () => {
                    this.showEditItemModal(item);
                });

                document.getElementById('delete-item-btn')?.addEventListener('click', () => {
                    this.showConfirmModal('确认删除', '确定要删除这个物品吗？此操作不可恢复。', async () => {
                        try {
                            await api.deleteItem(itemId);
                            showToast('删除成功', 'success');
                            this.navigate('my-items');
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });
            }

            if (canBuy) {
                document.getElementById('buy-item-btn')?.addEventListener('click', () => {
                    this.showConfirmModal('确认购买', `确定要购买「${item.title}」吗？\n价格：${item.price ? `¥${item.price}` : '面议'}`, async () => {
                        try {
                            await api.buyItem(itemId);
                            showToast('购买成功！请联系卖家完成交易', 'success');
                            this.navigate('items');
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });
            }

            if (canExchange) {
                document.getElementById('exchange-item-btn')?.addEventListener('click', () => {
                    this.showExchangeModal(item);
                });
            }

        } catch (error) {
            showToast('加载物品详情失败', 'error');
            this.navigate('items');
        }
    }

    async renderMyItemsPage() {
        if (!auth.isAuthenticated) {
            this.showLoginModal();
            return;
        }

        try {
            const data = await api.getMyItems();
            const items = data.items || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">我的物品</h2>
                    <button class="btn btn-primary" id="publish-item-btn">
                        <i class="ri-add-line"></i> 发布新物品
                    </button>
                </div>

                <div class="tabs" id="my-items-tabs">
                    <button class="tab active" data-status="">全部</button>
                    <button class="tab" data-status="available">在售</button>
                    <button class="tab" data-status="sold">已售出</button>
                    <button class="tab" data-status="exchanged">已互换</button>
                </div>

                <div class="grid grid-4" id="my-items-grid">
                    ${items.length > 0 ? items.map(item => this.renderItemCard(item)).join('') : this.renderEmptyState('您还没有发布任何物品')}
                </div>
            `;

            document.getElementById('publish-item-btn').addEventListener('click', () => {
                this.showPublishItemModal();
            });

            document.querySelectorAll('#my-items-tabs .tab').forEach(tab => {
                tab.addEventListener('click', async () => {
                    document.querySelectorAll('#my-items-tabs .tab').forEach(t => t.classList.remove('active'));
                    tab.classList.add('active');

                    try {
                        const status = tab.dataset.status;
                        const params = {};
                        if (status) params.status = status;
                        const data = await api.getMyItems();
                        let filteredItems = data.items || [];
                        if (status) {
                            filteredItems = filteredItems.filter(item => item.status === status);
                        }
                        
                        const grid = document.getElementById('my-items-grid');
                        if (filteredItems.length > 0) {
                            grid.innerHTML = filteredItems.map(item => this.renderItemCard(item)).join('');
                            grid.querySelectorAll('.item-card').forEach(card => {
                                card.addEventListener('click', () => {
                                    const id = card.dataset.id;
                                    if (id) this.navigate('item-detail', { id });
                                });
                            });
                        } else {
                            grid.innerHTML = this.renderEmptyState('暂无符合条件的物品');
                        }
                    } catch (error) {
                        showToast('筛选失败', 'error');
                    }
                });
            });

            this.pageContent.querySelectorAll('.item-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('item-detail', { id });
                });
            });

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    async renderExchangeRequestsPage() {
        if (!auth.isAuthenticated) {
            this.showLoginModal();
            return;
        }

        try {
            const data = await api.getExchangeRequests();
            const requests = data.requests || [];

            const pendingRequests = requests.filter(r => r.status === 'pending');
            const approvedRequests = requests.filter(r => r.status === 'approved');
            const rejectedRequests = requests.filter(r => r.status === 'rejected');

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">互换请求</h2>
                </div>

                <div class="tabs" id="exchange-tabs">
                    <button class="tab active" data-type="pending">待处理 (${pendingRequests.length})</button>
                    <button class="tab" data-type="approved">已同意 (${approvedRequests.length})</button>
                    <button class="tab" data-type="rejected">已拒绝 (${rejectedRequests.length})</button>
                </div>

                <div id="exchange-requests-container">
                    ${pendingRequests.length > 0 ? pendingRequests.map(req => this.renderExchangeRequestCard(req)).join('') : this.renderEmptyState('暂无待处理的互换请求')}
                </div>
            `;

            document.querySelectorAll('#exchange-tabs .tab').forEach(tab => {
                tab.addEventListener('click', () => {
                    document.querySelectorAll('#exchange-tabs .tab').forEach(t => t.classList.remove('active'));
                    tab.classList.add('active');

                    const type = tab.dataset.type;
                    let filteredRequests = [];
                    if (type === 'pending') filteredRequests = pendingRequests;
                    else if (type === 'approved') filteredRequests = approvedRequests;
                    else if (type === 'rejected') filteredRequests = rejectedRequests;

                    const container = document.getElementById('exchange-requests-container');
                    if (filteredRequests.length > 0) {
                        container.innerHTML = filteredRequests.map(req => this.renderExchangeRequestCard(req)).join('');
                        this.bindExchangeRequestEvents();
                    } else {
                        container.innerHTML = this.renderEmptyState('暂无互换请求');
                    }
                });
            });

            this.bindExchangeRequestEvents();

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    renderExchangeRequestCard(req) {
        const currentUserId = auth.isAuthenticated ? auth.getCurrentUser().id : null;
        const isReceived = req.to_user_id === currentUserId;

        return `
            <div class="card mb-4">
                <div class="card-header">
                    <h3 class="card-title">
                        ${isReceived ? '<i class="ri-inbox-line"></i> 收到的互换请求' : '<i class="ri-send-plane-line"></i> 发出的互换请求'}
                    </h3>
                    <span class="badge ${req.status === 'pending' ? 'badge-warning' : req.status === 'approved' ? 'badge-success' : 'badge-danger'}">
                        ${req.status === 'pending' ? '待处理' : req.status === 'approved' ? '已同意' : '已拒绝'}
                    </span>
                </div>
                <div class="card-body">
                    <div class="grid grid-2">
                        <div class="card" style="margin-bottom: 0;">
                            <div class="card-header">
                                <span class="badge ${isReceived ? 'badge-success' : 'badge-primary'}">
                                    ${isReceived ? '我的物品' : '我用的物品'}
                                </span>
                            </div>
                            <div class="card-body">
                                <h4>${isReceived ? req.to_item_title : req.from_item_title}</h4>
                                <p style="color: var(--text-muted); font-size: 14px;">
                                    ${isReceived ? '发布者：' + req.to_user_name : '发布者：' + req.from_user_name}
                                </p>
                            </div>
                        </div>
                        <div style="display: flex; align-items: center; justify-content: center;">
                            <i class="ri-arrow-left-right-line" style="font-size: 2rem; color: var(--primary-color);"></i>
                        </div>
                    </div>
                    ${req.message ? `
                        <div class="mt-4" style="padding: 12px; background: var(--bg-color); border-radius: var(--radius);">
                            <p style="margin: 0;"><strong>留言：</strong>${req.message}</p>
                        </div>
                    ` : ''}
                    <p style="margin-top: 12px; color: var(--text-muted); font-size: 13px;">
                        ${this.formatDate(req.created_at)}
                    </p>
                </div>
                ${req.status === 'pending' && isReceived ? `
                    <div class="card-footer">
                        <button class="btn btn-success approve-exchange-btn" data-id="${req.id}">
                            <i class="ri-check-line"></i> 同意互换
                        </button>
                        <button class="btn btn-danger reject-exchange-btn" data-id="${req.id}">
                            <i class="ri-close-line"></i> 拒绝
                        </button>
                    </div>
                ` : ''}
            </div>
        `;
    }

    bindExchangeRequestEvents() {
        document.querySelectorAll('.approve-exchange-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.dataset.id;
                try {
                    await api.approveExchangeRequest(id);
                    showToast('互换成功！', 'success');
                    this.navigate('exchange-requests');
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });
        });

        document.querySelectorAll('.reject-exchange-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.dataset.id;
                try {
                    await api.rejectExchangeRequest(id);
                    showToast('已拒绝互换请求', 'success');
                    this.navigate('exchange-requests');
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });
        });
    }

    async renderHelpPage() {
        try {
            const data = await api.getHelpRequests();
            const helps = data.help_requests || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">求助信息</h2>
                    <div class="page-actions">
                        ${auth.isAuthenticated ? `
                            <button class="btn btn-primary" id="publish-help-btn">
                                <i class="ri-add-line"></i> 发布求助
                            </button>
                        ` : ''}
                    </div>
                </div>

                <div class="filter-bar">
                    <div class="form-group">
                        <select class="form-control" id="filter-help-status">
                            <option value="">全部状态</option>
                            <option value="open">进行中</option>
                            <option value="in_progress">帮扶中</option>
                            <option value="completed">已完成</option>
                            <option value="closed">已关闭</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <select class="form-control" id="filter-help-category">
                            <option value="">全部分类</option>
                            <option value="代购跑腿">代购跑腿</option>
                            <option value="搬运重物">搬运重物</option>
                            <option value="临时照顾">临时照顾</option>
                            <option value="技能帮忙">技能帮忙</option>
                            <option value="其他">其他</option>
                        </select>
                    </div>
                    <div class="form-group" style="flex: 2;">
                        <input type="text" class="form-control" id="search-help" placeholder="搜索求助...">
                    </div>
                </div>

                <div id="helps-container">
                    ${helps.length > 0 ? helps.map(help => this.renderHelpCard(help)).join('') : this.renderEmptyState('暂无求助信息')}
                </div>
            `;

            if (auth.isAuthenticated) {
                document.getElementById('publish-help-btn').addEventListener('click', () => {
                    this.showPublishHelpModal();
                });
            }

            this.pageContent.querySelectorAll('.help-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('help-detail', { id });
                });
            });

            this.setupHelpFilters();

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    setupHelpFilters() {
        const statusSelect = document.getElementById('filter-help-status');
        const categorySelect = document.getElementById('filter-help-category');
        const searchInput = document.getElementById('search-help');

        const filterHelps = async () => {
            const params = {};
            if (statusSelect.value) params.status = statusSelect.value;
            if (categorySelect.value) params.category = categorySelect.value;
            if (searchInput.value) params.search = searchInput.value;

            try {
                const data = await api.getHelpRequests(params);
                const helps = data.help_requests || [];
                const container = document.getElementById('helps-container');
                
                if (helps.length > 0) {
                    container.innerHTML = helps.map(help => this.renderHelpCard(help)).join('');
                    container.querySelectorAll('.help-card').forEach(card => {
                        card.addEventListener('click', () => {
                            const id = card.dataset.id;
                            if (id) this.navigate('help-detail', { id });
                        });
                    });
                } else {
                    container.innerHTML = this.renderEmptyState('暂无符合条件的求助');
                }
            } catch (error) {
                showToast('筛选失败', 'error');
            }
        };

        statusSelect.addEventListener('change', filterHelps);
        categorySelect.addEventListener('change', filterHelps);
        
        let searchTimeout;
        searchInput.addEventListener('input', () => {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(filterHelps, 300);
        });
    }

    renderHelpCard(help) {
        const statusMap = {
            'open': { text: '待帮扶', class: 'badge-warning' },
            'in_progress': { text: '帮扶中', class: 'badge-primary' },
            'completed': { text: '已完成', class: 'badge-success' },
            'closed': { text: '已关闭', class: 'badge-secondary' }
        };

        const status = statusMap[help.status] || statusMap['open'];

        return `
            <div class="help-card mb-4" data-id="${help.id}" style="cursor: pointer;">
                <div class="help-header">
                    <h4 class="help-title">${help.title}</h4>
                    <span class="badge ${status.class}">${status.text}</span>
                </div>
                <p class="help-description">${(help.description || '').substring(0, 100)}${help.description && help.description.length > 100 ? '...' : ''}</p>
                <div class="help-footer">
                    <div class="help-meta">
                        <span><i class="ri-user-line"></i> ${help.requester_name}</span>
                        ${help.location ? `<span><i class="ri-map-pin-line"></i> ${help.location}</span>` : ''}
                    </div>
                    <span style="color: var(--text-muted); font-size: 13px;">${this.formatDate(help.created_at)}</span>
                </div>
            </div>
        `;
    }

    async renderHelpDetailPage(helpId) {
        try {
            const data = await api.getHelpRequest(helpId);
            const help = data.help_request;
            const responses = data.responses || [];

            const statusMap = {
                'open': { text: '待帮扶', class: 'badge-warning' },
                'in_progress': { text: '帮扶中', class: 'badge-primary' },
                'completed': { text: '已完成', class: 'badge-success' },
                'closed': { text: '已关闭', class: 'badge-secondary' }
            };

            const status = statusMap[help.status] || statusMap['open'];
            const isOwner = auth.isAuthenticated && auth.getCurrentUser().id === help.user_id;
            const canRespond = auth.isAuthenticated && !isOwner && (help.status === 'open' || help.status === 'in_progress');
            const hasResponded = responses.some(r => r.helper_id === auth.getCurrentUser()?.id);

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <button class="btn btn-secondary" id="back-btn">
                        <i class="ri-arrow-left-line"></i> 返回
                    </button>
                </div>

                <div class="detail-view mb-4">
                    <div class="detail-header">
                        <h2 class="detail-title">${help.title}</h2>
                        <div class="detail-meta">
                            <span><i class="ri-user-line"></i> 求助者: ${help.requester_name}</span>
                            ${help.contact_phone ? `<span><i class="ri-phone-line"></i> ${help.contact_phone}</span>` : ''}
                            ${help.location ? `<span><i class="ri-map-pin-line"></i> ${help.location}</span>` : ''}
                            <span><i class="ri-time-line"></i> ${this.formatDate(help.created_at)}</span>
                            <span class="badge ${status.class}">${status.text}</span>
                            ${help.category ? `<span class="badge badge-primary">${help.category}</span>` : ''}
                        </div>
                    </div>
                    <div class="detail-body">
                        <div class="detail-section">
                            <h4 class="detail-section-title">求助内容</h4>
                            <p style="line-height: 1.8; white-space: pre-wrap;">${help.description || '暂无描述'}</p>
                        </div>

                        <div class="detail-section">
                            <div class="page-actions" style="justify-content: flex-start;">
                                ${isOwner ? `
                                    <button class="btn btn-secondary" id="edit-help-btn">
                                        <i class="ri-edit-line"></i> 编辑
                                    </button>
                                    <button class="btn btn-danger" id="delete-help-btn">
                                        <i class="ri-delete-bin-line"></i> 删除
                                    </button>
                                ` : ''}
                                ${canRespond && !hasResponded ? `
                                    <button class="btn btn-primary" id="respond-help-btn">
                                        <i class="ri-hand-heart-line"></i> 我来帮扶
                                    </button>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title"><i class="ri-message-3-line"></i> 帮扶响应 (${responses.length})</h3>
                    </div>
                    <div class="card-body" style="padding: 0;">
                        ${responses.length > 0 ? responses.map(resp => this.renderHelpResponseCard(resp, isOwner, help.status)).join('') : this.renderEmptyState('暂无帮扶响应')}
                    </div>
                </div>
            `;

            document.getElementById('back-btn').addEventListener('click', () => {
                this.navigate('help');
            });

            if (isOwner) {
                document.getElementById('edit-help-btn')?.addEventListener('click', () => {
                    this.showEditHelpModal(help);
                });

                document.getElementById('delete-help-btn')?.addEventListener('click', () => {
                    this.showConfirmModal('确认删除', '确定要删除这条求助信息吗？', async () => {
                        try {
                            await api.deleteHelpRequest(helpId);
                            showToast('删除成功', 'success');
                            this.navigate('help');
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });
            }

            if (canRespond && !hasResponded) {
                document.getElementById('respond-help-btn')?.addEventListener('click', () => {
                    this.showRespondHelpModal(helpId);
                });
            }

            this.bindHelpResponseEvents(isOwner);

        } catch (error) {
            showToast('加载失败', 'error');
            this.navigate('help');
        }
    }

    renderHelpResponseCard(resp, isOwner, helpStatus) {
        const statusMap = {
            'pending': { text: '待接受', class: 'badge-warning' },
            'accepted': { text: '已接受', class: 'badge-primary' },
            'rejected': { text: '已拒绝', class: 'badge-danger' },
            'completed': { text: '已完成', class: 'badge-success' }
        };

        const status = statusMap[resp.status] || statusMap['pending'];

        return `
            <div class="help-card" style="box-shadow: none; border-bottom: 1px solid var(--border-color); border-radius: 0; margin-bottom: 0;">
                <div class="help-header">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <div class="user-avatar" style="width: 40px; height: 40px; font-size: 1rem;">
                            ${resp.helper_name?.charAt(0) || '?'}
                        </div>
                        <div>
                            <h4 style="margin-bottom: 4px;">${resp.helper_name}</h4>
                            <p style="color: var(--text-muted); font-size: 13px;">
                                ${resp.helper_phone || '未提供联系方式'}
                            </p>
                        </div>
                    </div>
                    <span class="badge ${status.class}">${status.text}</span>
                </div>
                ${resp.message ? `<p style="margin-bottom: 12px;">${resp.message}</p>` : ''}
                <p style="color: var(--text-muted); font-size: 13px;">${this.formatDate(resp.created_at)}</p>
                
                ${isOwner && resp.status === 'pending' ? `
                    <div style="margin-top: 12px; display: flex; gap: 8px;">
                        <button class="btn btn-sm btn-success accept-response-btn" data-id="${resp.id}">
                            <i class="ri-check-line"></i> 接受
                        </button>
                        <button class="btn btn-sm btn-danger reject-response-btn" data-id="${resp.id}">
                            <i class="ri-close-line"></i> 拒绝
                        </button>
                    </div>
                ` : ''}
                
                ${isOwner && resp.status === 'accepted' ? `
                    <div style="margin-top: 12px;">
                        <button class="btn btn-sm btn-success complete-response-btn" data-id="${resp.id}">
                            <i class="ri-check-double-line"></i> 标记完成
                        </button>
                    </div>
                ` : ''}
            </div>
        `;
    }

    bindHelpResponseEvents(isOwner) {
        document.querySelectorAll('.accept-response-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.dataset.id;
                try {
                    await api.acceptHelpResponse(id);
                    showToast('已接受帮扶响应', 'success');
                    this.renderHelpDetailPage(this.currentParams.id);
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });
        });

        document.querySelectorAll('.reject-response-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.dataset.id;
                try {
                    await api.rejectHelpResponse(id);
                    showToast('已拒绝帮扶响应', 'success');
                    this.renderHelpDetailPage(this.currentParams.id);
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });
        });

        document.querySelectorAll('.complete-response-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.dataset.id;
                this.showConfirmModal('确认完成', '确定要标记为已完成吗？', async () => {
                    try {
                        await api.completeHelpResponse(id);
                        showToast('求助已完成', 'success');
                        this.renderHelpDetailPage(this.currentParams.id);
                    } catch (error) {
                        showToast(error.message, 'error');
                    }
                });
            });
        });
    }

    async renderMyHelpsPage() {
        if (!auth.isAuthenticated) {
            this.showLoginModal();
            return;
        }

        try {
            const [myHelpsData, myResponsesData] = await Promise.all([
                api.getMyHelpRequests(),
                api.getMyHelpResponses()
            ]);

            const myHelps = myHelpsData.help_requests || [];
            const myResponses = myResponsesData.responses || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">我的求助</h2>
                </div>

                <div class="tabs" id="my-helps-tabs">
                    <button class="tab active" data-type="published">我发布的 (${myHelps.length})</button>
                    <button class="tab" data-type="responded">我响应的 (${myResponses.length})</button>
                </div>

                <div id="my-helps-container">
                    ${myHelps.length > 0 ? myHelps.map(help => this.renderHelpCard(help)).join('') : this.renderEmptyState('您还没有发布任何求助')}
                </div>
            `;

            document.querySelectorAll('#my-helps-tabs .tab').forEach(tab => {
                tab.addEventListener('click', () => {
                    document.querySelectorAll('#my-helps-tabs .tab').forEach(t => t.classList.remove('active'));
                    tab.classList.add('active');

                    const type = tab.dataset.type;
                    const container = document.getElementById('my-helps-container');
                    
                    if (type === 'published') {
                        if (myHelps.length > 0) {
                            container.innerHTML = myHelps.map(help => this.renderHelpCard(help)).join('');
                        } else {
                            container.innerHTML = this.renderEmptyState('您还没有发布任何求助');
                        }
                    } else {
                        if (myResponses.length > 0) {
                            container.innerHTML = myResponses.map(resp => `
                                <div class="card mb-4">
                                    <div class="card-body">
                                        <h4 style="margin-bottom: 8px;">响应求助</h4>
                                        ${resp.message ? `<p style="margin-bottom: 8px;">${resp.message}</p>` : ''}
                                        <p style="color: var(--text-muted); font-size: 13px;">
                                            ${this.formatDate(resp.created_at)}
                                            <span class="badge ${resp.status === 'accepted' ? 'badge-primary' : resp.status === 'completed' ? 'badge-success' : 'badge-secondary'}" style="margin-left: 8px;">
                                                ${resp.status === 'accepted' ? '已接受' : resp.status === 'completed' ? '已完成' : '待处理'}
                                            </span>
                                        </p>
                                    </div>
                                </div>
                            `).join('');
                        } else {
                            container.innerHTML = this.renderEmptyState('您还没有响应任何求助');
                        }
                    }

                    container.querySelectorAll('.help-card').forEach(card => {
                        card.addEventListener('click', () => {
                            const id = card.dataset.id;
                            if (id) this.navigate('help-detail', { id });
                        });
                    });
                });
            });

            this.pageContent.querySelectorAll('.help-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('help-detail', { id });
                });
            });

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    async renderNotificationsPage() {
        try {
            const data = await api.getNotifications();
            const notifications = data.notifications || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">社区通知</h2>
                    <div class="page-actions">
                        ${auth.isAdmin() ? `
                            <button class="btn btn-primary" id="publish-notification-btn">
                                <i class="ri-add-line"></i> 发布通知
                            </button>
                        ` : ''}
                    </div>
                </div>

                <div class="filter-bar">
                    <div class="form-group">
                        <select class="form-control" id="filter-notification-category">
                            <option value="">全部分类</option>
                            <option value="general">一般通知</option>
                            <option value="important">重要通知</option>
                            <option value="emergency">紧急通知</option>
                        </select>
                    </div>
                </div>

                <div id="notifications-container">
                    ${notifications.length > 0 ? notifications.map(n => this.renderNotificationCard(n)).join('') : this.renderEmptyState('暂无通知')}
                </div>
            `;

            if (auth.isAdmin()) {
                document.getElementById('publish-notification-btn').addEventListener('click', () => {
                    this.showPublishNotificationModal();
                });
            }

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    renderNotificationCard(notification) {
        const categoryMap = {
            'general': { text: '一般', class: 'badge-secondary' },
            'important': { text: '重要', class: 'badge-warning' },
            'emergency': { text: '紧急', class: 'badge-danger' }
        };

        const category = categoryMap[notification.category] || categoryMap['general'];

        return `
            <div class="notification-card ${notification.is_pinned ? 'pinned' : ''} mb-4" style="cursor: pointer;" data-id="${notification.id}">
                <div class="notification-header">
                    <h4 class="notification-title">${notification.title}</h4>
                    <div style="display: flex; gap: 8px; align-items: center;">
                        ${notification.is_pinned ? '<span class="badge badge-danger">置顶</span>' : ''}
                        <span class="badge ${category.class}">${category.text}</span>
                    </div>
                </div>
                <div class="notification-meta">
                    <span><i class="ri-user-line"></i> ${notification.admin_name}</span>
                    <span><i class="ri-time-line"></i> ${this.formatDate(notification.created_at)}</span>
                </div>
                <div class="notification-content">
                    ${notification.description || notification.content.substring(0, 150)}${notification.content && notification.content.length > 150 ? '...' : ''}
                </div>
                <p style="margin-top: 12px; color: var(--primary-color); font-size: 14px; text-align: right;">
                    查看详情 <i class="ri-arrow-right-line"></i>
                </p>
            </div>
        `;
    }

    async renderActivitiesPage() {
        try {
            const data = await api.getActivities();
            const activities = data.activities || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">邻里活动</h2>
                    <div class="page-actions">
                        ${auth.isAdmin() ? `
                            <button class="btn btn-primary" id="publish-activity-btn">
                                <i class="ri-add-line"></i> 发布活动
                            </button>
                        ` : ''}
                    </div>
                </div>

                <div class="filter-bar">
                    <div class="form-group">
                        <select class="form-control" id="filter-activity-category">
                            <option value="">全部分类</option>
                            <option value="文体活动">文体活动</option>
                            <option value="志愿服务">志愿服务</option>
                            <option value="教育培训">教育培训</option>
                            <option value="亲子活动">亲子活动</option>
                            <option value="其他">其他</option>
                        </select>
                    </div>
                </div>

                <div id="activities-container">
                    ${activities.length > 0 ? activities.map(activity => this.renderActivityCard(activity)).join('') : this.renderEmptyState('暂无活动')}
                </div>
            `;

            if (auth.isAdmin()) {
                document.getElementById('publish-activity-btn').addEventListener('click', () => {
                    this.showPublishActivityModal();
                });
            }

            this.pageContent.querySelectorAll('.activity-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('activity-detail', { id });
                });
            });

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    renderActivityCard(activity) {
        const startDate = new Date(activity.start_time);
        const month = startDate.toLocaleDateString('zh-CN', { month: 'short' });
        const day = startDate.getDate();

        const statusMap = {
            'draft': { text: '草稿', class: 'badge-secondary' },
            'published': { text: '报名中', class: 'badge-success' },
            'in_progress': { text: '进行中', class: 'badge-primary' },
            'completed': { text: '已结束', class: 'badge-secondary' },
            'cancelled': { text: '已取消', class: 'badge-danger' }
        };

        const status = statusMap[activity.status] || statusMap['published'];

        return `
            <div class="activity-card mb-4" data-id="${activity.id}" style="cursor: pointer;">
                <div class="activity-date">
                    <div class="day">${day}</div>
                    <div class="month">${month}</div>
                </div>
                <div class="activity-content">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <h4 class="activity-title">${activity.title}</h4>
                        <span class="badge ${status.class}">${status.text}</span>
                    </div>
                    <p style="color: var(--text-muted); margin-bottom: 8px;">
                        ${(activity.description || '').substring(0, 80)}${activity.description && activity.description.length > 80 ? '...' : ''}
                    </p>
                    <div class="activity-meta">
                        <span><i class="ri-map-pin-line"></i> ${activity.location}</span>
                        <span><i class="ri-user-line"></i> ${activity.registered_count}${activity.max_participants > 0 ? '/' + activity.max_participants : ''} 人</span>
                        ${activity.category ? `<span><i class="ri-price-tag-3-line"></i> ${activity.category}</span>` : ''}
                    </div>
                </div>
            </div>
        `;
    }

    async renderActivityDetailPage(activityId) {
        try {
            const data = await api.getActivity(activityId);
            const activity = data.activity;
            const registrations = data.registrations || [];

            const startDate = new Date(activity.start_time);
            const endDate = new Date(activity.end_time);

            const statusMap = {
                'draft': { text: '草稿', class: 'badge-secondary' },
                'published': { text: '报名中', class: 'badge-success' },
                'in_progress': { text: '进行中', class: 'badge-primary' },
                'completed': { text: '已结束', class: 'badge-secondary' },
                'cancelled': { text: '已取消', class: 'badge-danger' }
            };

            const status = statusMap[activity.status] || statusMap['published'];
            const isAdmin = auth.isAdmin();
            const isRegistered = auth.isAuthenticated && registrations.some(r => r.user_id === auth.getCurrentUser().id);
            const myRegistration = registrations.find(r => r.user_id === auth.getCurrentUser()?.id);
            const canRegister = auth.isAuthenticated && !isRegistered && activity.status === 'published';
            const canCancel = auth.isAuthenticated && isRegistered && myRegistration?.status === 'registered';
            const isFull = activity.max_participants > 0 && activity.registered_count >= activity.max_participants;

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <button class="btn btn-secondary" id="back-btn">
                        <i class="ri-arrow-left-line"></i> 返回
                    </button>
                </div>

                <div class="detail-view mb-4">
                    <div class="detail-header">
                        <h2 class="detail-title">${activity.title}</h2>
                        <div class="detail-meta">
                            <span><i class="ri-user-line"></i> 发布者: ${activity.creator_name}</span>
                            <span class="badge ${status.class}">${status.text}</span>
                            ${activity.category ? `<span class="badge badge-primary">${activity.category}</span>` : ''}
                        </div>
                    </div>
                    <div class="detail-body">
                        ${activity.images?.length > 0 ? `
                            <div class="detail-section">
                                <h4 class="detail-section-title">活动图片</h4>
                                <div class="grid grid-4">
                                    ${activity.images.map(img => `
                                        <div class="item-image" style="height: 150px; border-radius: var(--radius);">
                                            <img src="${img}" alt="活动图片" style="width: 100%; height: 100%; object-fit: cover;">
                                        </div>
                                    `).join('')}
                                </div>
                            </div>
                        ` : ''}

                        <div class="detail-section">
                            <h4 class="detail-section-title">活动详情</h4>
                            <p style="line-height: 1.8; white-space: pre-wrap;">${activity.description || '暂无描述'}</p>
                        </div>

                        <div class="detail-section">
                            <h4 class="detail-section-title">活动信息</h4>
                            <div class="grid grid-2">
                                <div>
                                    <span style="color: var(--text-muted);">活动时间：</span>
                                    <span>${this.formatDateTime(activity.start_time)} - ${this.formatDateTime(activity.end_time)}</span>
                                </div>
                                <div>
                                    <span style="color: var(--text-muted);">活动地点：</span>
                                    <span>${activity.location}</span>
                                </div>
                                <div>
                                    <span style="color: var(--text-muted);">报名人数：</span>
                                    <span>${activity.registered_count}${activity.max_participants > 0 ? '/' + activity.max_participants : ''} 人</span>
                                </div>
                            </div>
                        </div>

                        <div class="detail-section">
                            <div class="page-actions" style="justify-content: flex-start;">
                                ${isAdmin ? `
                                    <button class="btn btn-secondary" id="edit-activity-btn">
                                        <i class="ri-edit-line"></i> 编辑活动
                                    </button>
                                    <button class="btn btn-danger" id="delete-activity-btn">
                                        <i class="ri-delete-bin-line"></i> 删除活动
                                    </button>
                                ` : ''}
                                ${canRegister ? `
                                    <button class="btn btn-primary" id="register-activity-btn" ${isFull ? 'disabled' : ''}>
                                        <i class="ri-check-line"></i> ${isFull ? '名额已满' : '立即报名'}
                                    </button>
                                ` : ''}
                                ${canCancel ? `
                                    <button class="btn btn-danger" id="cancel-activity-btn">
                                        <i class="ri-close-line"></i> 取消报名
                                    </button>
                                ` : ''}
                                ${isRegistered && myRegistration ? `
                                    <span class="badge ${myRegistration.status === 'checked_in' ? 'badge-success' : 'badge-primary'}">
                                        已报名 ${myRegistration.status === 'checked_in' ? '(已签到)' : ''}
                                    </span>
                                ` : ''}
                            </div>
                        </div>
                    </div>
                </div>

                ${isAdmin ? `
                    <div class="card">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-user-settings-line"></i> 报名管理 (${registrations.length})</h3>
                        </div>
                        <div class="card-body" style="padding: 0;">
                            ${registrations.length > 0 ? registrations.map(reg => `
                                <div class="help-card" style="box-shadow: none; border-bottom: 1px solid var(--border-color); border-radius: 0; margin-bottom: 0;">
                                    <div style="display: flex; justify-content: space-between; align-items: center;">
                                        <div style="display: flex; align-items: center; gap: 12px;">
                                            <div class="user-avatar" style="width: 40px; height: 40px; font-size: 1rem;">
                                                ${reg.user_name?.charAt(0) || '?'}
                                            </div>
                                            <div>
                                                <h4 style="margin-bottom: 4px;">${reg.user_name}</h4>
                                                <p style="color: var(--text-muted); font-size: 13px;">
                                                    ${reg.user_phone || '未提供电话'}
                                                    ${reg.note ? ` | ${reg.note}` : ''}
                                                </p>
                                            </div>
                                        </div>
                                        <div style="display: flex; align-items: center; gap: 12px;">
                                            <span class="badge ${reg.status === 'checked_in' ? 'badge-success' : reg.status === 'registered' ? 'badge-primary' : 'badge-secondary'}">
                                                ${reg.status === 'checked_in' ? '已签到' : reg.status === 'registered' ? '已报名' : '已取消'}
                                            </span>
                                            ${reg.status === 'registered' ? `
                                                <button class="btn btn-sm btn-success checkin-btn" data-id="${reg.id}">
                                                    签到核销
                                                </button>
                                            ` : ''}
                                        </div>
                                    </div>
                                    <p style="margin-top: 8px; color: var(--text-muted); font-size: 13px;">
                                        报名时间: ${this.formatDate(reg.created_at)}
                                        ${reg.check_in_time ? ` | 签到时间: ${this.formatDateTime(reg.check_in_time)}` : ''}
                                    </p>
                                </div>
                            `).join('') : this.renderEmptyState('暂无报名')}
                        </div>
                    </div>
                ` : ''}
            `;

            document.getElementById('back-btn').addEventListener('click', () => {
                this.navigate('activities');
            });

            if (isAdmin) {
                document.getElementById('edit-activity-btn')?.addEventListener('click', () => {
                    this.showEditActivityModal(activity);
                });

                document.getElementById('delete-activity-btn')?.addEventListener('click', () => {
                    this.showConfirmModal('确认删除', '确定要删除这个活动吗？', async () => {
                        try {
                            await api.deleteActivity(activityId);
                            showToast('删除成功', 'success');
                            this.navigate('activities');
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });

                document.querySelectorAll('.checkin-btn').forEach(btn => {
                    btn.addEventListener('click', async () => {
                        const regId = btn.dataset.id;
                        try {
                            await api.checkinActivity(regId);
                            showToast('签到成功', 'success');
                            this.renderActivityDetailPage(activityId);
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });
            }

            if (canRegister) {
                document.getElementById('register-activity-btn')?.addEventListener('click', async () => {
                    this.showRegisterActivityModal(activityId);
                });
            }

            if (canCancel) {
                document.getElementById('cancel-activity-btn')?.addEventListener('click', () => {
                    this.showConfirmModal('确认取消', '确定要取消报名这个活动吗？', async () => {
                        try {
                            await api.cancelActivityRegistration(activityId);
                            showToast('取消报名成功', 'success');
                            this.renderActivityDetailPage(activityId);
                        } catch (error) {
                            showToast(error.message, 'error');
                        }
                    });
                });
            }

        } catch (error) {
            showToast('加载失败', 'error');
            this.navigate('activities');
        }
    }

    async renderMyActivitiesPage() {
        if (!auth.isAuthenticated) {
            this.showLoginModal();
            return;
        }

        try {
            const data = await api.getMyActivities();
            const activities = data.activities || [];
            const registrations = data.registrations || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">我的活动</h2>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title"><i class="ri-calendar-check-line"></i> 已报名的活动 (${activities.length})</h3>
                    </div>
                    <div class="card-body" style="padding: 0;">
                        ${activities.length > 0 ? activities.map(activity => this.renderActivityCard(activity)).join('') : this.renderEmptyState('您还没有报名任何活动')}
                    </div>
                </div>
            `;

            this.pageContent.querySelectorAll('.activity-card').forEach(card => {
                card.addEventListener('click', () => {
                    const id = card.dataset.id;
                    if (id) this.navigate('activity-detail', { id });
                });
            });

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    async renderProfilePage() {
        if (!auth.isAuthenticated) {
            this.showLoginModal();
            return;
        }

        try {
            const user = auth.getCurrentUser();
            const communitiesData = await api.getCommunities();
            const communities = communitiesData.communities || [];

            this.pageContent.innerHTML = `
                <div class="page-header">
                    <h2 class="page-title">个人中心</h2>
                </div>

                <div class="grid grid-2">
                    <div class="card">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-user-line"></i> 基本信息</h3>
                        </div>
                        <div class="card-body">
                            <div style="display: flex; align-items: center; gap: 16px; margin-bottom: 20px;">
                                <div class="user-avatar" style="width: 80px; height: 80px; font-size: 2rem;">
                                    ${user.name.charAt(0).toUpperCase()}
                                </div>
                                <div>
                                    <h3 style="margin-bottom: 4px;">${user.name}</h3>
                                    <p style="color: var(--text-muted);">@${user.username}</p>
                                    ${user.role === 'admin' ? '<span class="admin-badge" style="margin-top: 8px; display: inline-block;">管理员</span>' : ''}
                                </div>
                            </div>
                            <div class="grid grid-2">
                                <div class="form-group">
                                    <label class="form-label">姓名</label>
                                    <input type="text" class="form-control" id="profile-name" value="${user.name}" placeholder="请输入姓名">
                                </div>
                                <div class="form-group">
                                    <label class="form-label">手机号</label>
                                    <input type="text" class="form-control" id="profile-phone" value="${user.phone || ''}" placeholder="请输入手机号">
                                </div>
                                <div class="form-group" style="grid-column: span 2;">
                                    <label class="form-label">所属社区</label>
                                    <select class="form-control" id="profile-community">
                                        <option value="">请选择社区</option>
                                        ${communities.map(c => `<option value="${c.id}" ${user.community_id === c.id ? 'selected' : ''}>${c.name}</option>`).join('')}
                                    </select>
                                </div>
                            </div>
                            <button class="btn btn-primary" id="save-profile-btn">
                                <i class="ri-save-line"></i> 保存修改
                            </button>
                        </div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <h3 class="card-title"><i class="ri-lock-line"></i> 修改密码</h3>
                        </div>
                        <div class="card-body">
                            <div class="form-group">
                                <label class="form-label">新密码</label>
                                <input type="password" class="form-control" id="new-password" placeholder="请输入新密码">
                            </div>
                            <div class="form-group">
                                <label class="form-label">确认密码</label>
                                <input type="password" class="form-control" id="confirm-password" placeholder="请再次输入新密码">
                            </div>
                            <button class="btn btn-primary" id="change-password-btn">
                                <i class="ri-key-line"></i> 修改密码
                            </button>
                        </div>
                    </div>
                </div>
            `;

            document.getElementById('save-profile-btn').addEventListener('click', async () => {
                const name = document.getElementById('profile-name').value;
                const phone = document.getElementById('profile-phone').value;
                const communityId = document.getElementById('profile-community').value;

                const updateData = {};
                if (name) updateData.name = name;
                if (phone) updateData.phone = phone;
                if (communityId) updateData.community_id = parseInt(communityId) || null;

                try {
                    await api.updateProfile(updateData);
                    await auth.loadProfile();
                    showToast('保存成功', 'success');
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });

            document.getElementById('change-password-btn').addEventListener('click', async () => {
                const newPassword = document.getElementById('new-password').value;
                const confirmPassword = document.getElementById('confirm-password').value;

                if (!newPassword) {
                    showToast('请输入新密码', 'warning');
                    return;
                }

                if (newPassword !== confirmPassword) {
                    showToast('两次输入的密码不一致', 'error');
                    return;
                }

                try {
                    await api.updateProfile({ password: newPassword });
                    showToast('密码修改成功', 'success');
                    document.getElementById('new-password').value = '';
                    document.getElementById('confirm-password').value = '';
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });

        } catch (error) {
            showToast('加载失败', 'error');
            this.pageContent.innerHTML = this.renderEmptyState('加载失败');
        }
    }

    async renderAdminManagePage() {
        if (!auth.isAdmin()) {
            showToast('权限不足', 'error');
            this.navigate('home');
            return;
        }

        this.pageContent.innerHTML = `
            <div class="page-header">
                <h2 class="page-title">管理员控制台</h2>
            </div>

            <div class="grid grid-2">
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title"><i class="ri-building-line"></i> 社区管理</h3>
                    </div>
                    <div class="card-body">
                        <p style="margin-bottom: 16px;">管理社区信息</p>
                        <button class="btn btn-primary" data-page="community-manage">
                            <i class="ri-settings-line"></i> 管理社区
                        </button>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title"><i class="ri-user-settings-line"></i> 用户管理</h3>
                    </div>
                    <div class="card-body">
                        <p style="margin-bottom: 16px;">管理用户信息和角色</p>
                        <button class="btn btn-primary" data-page="user-manage">
                            <i class="ri-settings-line"></i> 管理用户
                        </button>
                    </div>
                </div>
            </div>
        `;

        this.pageContent.querySelectorAll('[data-page]').forEach(btn => {
            btn.addEventListener('click', () => {
                showToast('功能开发中', 'info');
            });
        });
    }

    showModal(options) {
        const { title, content, size = 'default', onClose } = options;

        const sizeClass = size === 'large' ? 'modal-lg' : size === 'xlarge' ? 'modal-xl' : '';

        const modalHtml = `
            <div class="modal-overlay active" id="modal-overlay">
                <div class="modal ${sizeClass}">
                    <div class="modal-header">
                        <h3 class="modal-title">${title}</h3>
                        <button class="modal-close" id="modal-close"><i class="ri-close-line"></i></button>
                    </div>
                    <div class="modal-body" id="modal-body">
                        ${content}
                    </div>
                </div>
            </div>
        `;

        document.getElementById('modal-container').innerHTML = modalHtml;

        const overlay = document.getElementById('modal-overlay');
        const closeBtn = document.getElementById('modal-close');

        const closeModal = () => {
            overlay.classList.remove('active');
            setTimeout(() => {
                document.getElementById('modal-container').innerHTML = '';
                if (onClose) onClose();
            }, 300);
        };

        closeBtn.addEventListener('click', closeModal);
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                closeModal();
            }
        });

        return {
            close: closeModal,
            body: document.getElementById('modal-body')
        };
    }

    showConfirmModal(title, message, onConfirm) {
        const modal = this.showModal({
            title,
            content: `
                <p style="margin-bottom: 24px; line-height: 1.6;">${message.replace(/\n/g, '<br>')}</p>
                <div style="display: flex; justify-content: flex-end; gap: 12px;">
                    <button class="btn btn-secondary" id="confirm-cancel">取消</button>
                    <button class="btn btn-primary" id="confirm-ok">确认</button>
                </div>
            `
        });

        document.getElementById('confirm-cancel').addEventListener('click', () => {
            modal.close();
        });

        document.getElementById('confirm-ok').addEventListener('click', async () => {
            await onConfirm();
            modal.close();
        });
    }

    async showLoginModal() {
        const modal = this.showModal({
            title: '登录',
            content: `
                <form id="login-form">
                    <div class="form-group">
                        <label class="form-label">用户名</label>
                        <input type="text" class="form-control" id="login-username" placeholder="请输入用户名" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label">密码</label>
                        <input type="password" class="form-control" id="login-password" placeholder="请输入密码" required>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            登录
                        </button>
                    </div>
                    <p style="text-align: center; margin-top: 16px; color: var(--text-muted);">
                        还没有账号？<a href="#" id="go-register" style="color: var(--primary-color);">立即注册</a>
                    </p>
                </form>
            `
        });

        document.getElementById('go-register').addEventListener('click', (e) => {
            e.preventDefault();
            modal.close();
            this.showRegisterModal();
        });

        document.getElementById('login-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('login-username').value;
            const password = document.getElementById('login-password').value;

            try {
                await auth.login(username, password);
                showToast('登录成功', 'success');
                modal.close();
                this.renderHeaderRight();
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showRegisterModal() {
        try {
            const communitiesData = await api.getCommunities();
            const communities = communitiesData.communities || [];

            const modal = this.showModal({
                title: '注册',
                content: `
                    <form id="register-form">
                        <div class="form-group">
                            <label class="form-label">用户名 *</label>
                            <input type="text" class="form-control" id="reg-username" placeholder="请输入用户名" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">姓名 *</label>
                            <input type="text" class="form-control" id="reg-name" placeholder="请输入真实姓名" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">手机号 *</label>
                            <input type="text" class="form-control" id="reg-phone" placeholder="请输入手机号" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">所属社区</label>
                            <select class="form-control" id="reg-community">
                                <option value="">请选择社区</option>
                                ${communities.map(c => `<option value="${c.id}">${c.name}</option>`).join('')}
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">密码 *</label>
                            <input type="password" class="form-control" id="reg-password" placeholder="请输入密码" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">确认密码 *</label>
                            <input type="password" class="form-control" id="reg-confirm-password" placeholder="请再次输入密码" required>
                        </div>
                        <div class="form-group" style="margin-bottom: 0;">
                            <button type="submit" class="btn btn-primary" style="width: 100%;">
                                注册
                            </button>
                        </div>
                        <p style="text-align: center; margin-top: 16px; color: var(--text-muted);">
                            已有账号？<a href="#" id="go-login" style="color: var(--primary-color);">立即登录</a>
                        </p>
                    </form>
                `
            });

            document.getElementById('go-login').addEventListener('click', (e) => {
                e.preventDefault();
                modal.close();
                this.showLoginModal();
            });

            document.getElementById('register-form').addEventListener('submit', async (e) => {
                e.preventDefault();
                const username = document.getElementById('reg-username').value;
                const name = document.getElementById('reg-name').value;
                const phone = document.getElementById('reg-phone').value;
                const communityId = document.getElementById('reg-community').value;
                const password = document.getElementById('reg-password').value;
                const confirmPassword = document.getElementById('reg-confirm-password').value;

                if (password !== confirmPassword) {
                    showToast('两次输入的密码不一致', 'error');
                    return;
                }

                try {
                    const userData = {
                        username,
                        name,
                        phone,
                        password
                    };
                    if (communityId) {
                        userData.community_id = parseInt(communityId);
                    }

                    await auth.register(userData);
                    showToast('注册成功，请登录', 'success');
                    modal.close();
                    this.showLoginModal();
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });

        } catch (error) {
            showToast('加载注册页面失败', 'error');
        }
    }

    async showPublishItemModal() {
        const modal = this.showModal({
            title: '发布闲置物品',
            size: 'large',
            content: `
                <form id="publish-item-form">
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">物品标题 *</label>
                            <input type="text" class="form-control" id="item-title" placeholder="请输入物品标题" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">价格</label>
                            <input type="number" class="form-control" id="item-price" placeholder="请输入价格（选填）" min="0" step="0.01">
                        </div>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">交易类型</label>
                            <select class="form-control" id="item-type">
                                <option value="sell">仅售卖</option>
                                <option value="exchange">仅互换</option>
                                <option value="both">可售可换</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">分类</label>
                            <select class="form-control" id="item-category">
                                <option value="">请选择分类</option>
                                <option value="电子数码">电子数码</option>
                                <option value="家居用品">家居用品</option>
                                <option value="图书文具">图书文具</option>
                                <option value="服饰鞋包">服饰鞋包</option>
                                <option value="母婴用品">母婴用品</option>
                                <option value="运动户外">运动户外</option>
                                <option value="其他">其他</option>
                            </select>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">新旧程度</label>
                        <select class="form-control" id="item-condition">
                            <option value="">请选择</option>
                            <option value="全新">全新</option>
                            <option value="几乎全新">几乎全新</option>
                            <option value="轻微使用">轻微使用</option>
                            <option value="明显使用">明显使用</option>
                            <option value="功能完好">功能完好</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">物品描述</label>
                        <textarea class="form-control" id="item-description" placeholder="请输入物品详细描述" rows="4"></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-add-line"></i> 发布物品
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('publish-item-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const itemData = {
                title: document.getElementById('item-title').value,
                description: document.getElementById('item-description').value,
                price: document.getElementById('item-price').value ? parseFloat(document.getElementById('item-price').value) : null,
                item_type: document.getElementById('item-type').value,
                category: document.getElementById('item-category').value || null,
                condition: document.getElementById('item-condition').value || null
            };

            try {
                await api.createItem(itemData);
                showToast('发布成功', 'success');
                modal.close();
                this.navigate('my-items');
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showEditItemModal(item) {
        const modal = this.showModal({
            title: '编辑物品',
            size: 'large',
            content: `
                <form id="edit-item-form">
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">物品标题 *</label>
                            <input type="text" class="form-control" id="item-title" value="${item.title}" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">价格</label>
                            <input type="number" class="form-control" id="item-price" value="${item.price || ''}" placeholder="请输入价格（选填）" min="0" step="0.01">
                        </div>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">交易类型</label>
                            <select class="form-control" id="item-type">
                                <option value="sell" ${item.item_type === 'sell' ? 'selected' : ''}>仅售卖</option>
                                <option value="exchange" ${item.item_type === 'exchange' ? 'selected' : ''}>仅互换</option>
                                <option value="both" ${item.item_type === 'both' ? 'selected' : ''}>可售可换</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">状态</label>
                            <select class="form-control" id="item-status">
                                <option value="available" ${item.status === 'available' ? 'selected' : ''}>可用</option>
                                <option value="sold" ${item.status === 'sold' ? 'selected' : ''}>已售出</option>
                                <option value="exchanged" ${item.status === 'exchanged' ? 'selected' : ''}>已互换</option>
                            </select>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">物品描述</label>
                        <textarea class="form-control" id="item-description" rows="4">${item.description || ''}</textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-save-line"></i> 保存修改
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('edit-item-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const itemData = {
                title: document.getElementById('item-title').value,
                description: document.getElementById('item-description').value,
                price: document.getElementById('item-price').value ? parseFloat(document.getElementById('item-price').value) : null,
                item_type: document.getElementById('item-type').value,
                status: document.getElementById('item-status').value
            };

            try {
                await api.updateItem(item.id, itemData);
                showToast('修改成功', 'success');
                modal.close();
                this.renderItemDetailPage(item.id);
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showExchangeModal(targetItem) {
        try {
            const myItemsData = await api.getMyItems();
            const myItems = myItemsData.items || [];
            const availableItems = myItems.filter(item => item.status === 'available' && item.item_type !== 'sell');

            if (availableItems.length === 0) {
                showToast('您没有可用于互换的物品，请先发布可互换的物品', 'warning');
                return;
            }

            const modal = this.showModal({
                title: '发起互换',
                content: `
                    <form id="exchange-form">
                        <div class="form-group">
                            <label class="form-label">目标物品</label>
                            <div style="padding: 12px; background: var(--bg-color); border-radius: var(--radius);">
                                <h4 style="margin-bottom: 4px;">${targetItem.title}</h4>
                                <p style="color: var(--text-muted); font-size: 14px;">发布者: ${targetItem.owner_name}</p>
                            </div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">选择您的物品 *</label>
                            <select class="form-control" id="exchange-from-item" required>
                                <option value="">请选择您要互换的物品</option>
                                ${availableItems.map(item => `<option value="${item.id}">${item.title}${item.price ? ' (¥' + item.price + ')' : ''}</option>`).join('')}
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">留言（选填）</label>
                            <textarea class="form-control" id="exchange-message" placeholder="可以给对方留个言" rows="3"></textarea>
                        </div>
                        <div class="form-group" style="margin-bottom: 0;">
                            <button type="submit" class="btn btn-success" style="width: 100%;">
                                <i class="ri-exchange-line"></i> 发起互换请求
                            </button>
                        </div>
                    </form>
                `
            });

            document.getElementById('exchange-form').addEventListener('submit', async (e) => {
                e.preventDefault();
                const fromItemId = parseInt(document.getElementById('exchange-from-item').value);
                const message = document.getElementById('exchange-message').value;

                try {
                    await api.createExchangeRequest(targetItem.id, fromItemId, message);
                    showToast('互换请求已发送', 'success');
                    modal.close();
                    this.navigate('exchange-requests');
                } catch (error) {
                    showToast(error.message, 'error');
                }
            });

        } catch (error) {
            showToast(error.message, 'error');
        }
    }

    async showPublishHelpModal() {
        const modal = this.showModal({
            title: '发布求助',
            size: 'large',
            content: `
                <form id="publish-help-form">
                    <div class="form-group">
                        <label class="form-label">求助标题 *</label>
                        <input type="text" class="form-control" id="help-title" placeholder="请简要描述您的需求" required>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">分类</label>
                            <select class="form-control" id="help-category">
                                <option value="">请选择分类</option>
                                <option value="代购跑腿">代购跑腿</option>
                                <option value="搬运重物">搬运重物</option>
                                <option value="临时照顾">临时照顾</option>
                                <option value="技能帮忙">技能帮忙</option>
                                <option value="其他">其他</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label">联系电话</label>
                            <input type="text" class="form-control" id="help-phone" placeholder="请输入联系电话">
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">地点</label>
                        <input type="text" class="form-control" id="help-location" placeholder="请输入地点（选填）">
                    </div>
                    <div class="form-group">
                        <label class="form-label">详细描述 *</label>
                        <textarea class="form-control" id="help-description" placeholder="请详细描述您的需求" rows="4" required></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-add-line"></i> 发布求助
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('publish-help-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const helpData = {
                title: document.getElementById('help-title').value,
                description: document.getElementById('help-description').value,
                category: document.getElementById('help-category').value || null,
                contact_phone: document.getElementById('help-phone').value || null,
                location: document.getElementById('help-location').value || null
            };

            try {
                await api.createHelpRequest(helpData);
                showToast('发布成功', 'success');
                modal.close();
                this.navigate('my-helps');
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showEditHelpModal(help) {
        const modal = this.showModal({
            title: '编辑求助',
            size: 'large',
            content: `
                <form id="edit-help-form">
                    <div class="form-group">
                        <label class="form-label">求助标题 *</label>
                        <input type="text" class="form-control" id="help-title" value="${help.title}" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label">状态</label>
                        <select class="form-control" id="help-status">
                            <option value="open" ${help.status === 'open' ? 'selected' : ''}>待帮扶</option>
                            <option value="in_progress" ${help.status === 'in_progress' ? 'selected' : ''}>帮扶中</option>
                            <option value="completed" ${help.status === 'completed' ? 'selected' : ''}>已完成</option>
                            <option value="closed" ${help.status === 'closed' ? 'selected' : ''}>已关闭</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">详细描述 *</label>
                        <textarea class="form-control" id="help-description" rows="4" required>${help.description || ''}</textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-save-line"></i> 保存修改
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('edit-help-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const helpData = {
                title: document.getElementById('help-title').value,
                description: document.getElementById('help-description').value,
                status: document.getElementById('help-status').value
            };

            try {
                await api.updateHelpRequest(help.id, helpData);
                showToast('修改成功', 'success');
                modal.close();
                this.renderHelpDetailPage(help.id);
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showRespondHelpModal(helpId) {
        const modal = this.showModal({
            title: '我来帮扶',
            content: `
                <form id="respond-help-form">
                    <div class="form-group">
                        <label class="form-label">联系电话</label>
                        <input type="text" class="form-control" id="respond-phone" placeholder="请输入您的联系电话">
                    </div>
                    <div class="form-group">
                        <label class="form-label">留言（选填）</label>
                        <textarea class="form-control" id="respond-message" placeholder="可以给求助者留个言" rows="3"></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-hand-heart-line"></i> 提交帮扶响应
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('respond-help-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const message = document.getElementById('respond-message').value;
            const phone = document.getElementById('respond-phone').value;

            try {
                await api.respondToHelp(helpId, message, phone);
                showToast('帮扶响应已发送', 'success');
                modal.close();
                this.renderHelpDetailPage(helpId);
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showPublishNotificationModal() {
        const modal = this.showModal({
            title: '发布通知',
            size: 'large',
            content: `
                <form id="publish-notification-form">
                    <div class="form-group">
                        <label class="form-label">通知标题 *</label>
                        <input type="text" class="form-control" id="notif-title" placeholder="请输入通知标题" required>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">分类</label>
                            <select class="form-control" id="notif-category">
                                <option value="general">一般通知</option>
                                <option value="important">重要通知</option>
                                <option value="emergency">紧急通知</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label class="form-label" style="display: flex; align-items: center; gap: 8px;">
                                <input type="checkbox" id="notif-pinned">
                                置顶通知
                            </label>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">通知内容 *</label>
                        <textarea class="form-control" id="notif-content" placeholder="请输入通知内容" rows="6" required></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-add-line"></i> 发布通知
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('publish-notification-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const notifData = {
                title: document.getElementById('notif-title').value,
                content: document.getElementById('notif-content').value,
                category: document.getElementById('notif-category').value,
                is_pinned: document.getElementById('notif-pinned').checked
            };

            try {
                await api.createNotification(notifData);
                showToast('发布成功', 'success');
                modal.close();
                this.navigate('notifications');
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showPublishActivityModal() {
        const modal = this.showModal({
            title: '发布活动',
            size: 'large',
            content: `
                <form id="publish-activity-form">
                    <div class="form-group">
                        <label class="form-label">活动标题 *</label>
                        <input type="text" class="form-control" id="activity-title" placeholder="请输入活动标题" required>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">开始时间 *</label>
                            <input type="datetime-local" class="form-control" id="activity-start" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">结束时间 *</label>
                            <input type="datetime-local" class="form-control" id="activity-end" required>
                        </div>
                    </div>
                    <div class="grid grid-2">
                        <div class="form-group">
                            <label class="form-label">活动地点 *</label>
                            <input type="text" class="form-control" id="activity-location" placeholder="请输入活动地点" required>
                        </div>
                        <div class="form-group">
                            <label class="form-label">最大参与人数</label>
                            <input type="number" class="form-control" id="activity-max" placeholder="0表示不限制" min="0" value="0">
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="form-label">分类</label>
                        <select class="form-control" id="activity-category">
                            <option value="">请选择分类</option>
                            <option value="文体活动">文体活动</option>
                            <option value="志愿服务">志愿服务</option>
                            <option value="教育培训">教育培训</option>
                            <option value="亲子活动">亲子活动</option>
                            <option value="其他">其他</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label class="form-label">活动描述 *</label>
                        <textarea class="form-control" id="activity-description" placeholder="请输入活动详细描述" rows="4" required></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-add-line"></i> 发布活动
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('publish-activity-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const activityData = {
                title: document.getElementById('activity-title').value,
                description: document.getElementById('activity-description').value,
                location: document.getElementById('activity-location').value,
                start_time: document.getElementById('activity-start').value,
                end_time: document.getElementById('activity-end').value,
                max_participants: parseInt(document.getElementById('activity-max').value) || 0,
                category: document.getElementById('activity-category').value || null,
                status: 'published'
            };

            try {
                await api.createActivity(activityData);
                showToast('发布成功', 'success');
                modal.close();
                this.navigate('activities');
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showEditActivityModal(activity) {
        const modal = this.showModal({
            title: '编辑活动',
            size: 'large',
            content: `
                <form id="edit-activity-form">
                    <div class="form-group">
                        <label class="form-label">活动标题 *</label>
                        <input type="text" class="form-control" id="activity-title" value="${activity.title}" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label">活动描述 *</label>
                        <textarea class="form-control" id="activity-description" rows="4" required>${activity.description || ''}</textarea>
                    </div>
                    <div class="form-group">
                        <label class="form-label">状态</label>
                        <select class="form-control" id="activity-status">
                            <option value="draft" ${activity.status === 'draft' ? 'selected' : ''}>草稿</option>
                            <option value="published" ${activity.status === 'published' ? 'selected' : ''}>报名中</option>
                            <option value="in_progress" ${activity.status === 'in_progress' ? 'selected' : ''}>进行中</option>
                            <option value="completed" ${activity.status === 'completed' ? 'selected' : ''}>已结束</option>
                            <option value="cancelled" ${activity.status === 'cancelled' ? 'selected' : ''}>已取消</option>
                        </select>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-save-line"></i> 保存修改
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('edit-activity-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const activityData = {
                title: document.getElementById('activity-title').value,
                description: document.getElementById('activity-description').value,
                status: document.getElementById('activity-status').value
            };

            try {
                await api.updateActivity(activity.id, activityData);
                showToast('修改成功', 'success');
                modal.close();
                this.renderActivityDetailPage(activity.id);
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    async showRegisterActivityModal(activityId) {
        const modal = this.showModal({
            title: '活动报名',
            content: `
                <form id="register-activity-form">
                    <div class="form-group">
                        <label class="form-label">备注（选填）</label>
                        <textarea class="form-control" id="register-note" placeholder="可以留下备注信息" rows="3"></textarea>
                    </div>
                    <div class="form-group" style="margin-bottom: 0;">
                        <button type="submit" class="btn btn-primary" style="width: 100%;">
                            <i class="ri-check-line"></i> 确认报名
                        </button>
                    </div>
                </form>
            `
        });

        document.getElementById('register-activity-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const note = document.getElementById('register-note').value;

            try {
                await api.registerActivity(activityId, note);
                showToast('报名成功', 'success');
                modal.close();
                this.renderActivityDetailPage(activityId);
            } catch (error) {
                showToast(error.message, 'error');
            }
        });
    }

    formatDate(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit'
        });
    }

    formatDateTime(dateString) {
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

    renderEmptyState(message) {
        return `
            <div class="empty-state">
                <i class="ri-inbox-line"></i>
                <h3>暂无数据</h3>
                <p>${message}</p>
            </div>
        `;
    }
}