import React, { useState, useEffect } from 'react';
import CustomerForm from './CustomerForm';
import FollowupForm from './FollowupForm';

const STATUS_MAP = {
  potential: { label: '潜在', class: 'status-potential' },
  following: { label: '跟进中', class: 'status-following' },
  closed: { label: '成交', class: 'status-closed' },
  lost: { label: '流失', class: 'status-lost' },
};

function CustomerDetail({
  customer,
  currentUser,
  onBack,
  onEdit,
  onDelete,
  onAddFollowup,
  onUpdateStatus,
  onCloseDeal,
  loadCustomers,
  onCustomerSelect,
}) {
  const [followupRecords, setFollowupRecords] = useState([]);
  const [showEditForm, setShowEditForm] = useState(false);
  const [showFollowupForm, setShowFollowupForm] = useState(false);
  const [activeTab, setActiveTab] = useState('info');
  const [showCloseDealModal, setShowCloseDealModal] = useState(false);
  const [dealAmount, setDealAmount] = useState('');

  const isAdmin = currentUser.role === 'admin';

  useEffect(() => {
    if (!isAdmin) {
      loadFollowupRecords();
    }
  }, [customer, isAdmin]);

  const loadFollowupRecords = async () => {
    try {
      const records = await window.electronAPI.getFollowupRecords(customer.id);
      setFollowupRecords(records);
    } catch (error) {
      console.error('加载跟进记录失败:', error);
    }
  };

  const handleEditSuccess = () => {
    setShowEditForm(false);
    loadCustomers();
    window.electronAPI.getCustomers().then(customers => {
      const updatedCustomer = customers.find(c => c.id === customer.id);
      if (updatedCustomer) {
        onCustomerSelect(updatedCustomer);
      }
    });
  };

  const handleFollowupSuccess = () => {
    setShowFollowupForm(false);
    loadFollowupRecords();
    window.electronAPI.getCustomers().then(customers => {
      const updatedCustomer = customers.find(c => c.id === customer.id);
      if (updatedCustomer) {
        onCustomerSelect(updatedCustomer);
      }
    });
  };

  const statusInfo = STATUS_MAP[customer.status];

  const handleStatusChange = (newStatus) => {
    if (newStatus === 'closed') {
      setDealAmount(customer.dealAmount ? customer.dealAmount.toString() : '');
      setShowCloseDealModal(true);
    } else {
      onUpdateStatus(customer, newStatus);
    }
  };

  const handleOpenCloseDealModal = () => {
    setDealAmount(customer.dealAmount ? customer.dealAmount.toString() : '');
    setShowCloseDealModal(true);
  };

  const handleConfirmCloseDeal = () => {
    const amount = parseFloat(dealAmount);
    if (isNaN(amount) || amount < 0) {
      alert('请输入有效的金额');
      return;
    }
    
    onUpdateStatus(customer, 'closed', amount);
    setShowCloseDealModal(false);
  };

  return (
    <div>
      <div className="page-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <button className="btn btn-secondary" onClick={onBack}>
            ← 返回列表
          </button>
          <h1>{customer.name}</h1>
          <span className={`status-badge ${statusInfo.class}`}>
            {statusInfo.label}
          </span>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn btn-secondary" onClick={() => setShowEditForm(true)}>
            编辑
          </button>
          {!isAdmin && (
            <button className="btn btn-success" onClick={() => setShowFollowupForm(true)}>
              添加跟进记录
            </button>
          )}
          {customer.status !== 'closed' && (
            <button className="btn btn-success" onClick={handleOpenCloseDealModal}>
              标记成交
            </button>
          )}
          <button className="btn btn-danger" onClick={onDelete}>
            删除
          </button>
        </div>
      </div>

      {!isAdmin ? (
        <div className="tabs">
          <div
            className={`tab-item ${activeTab === 'info' ? 'active' : ''}`}
            onClick={() => setActiveTab('info')}
          >
            基本信息
          </div>
          <div
            className={`tab-item ${activeTab === 'followup' ? 'active' : ''}`}
            onClick={() => setActiveTab('followup')}
          >
            跟进记录 ({followupRecords.length})
          </div>
        </div>
      ) : null}

      {(activeTab === 'info' || isAdmin) && (
        <div className="customer-detail">
          <div className="customer-info">
            <h3>基本信息</h3>
            <div className="info-row">
              <span className="info-label">客户名称</span>
              <span className="info-value">{customer.name}</span>
            </div>
            <div className="info-row">
              <span className="info-label">联系人</span>
              <span className="info-value">{customer.contactPerson || '-'}</span>
            </div>
            <div className="info-row">
              <span className="info-label">电话</span>
              <span className="info-value">{customer.phone || '-'}</span>
            </div>
            <div className="info-row">
              <span className="info-label">邮箱</span>
              <span className="info-value">{customer.email || '-'}</span>
            </div>
            <div className="info-row">
              <span className="info-label">地址</span>
              <span className="info-value">{customer.address || '-'}</span>
            </div>
          </div>

          <div className="customer-info">
            <h3>销售信息</h3>
            <div className="info-row">
              <span className="info-label">客户分类</span>
              <span className="info-value">{customer.category || '-'}</span>
            </div>
            <div className="info-row">
              <span className="info-label">客户状态</span>
              <span className="info-value">
                <select
                  value={customer.status}
                  onChange={(e) => handleStatusChange(e.target.value)}
                  style={{ padding: '0.5rem', borderRadius: '4px', border: '1px solid #ddd' }}
                >
                  <option value="potential">潜在</option>
                  <option value="following">跟进中</option>
                  <option value="closed">成交</option>
                  <option value="lost">流失</option>
                </select>
              </span>
            </div>
            <div className="info-row">
              <span className="info-label">成交金额</span>
              <span className="info-value">
                {customer.dealAmount ? `¥${customer.dealAmount.toLocaleString()}` : '-'}
              </span>
            </div>
            <div className="info-row">
              <span className="info-label">成交日期</span>
              <span className="info-value">
                {customer.dealDate ? new Date(customer.dealDate).toLocaleDateString('zh-CN') : '-'}
              </span>
            </div>
            {!isAdmin && (
              <div className="info-row">
                <span className="info-label">下次跟进</span>
                <span className="info-value">
                  {customer.nextFollowupTime 
                    ? new Date(customer.nextFollowupTime).toLocaleString('zh-CN')
                    : '-'
                  }
                </span>
              </div>
            )}
          </div>

          {customer.description && (
            <div className="customer-info" style={{ gridColumn: '1 / -1' }}>
              <h3>备注</h3>
              <p style={{ color: '#333', lineHeight: '1.6' }}>{customer.description}</p>
            </div>
          )}
        </div>
      )}

      {activeTab === 'followup' && !isAdmin && (
        <div className="card">
          <div className="page-header" style={{ margin: '0 0 1rem 0', padding: '0' }}>
            <h3 style={{ margin: '0' }}>跟进记录</h3>
            <button className="btn btn-primary" onClick={() => setShowFollowupForm(true)}>
              + 添加跟进
            </button>
          </div>

          {followupRecords.length === 0 ? (
            <div className="empty-state">
              <p>暂无跟进记录</p>
            </div>
          ) : (
            <div className="followup-list">
              {followupRecords.map((record) => (
                <div key={record.id} className="followup-item">
                  <div className="followup-header">
                    <span style={{ fontWeight: '500' }}>
                      跟进方式：{record.followupMethod || '未指定'}
                    </span>
                    <span className="followup-time">
                      {new Date(record.createdAt).toLocaleString('zh-CN')}
                    </span>
                  </div>
                  <div className="followup-content">{record.content}</div>
                  {record.nextFollowupTime && (
                    <div className="followup-reminder">
                      下次跟进：{new Date(record.nextFollowupTime).toLocaleString('zh-CN')}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {showEditForm && (
        <CustomerForm
          customer={customer}
          currentUser={currentUser}
          isAdmin={isAdmin}
          users={[]}
          onClose={() => setShowEditForm(false)}
          onSuccess={handleEditSuccess}
        />
      )}

      {showFollowupForm && (
        <FollowupForm
          customer={customer}
          currentUser={currentUser}
          onClose={() => setShowFollowupForm(false)}
          onSuccess={handleFollowupSuccess}
        />
      )}

      {showCloseDealModal && (
        <div className="modal-overlay" onClick={(e) => {
          if (e.target === e.currentTarget) setShowCloseDealModal(false);
        }}>
          <div className="modal">
            <div className="modal-header">
              <h2>标记成交 - {customer.name}</h2>
              <button className="modal-close" onClick={() => setShowCloseDealModal(false)}>&times;</button>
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
                onClick={() => setShowCloseDealModal(false)}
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

export default CustomerDetail;
