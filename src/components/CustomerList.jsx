import React, { useState, useEffect } from 'react';
import CustomerDetail from './CustomerDetail';
import CustomerForm from './CustomerForm';
import FollowupForm from './FollowupForm';

const STATUS_MAP = {
  potential: { label: '潜在', class: 'status-potential' },
  following: { label: '跟进中', class: 'status-following' },
  closed: { label: '成交', class: 'status-closed' },
  lost: { label: '流失', class: 'status-lost' },
};

function CustomerList({ currentUser, selectedCustomer, onCustomerSelect, onBackToList }) {
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState(null);
  const [showFollowupForm, setShowFollowupForm] = useState(false);
  const [followupCustomer, setFollowupCustomer] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');
  const [users, setUsers] = useState([]);
  const [showCloseDealModal, setShowCloseDealModal] = useState(false);
  const [closeDealCustomer, setCloseDealCustomer] = useState(null);
  const [dealAmount, setDealAmount] = useState('');

  const isAdmin = currentUser.role === 'admin';

  useEffect(() => {
    loadCustomers();
    if (isAdmin) {
      loadUsers();
    }
  }, [currentUser]);

  const loadCustomers = async () => {
    try {
      setLoading(true);
      const data = await window.electronAPI.getCustomers(
        isAdmin ? null : currentUser.id
      );
      setCustomers(data);
    } catch (error) {
      console.error('加载客户失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadUsers = async () => {
    try {
      const data = await window.electronAPI.getUsers();
      setUsers(data);
    } catch (error) {
      console.error('加载用户失败:', error);
    }
  };

  const getSalesName = (salesId) => {
    const user = users.find(u => u.id === salesId);
    return user ? user.name : '未知';
  };

  const handleAddCustomer = () => {
    setEditingCustomer(null);
    setShowForm(true);
  };

  const handleEditCustomer = (customer) => {
    setEditingCustomer(customer);
    setShowForm(true);
  };

  const handleDeleteCustomer = async (id) => {
    if (confirm('确定要删除此客户吗？')) {
      try {
        await window.electronAPI.deleteCustomer(id);
        loadCustomers();
        if (selectedCustomer && selectedCustomer.id === id) {
          onBackToList();
        }
      } catch (error) {
        console.error('删除客户失败:', error);
      }
    }
  };

  const handleFormSuccess = () => {
    setShowForm(false);
    setEditingCustomer(null);
    loadCustomers();
  };

  const handleAddFollowup = (customer) => {
    setFollowupCustomer(customer);
    setShowFollowupForm(true);
  };

  const handleFollowupSuccess = () => {
    setShowFollowupForm(false);
    setFollowupCustomer(null);
  };

  const handleUpdateStatus = async (customer, newStatus, dealAmount = null) => {
    const updates = { status: newStatus };
    if (newStatus === 'closed' && dealAmount !== null) {
      updates.dealAmount = dealAmount;
      updates.dealDate = new Date().toISOString();
    }
    try {
      await window.electronAPI.updateCustomer(customer.id, updates);
      loadCustomers();
      if (selectedCustomer && selectedCustomer.id === customer.id) {
        onCustomerSelect({ ...customer, ...updates });
      }
    } catch (error) {
      console.error('更新状态失败:', error);
    }
  };

  const handleOpenCloseDealModal = (customer) => {
    setCloseDealCustomer(customer);
    setDealAmount(customer.dealAmount ? customer.dealAmount.toString() : '');
    setShowCloseDealModal(true);
  };

  const handleConfirmCloseDeal = async () => {
    if (!closeDealCustomer) return;
    
    const amount = parseFloat(dealAmount);
    if (isNaN(amount) || amount < 0) {
      alert('请输入有效的金额');
      return;
    }

    await handleUpdateStatus(closeDealCustomer, 'closed', amount);
    setShowCloseDealModal(false);
    setCloseDealCustomer(null);
  };

  const filteredCustomers = statusFilter
    ? customers.filter(c => c.status === statusFilter)
    : customers;

  const getReminderStatus = (customer) => {
    if (!customer.nextFollowupTime) return null;
    const now = new Date();
    const reminderTime = new Date(customer.nextFollowupTime);
    const diffHours = (reminderTime - now) / (1000 * 60 * 60);

    if (diffHours < 0) return 'overdue';
    if (diffHours <= 24) return 'active';
    if (diffHours <= 72) return 'upcoming';
    return null;
  };

  if (selectedCustomer) {
    return (
      <CustomerDetail
        customer={selectedCustomer}
        currentUser={currentUser}
        onBack={onBackToList}
        onEdit={() => handleEditCustomer(selectedCustomer)}
        onDelete={() => handleDeleteCustomer(selectedCustomer.id)}
        onAddFollowup={() => handleAddFollowup(selectedCustomer)}
        onUpdateStatus={handleUpdateStatus}
        onCloseDeal={() => handleOpenCloseDealModal(selectedCustomer)}
        loadCustomers={loadCustomers}
        onCustomerSelect={onCustomerSelect}
      />
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>客户管理</h1>
        <button className="btn btn-primary" onClick={handleAddCustomer}>
          + 新增客户
        </button>
      </div>

      <div className="filter-section">
        <div className="filter-item">
          <label>状态筛选：</label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">全部</option>
            <option value="potential">潜在</option>
            <option value="following">跟进中</option>
            <option value="closed">成交</option>
            <option value="lost">流失</option>
          </select>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card potential">
          <h3>潜在客户</h3>
          <div className="value">{customers.filter(c => c.status === 'potential').length}</div>
        </div>
        <div className="stat-card following">
          <h3>跟进中</h3>
          <div className="value">{customers.filter(c => c.status === 'following').length}</div>
        </div>
        <div className="stat-card closed">
          <h3>已成交</h3>
          <div className="value">{customers.filter(c => c.status === 'closed').length}</div>
        </div>
        <div className="stat-card lost">
          <h3>已流失</h3>
          <div className="value">{customers.filter(c => c.status === 'lost').length}</div>
        </div>
      </div>

      {loading ? (
        <div className="loading">加载中...</div>
      ) : filteredCustomers.length === 0 ? (
        <div className="empty-state">
          <p>暂无客户数据</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>客户名称</th>
                <th>联系人</th>
                <th>电话</th>
                <th>分类</th>
                <th>状态</th>
                {isAdmin && <th>所属销售员</th>}
                <th>成交金额</th>
                {!isAdmin && <th>下次跟进</th>}
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.map((customer) => {
                const statusInfo = STATUS_MAP[customer.status];
                const reminderStatus = !isAdmin ? getReminderStatus(customer) : null;
                return (
                  <tr key={customer.id}>
                    <td onClick={() => onCustomerSelect(customer)} style={{ cursor: 'pointer', color: '#3498db' }}>
                      {customer.name}
                    </td>
                    <td>{customer.contactPerson || '-'}</td>
                    <td>{customer.phone || '-'}</td>
                    <td>{customer.category || '-'}</td>
                    <td>
                      <span className={`status-badge ${statusInfo.class}`}>
                        {statusInfo.label}
                      </span>
                    </td>
                    {isAdmin && <td>{getSalesName(customer.salesId)}</td>}
                    <td>{customer.dealAmount ? `¥${customer.dealAmount.toLocaleString()}` : '-'}</td>
                    {!isAdmin && (
                      <td>
                        {customer.nextFollowupTime ? (
                          <div className={`followup-reminder ${reminderStatus ? `reminder-${reminderStatus}` : ''}`}>
                            {new Date(customer.nextFollowupTime).toLocaleString('zh-CN')}
                          </div>
                        ) : (
                          '-'
                        )}
                      </td>
                    )}
                    <td>
                      <div className="action-buttons">
                        <button
                          className="btn btn-secondary btn-sm"
                          onClick={() => onCustomerSelect(customer)}
                        >
                          详情
                        </button>
                        <button
                          className="btn btn-secondary btn-sm"
                          onClick={() => handleEditCustomer(customer)}
                        >
                          编辑
                        </button>
                        {!isAdmin && (
                          <button
                            className="btn btn-success btn-sm"
                            onClick={() => handleAddFollowup(customer)}
                          >
                            跟进
                          </button>
                        )}
                        {customer.status !== 'closed' && (
                          <button
                            className="btn btn-success btn-sm"
                            onClick={() => handleOpenCloseDealModal(customer)}
                          >
                            成交
                          </button>
                        )}
                        <button
                          className="btn btn-danger btn-sm"
                          onClick={() => handleDeleteCustomer(customer.id)}
                        >
                          删除
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {showForm && (
        <CustomerForm
          customer={editingCustomer}
          currentUser={currentUser}
          isAdmin={isAdmin}
          users={users}
          onClose={() => {
            setShowForm(false);
            setEditingCustomer(null);
          }}
          onSuccess={handleFormSuccess}
        />
      )}

      {showFollowupForm && followupCustomer && (
        <FollowupForm
          customer={followupCustomer}
          currentUser={currentUser}
          onClose={() => {
            setShowFollowupForm(false);
            setFollowupCustomer(null);
          }}
          onSuccess={handleFollowupSuccess}
        />
      )}

      {showCloseDealModal && closeDealCustomer && (
        <div className="modal-overlay" onClick={(e) => {
          if (e.target === e.currentTarget) {
            setShowCloseDealModal(false);
            setCloseDealCustomer(null);
          }
        }}>
          <div className="modal">
            <div className="modal-header">
              <h2>标记成交 - {closeDealCustomer.name}</h2>
              <button 
                className="modal-close" 
                onClick={() => {
                  setShowCloseDealModal(false);
                  setCloseDealCustomer(null);
                }}
              >
                &times;
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>成交金额 (元) *</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={dealAmount}
                  onChange={(e) => setDealAmount(e.target.value)}
                  placeholder="请输入成交金额"
                  required
                />
              </div>
              <p style={{ color: '#666', fontSize: '0.875rem', marginTop: '0.5rem' }}>
                标记为成交后，该客户状态将更新为"成交"，并记录成交金额和日期。
              </p>
            </div>
            <div className="modal-footer">
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  setShowCloseDealModal(false);
                  setCloseDealCustomer(null);
                }}
              >
                取消
              </button>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleConfirmCloseDeal}
              >
                确认成交
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default CustomerList;
