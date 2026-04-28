import React, { useState, useEffect } from 'react';

function CustomerForm({ customer, currentUser, isAdmin, users, onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    name: '',
    contactPerson: '',
    phone: '',
    email: '',
    address: '',
    category: '',
    status: 'potential',
    salesId: currentUser.id,
    description: '',
    dealAmount: '',
  });

  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (customer) {
      setFormData({
        ...formData,
        ...customer,
        dealAmount: customer.dealAmount ? customer.dealAmount.toString() : '',
      });
    }
  }, [customer]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.name.trim()) {
      alert('请输入客户名称');
      return;
    }

    if (formData.status === 'closed' && formData.dealAmount) {
      const amount = parseFloat(formData.dealAmount);
      if (isNaN(amount) || amount < 0) {
        alert('请输入有效的成交金额');
        return;
      }
    }

    setLoading(true);
    try {
      const submitData = {
        ...formData,
        dealAmount: formData.status === 'closed' && formData.dealAmount 
          ? parseFloat(formData.dealAmount) 
          : null,
        dealDate: formData.status === 'closed' && formData.dealAmount
          ? new Date().toISOString()
          : (formData.status === 'closed' ? new Date().toISOString() : null),
      };

      if (customer) {
        await window.electronAPI.updateCustomer(customer.id, submitData);
      } else {
        await window.electronAPI.createCustomer(submitData);
      }
      onSuccess();
    } catch (error) {
      console.error('保存客户失败:', error);
      alert('保存失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  };

  const salesUsers = users.filter(u => u.role === 'sales');

  return (
    <div className="modal-overlay" onClick={(e) => {
      if (e.target === e.currentTarget) onClose();
    }}>
      <div className="modal">
        <div className="modal-header">
          <h2>{customer ? '编辑客户' : '新增客户'}</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-row">
              <div className="form-group">
                <label>客户名称 *</label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  placeholder="请输入客户名称"
                  required
                />
              </div>
              <div className="form-group">
                <label>联系人</label>
                <input
                  type="text"
                  name="contactPerson"
                  value={formData.contactPerson}
                  onChange={handleChange}
                  placeholder="请输入联系人"
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>电话</label>
                <input
                  type="tel"
                  name="phone"
                  value={formData.phone}
                  onChange={handleChange}
                  placeholder="请输入联系电话"
                />
              </div>
              <div className="form-group">
                <label>邮箱</label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="请输入邮箱地址"
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>客户分类</label>
                <select
                  name="category"
                  value={formData.category}
                  onChange={handleChange}
                >
                  <option value="">请选择分类</option>
                  <option value="企业客户">企业客户</option>
                  <option value="个人客户">个人客户</option>
                  <option value="政府机构">政府机构</option>
                  <option value="合作伙伴">合作伙伴</option>
                  <option value="其他">其他</option>
                </select>
              </div>
              <div className="form-group">
                <label>客户状态</label>
                <select
                  name="status"
                  value={formData.status}
                  onChange={handleChange}
                >
                  <option value="potential">潜在</option>
                  <option value="following">跟进中</option>
                  <option value="closed">成交</option>
                  <option value="lost">流失</option>
                </select>
              </div>
            </div>

            {formData.status === 'closed' && (
              <div className="form-group">
                <label>成交金额 (元)</label>
                <input
                  type="number"
                  name="dealAmount"
                  value={formData.dealAmount}
                  onChange={handleChange}
                  placeholder="请输入成交金额"
                  min="0"
                  step="0.01"
                />
                <p style={{ color: '#666', fontSize: '0.875rem', marginTop: '0.5rem' }}>
                  状态为"成交"时，可以填写成交金额
                </p>
              </div>
            )}

            {isAdmin && (
              <div className="form-group">
                <label>分配给销售员</label>
                <select
                  name="salesId"
                  value={formData.salesId}
                  onChange={handleChange}
                >
                  <option value="">请选择销售员</option>
                  {salesUsers.map(user => (
                    <option key={user.id} value={user.id}>
                      {user.name}
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="form-group">
              <label>地址</label>
              <input
                type="text"
                name="address"
                value={formData.address}
                onChange={handleChange}
                placeholder="请输入地址"
              />
            </div>

            <div className="form-group">
              <label>备注</label>
              <textarea
                name="description"
                value={formData.description}
                onChange={handleChange}
                placeholder="请输入备注信息"
              />
            </div>
          </div>
          <div className="modal-footer">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={onClose}
            >
              取消
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading}
            >
              {loading ? '保存中...' : '保存'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default CustomerForm;
