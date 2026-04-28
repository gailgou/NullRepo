import React, { useState } from 'react';

function FollowupForm({ customer, currentUser, onClose, onSuccess }) {
  const [formData, setFormData] = useState({
    content: '',
    followupMethod: '',
    setReminder: false,
    nextFollowupTime: '',
  });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.content.trim()) {
      alert('请输入跟进内容');
      return;
    }

    if (formData.setReminder && !formData.nextFollowupTime) {
      alert('请设置下次跟进时间');
      return;
    }

    setLoading(true);
    try {
      const recordData = {
        customerId: customer.id,
        salesId: currentUser.id,
        content: formData.content,
        followupMethod: formData.followupMethod,
        nextFollowupTime: formData.setReminder ? formData.nextFollowupTime : null,
      };

      await window.electronAPI.createFollowupRecord(recordData);

      if (formData.setReminder && formData.nextFollowupTime) {
        await window.electronAPI.updateCustomer(customer.id, {
          nextFollowupTime: formData.nextFollowupTime,
        });
      }

      onSuccess();
    } catch (error) {
      console.error('创建跟进记录失败:', error);
      alert('保存失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={(e) => {
      if (e.target === e.currentTarget) onClose();
    }}>
      <div className="modal">
        <div className="modal-header">
          <h2>添加跟进记录 - {customer.name}</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label>跟进方式</label>
              <select
                name="followupMethod"
                value={formData.followupMethod}
                onChange={handleChange}
              >
                <option value="">请选择跟进方式</option>
                <option value="电话">电话</option>
                <option value="微信">微信</option>
                <option value="邮件">邮件</option>
                <option value="面谈">面谈</option>
                <option value="其他">其他</option>
              </select>
            </div>

            <div className="form-group">
              <label>跟进内容 *</label>
              <textarea
                name="content"
                value={formData.content}
                onChange={handleChange}
                placeholder="请输入跟进内容详情"
                required
              />
            </div>

            <div className="reminder-section">
              <div className="form-group" style={{ marginBottom: '0' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    name="setReminder"
                    checked={formData.setReminder}
                    onChange={handleChange}
                  />
                  设置下次跟进提醒
                </label>
              </div>

              {formData.setReminder && (
                <div className="form-group" style={{ marginTop: '1rem' }}>
                  <label>下次跟进时间</label>
                  <input
                    type="datetime-local"
                    name="nextFollowupTime"
                    value={formData.nextFollowupTime}
                    onChange={handleChange}
                    min={new Date().toISOString().slice(0, 16)}
                  />
                </div>
              )}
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

export default FollowupForm;
