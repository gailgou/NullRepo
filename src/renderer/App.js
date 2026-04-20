import React, { useState, useEffect, useCallback } from 'react';

const { ipcRenderer } = window.require('electron');

function App() {
  const [contacts, setContacts] = useState([]);
  const [groups, setGroups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedGroupId, setSelectedGroupId] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchType, setSearchType] = useState('name');
  const [notification, setNotification] = useState(null);
  
  const [showAddContactModal, setShowAddContactModal] = useState(false);
  const [showEditContactModal, setShowEditContactModal] = useState(false);
  const [showDeleteContactModal, setShowDeleteContactModal] = useState(false);
  const [showAddGroupModal, setShowAddGroupModal] = useState(false);
  const [showEditGroupModal, setShowEditGroupModal] = useState(false);
  const [showDeleteGroupModal, setShowDeleteGroupModal] = useState(false);
  const [showContactDetail, setShowContactDetail] = useState(false);
  
  const [editingContact, setEditingContact] = useState(null);
  const [deletingContact, setDeletingContact] = useState(null);
  const [editingGroup, setEditingGroup] = useState(null);
  const [deletingGroup, setDeletingGroup] = useState(null);
  const [selectedContact, setSelectedContact] = useState(null);
  
  const [newContactForm, setNewContactForm] = useState({
    name: '',
    phones: [{ type: '手机', number: '' }],
    notes: '',
    groupIds: []
  });
  
  const [newGroupName, setNewGroupName] = useState('');
  const [editGroupName, setEditGroupName] = useState('');
  const [formErrors, setFormErrors] = useState({});

  const showNotification = useCallback((type, message) => {
    setNotification({ type, message });
    setTimeout(() => setNotification(null), 3000);
  }, []);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      const data = await ipcRenderer.invoke('get-all-data');
      setContacts(data.contacts || []);
      setGroups(data.groups || []);
    } catch (error) {
      console.error('加载数据失败:', error);
      showNotification('error', '加载数据失败');
    } finally {
      setLoading(false);
    }
  }, [showNotification]);

  const saveData = useCallback(async (newContacts, newGroups) => {
    try {
      const success = await ipcRenderer.invoke('save-all-data', {
        contacts: newContacts,
        groups: newGroups
      });
      if (success) {
        setContacts(newContacts);
        setGroups(newGroups);
        return true;
      }
      showNotification('error', '保存数据失败');
      return false;
    } catch (error) {
      console.error('保存数据失败:', error);
      showNotification('error', '保存数据失败');
      return false;
    }
  }, [showNotification]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const generateId = () => {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
  };

  const checkDuplicatePhone = (phoneNumbers, excludeContactId = null) => {
    const allPhones = [];
    
    contacts.forEach(contact => {
      if (excludeContactId && contact.id === excludeContactId) return;
      contact.phones.forEach(phone => {
        allPhones.push(phone.number);
      });
    });
    
    const duplicates = [];
    phoneNumbers.forEach(phone => {
      if (allPhones.includes(phone.number)) {
        duplicates.push(phone.number);
      }
    });
    
    return duplicates;
  };

  const handleAddContact = () => {
    setNewContactForm({
      name: '',
      phones: [{ type: '手机', number: '' }],
      notes: '',
      groupIds: []
    });
    setFormErrors({});
    setShowAddContactModal(true);
  };

  const validateContactForm = (form) => {
    const errors = {};
    
    if (!form.name.trim()) {
      errors.name = '请输入姓名';
    }
    
    const validPhones = form.phones.filter(phone => phone.number.trim());
    if (validPhones.length === 0) {
      errors.phones = '请至少输入一个电话号码';
    } else {
      const duplicates = checkDuplicatePhone(validPhones, editingContact?.id);
      if (duplicates.length > 0) {
        errors.phones = `以下号码已存在: ${duplicates.join(', ')}`;
      }
    }
    
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmitAddContact = async () => {
    if (!validateContactForm(newContactForm)) return;
    
    const validPhones = newContactForm.phones.filter(phone => phone.number.trim());
    
    const newContact = {
      id: generateId(),
      name: newContactForm.name.trim(),
      phones: validPhones,
      notes: newContactForm.notes.trim(),
      groupIds: newContactForm.groupIds,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString()
    };
    
    const newContacts = [...contacts, newContact];
    const success = await saveData(newContacts, groups);
    
    if (success) {
      setShowAddContactModal(false);
      showNotification('success', '联系人添加成功');
    }
  };

  const handleEditContact = (contact) => {
    setEditingContact(contact);
    setNewContactForm({
      name: contact.name,
      phones: [...contact.phones],
      notes: contact.notes || '',
      groupIds: [...contact.groupIds]
    });
    setFormErrors({});
    setShowEditContactModal(true);
  };

  const handleSubmitEditContact = async () => {
    if (!validateContactForm(newContactForm)) return;
    
    const validPhones = newContactForm.phones.filter(phone => phone.number.trim());
    
    const updatedContact = {
      ...editingContact,
      name: newContactForm.name.trim(),
      phones: validPhones,
      notes: newContactForm.notes.trim(),
      groupIds: newContactForm.groupIds,
      updatedAt: new Date().toISOString()
    };
    
    const newContacts = contacts.map(c => 
      c.id === editingContact.id ? updatedContact : c
    );
    
    const success = await saveData(newContacts, groups);
    
    if (success) {
      setShowEditContactModal(false);
      setEditingContact(null);
      showNotification('success', '联系人更新成功');
    }
  };

  const handleDeleteContact = (contact) => {
    setDeletingContact(contact);
    setShowDeleteContactModal(true);
  };

  const handleConfirmDeleteContact = async () => {
    const newContacts = contacts.filter(c => c.id !== deletingContact.id);
    const success = await saveData(newContacts, groups);
    
    if (success) {
      setShowDeleteContactModal(false);
      setDeletingContact(null);
      showNotification('success', '联系人删除成功');
    }
  };

  const handleViewContactDetail = (contact) => {
    setSelectedContact(contact);
    setShowContactDetail(true);
  };

  const handleAddPhoneField = () => {
    setNewContactForm(prev => ({
      ...prev,
      phones: [...prev.phones, { type: '手机', number: '' }]
    }));
  };

  const handleRemovePhoneField = (index) => {
    setNewContactForm(prev => ({
      ...prev,
      phones: prev.phones.filter((_, i) => i !== index)
    }));
  };

  const handlePhoneChange = (index, field, value) => {
    setNewContactForm(prev => ({
      ...prev,
      phones: prev.phones.map((phone, i) => 
        i === index ? { ...phone, [field]: value } : phone
      )
    }));
  };

  const handleGroupToggle = (groupId) => {
    setNewContactForm(prev => {
      const groupIds = prev.groupIds.includes(groupId)
        ? prev.groupIds.filter(id => id !== groupId)
        : [...prev.groupIds, groupId];
      return { ...prev, groupIds };
    });
  };

  const handleAddGroup = () => {
    setNewGroupName('');
    setFormErrors({});
    setShowAddGroupModal(true);
  };

  const handleSubmitAddGroup = async () => {
    if (!newGroupName.trim()) {
      setFormErrors({ name: '请输入分组名称' });
      return;
    }
    
    const existingGroup = groups.find(g => g.name === newGroupName.trim());
    if (existingGroup) {
      setFormErrors({ name: '分组名称已存在' });
      return;
    }
    
    const newGroup = {
      id: generateId(),
      name: newGroupName.trim(),
      createdAt: new Date().toISOString()
    };
    
    const newGroups = [...groups, newGroup];
    const success = await saveData(contacts, newGroups);
    
    if (success) {
      setShowAddGroupModal(false);
      showNotification('success', '分组添加成功');
    }
  };

  const handleEditGroup = (group) => {
    setEditingGroup(group);
    setEditGroupName(group.name);
    setFormErrors({});
    setShowEditGroupModal(true);
  };

  const handleSubmitEditGroup = async () => {
    if (!editGroupName.trim()) {
      setFormErrors({ name: '请输入分组名称' });
      return;
    }
    
    const existingGroup = groups.find(
      g => g.name === editGroupName.trim() && g.id !== editingGroup.id
    );
    if (existingGroup) {
      setFormErrors({ name: '分组名称已存在' });
      return;
    }
    
    const updatedGroup = {
      ...editingGroup,
      name: editGroupName.trim()
    };
    
    const newGroups = groups.map(g => 
      g.id === editingGroup.id ? updatedGroup : g
    );
    
    const success = await saveData(contacts, newGroups);
    
    if (success) {
      setShowEditGroupModal(false);
      setEditingGroup(null);
      showNotification('success', '分组更新成功');
    }
  };

  const handleDeleteGroup = (group) => {
    setDeletingGroup(group);
    setShowDeleteGroupModal(true);
  };

  const handleConfirmDeleteGroup = async () => {
    const newGroups = groups.filter(g => g.id !== deletingGroup.id);
    
    const newContacts = contacts.map(contact => ({
      ...contact,
      groupIds: contact.groupIds.filter(id => id !== deletingGroup.id)
    }));
    
    const success = await saveData(newContacts, newGroups);
    
    if (success) {
      setShowDeleteGroupModal(false);
      setDeletingGroup(null);
      if (selectedGroupId === deletingGroup.id) {
        setSelectedGroupId(null);
      }
      showNotification('success', '分组删除成功');
    }
  };

  const getGroupById = (id) => groups.find(g => g.id === id);

  const getContactsByGroup = (groupId) => {
    if (!groupId) return contacts;
    return contacts.filter(contact => contact.groupIds.includes(groupId));
  };

  const getContactCountByGroup = (groupId) => {
    return contacts.filter(contact => contact.groupIds.includes(groupId)).length;
  };

  const filterContacts = (contactsList) => {
    if (!searchQuery.trim()) return contactsList;
    
    const query = searchQuery.trim().toLowerCase();
    
    return contactsList.filter(contact => {
      if (searchType === 'name') {
        return contact.name.toLowerCase() === query;
      } else if (searchType === 'phone') {
        return contact.phones.some(phone => 
          phone.number.toLowerCase().includes(query)
        );
      }
      return false;
    });
  };

  const handleExport = async () => {
    try {
      const result = await ipcRenderer.invoke('export-data');
      if (result.success) {
        showNotification('success', result.message);
      } else {
        showNotification('info', result.message);
      }
    } catch (error) {
      console.error('导出失败:', error);
      showNotification('error', '导出失败');
    }
  };

  const handleImport = async () => {
    try {
      const result = await ipcRenderer.invoke('import-data');
      if (result.success) {
        if (result.data) {
          setContacts(result.data.contacts);
          setGroups(result.data.groups);
        }
        showNotification('success', result.message);
      } else {
        showNotification('info', result.message);
      }
    } catch (error) {
      console.error('导入失败:', error);
      showNotification('error', '导入失败');
    }
  };

  const handleBackup = async () => {
    try {
      const result = await ipcRenderer.invoke('backup-data');
      if (result.success) {
        showNotification('success', result.message);
      } else {
        showNotification('info', result.message);
      }
    } catch (error) {
      console.error('备份失败:', error);
      showNotification('error', '备份失败');
    }
  };

  const handleRestore = async () => {
    try {
      const result = await ipcRenderer.invoke('restore-data');
      if (result.success) {
        if (result.data) {
          setContacts(result.data.contacts);
          setGroups(result.data.groups);
        }
        showNotification('success', result.message);
      } else {
        showNotification('info', result.message);
      }
    } catch (error) {
      console.error('恢复失败:', error);
      showNotification('error', '恢复失败');
    }
  };

  const filteredContacts = filterContacts(getContactsByGroup(selectedGroupId));

  if (loading) {
    return (
      <div className="loading">
        <h2>加载中...</h2>
      </div>
    );
  }

  return (
    <div className="app-container">
      {notification && (
        <div className={`notification notification-${notification.type}`}>
          {notification.message}
        </div>
      )}
      
      <div className="sidebar">
        <h2>分组管理</h2>
        <div className="group-list">
          <div 
            className={`group-item ${!selectedGroupId ? 'active' : ''}`}
            onClick={() => setSelectedGroupId(null)}
          >
            <span>全部联系人</span>
            <span className="group-count">{contacts.length}</span>
          </div>
          
          {groups.map(group => (
            <div 
              key={group.id}
              className={`group-item ${selectedGroupId === group.id ? 'active' : ''}`}
              onClick={() => setSelectedGroupId(group.id)}
            >
              <span>{group.name}</span>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span className="group-count">{getContactCountByGroup(group.id)}</span>
                <div className="group-item-actions">
                  <button 
                    className="group-mini-btn"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleEditGroup(group);
                    }}
                  >
                    ✏️
                  </button>
                  <button 
                    className="group-mini-btn"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteGroup(group);
                    }}
                  >
                    🗑️
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
        
        <button className="add-group-btn" onClick={handleAddGroup}>
          + 添加分组
        </button>
      </div>
      
      <div className="main-content">
        <div className="header">
          <h1>通讯录</h1>
          <div className="header-actions">
            <button className="btn btn-primary" onClick={handleAddContact}>
              添加联系人
            </button>
            <button className="btn btn-success" onClick={handleExport}>
              导出
            </button>
            <button className="btn btn-success" onClick={handleImport}>
              导入
            </button>
            <button className="btn btn-warning" onClick={handleBackup}>
              备份
            </button>
            <button className="btn btn-warning" onClick={handleRestore}>
              恢复
            </button>
          </div>
        </div>
        
        <div className="search-bar">
          <input
            type="text"
            className="search-input"
            placeholder={searchType === 'name' ? '输入姓名精准查询...' : '输入手机号模糊查询...'}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <select 
            className="search-type-select"
            value={searchType}
            onChange={(e) => setSearchType(e.target.value)}
          >
            <option value="name">按姓名精准查询</option>
            <option value="phone">按手机号模糊匹配</option>
          </select>
        </div>
        
        <div className="content-area">
          {showContactDetail && selectedContact ? (
            <div>
              <button 
                className="back-btn"
                onClick={() => {
                  setShowContactDetail(false);
                  setSelectedContact(null);
                }}
              >
                ← 返回列表
              </button>
              
              <div className="contact-detail">
                <div className="detail-header">
                  <h2 className="detail-name">{selectedContact.name}</h2>
                  <div className="header-actions">
                    <button 
                      className="btn btn-primary"
                      onClick={() => {
                        setShowContactDetail(false);
                        handleEditContact(selectedContact);
                      }}
                    >
                      编辑
                    </button>
                    <button 
                      className="btn btn-danger"
                      onClick={() => {
                        setShowContactDetail(false);
                        handleDeleteContact(selectedContact);
                      }}
                    >
                      删除
                    </button>
                  </div>
                </div>
                
                <div className="detail-section">
                  <h3>联系电话</h3>
                  {selectedContact.phones.map((phone, index) => (
                    <div key={index} className="detail-phone-item">
                      <span className="detail-phone-label">{phone.type}</span>
                      <span className="detail-phone-number">{phone.number}</span>
                    </div>
                  ))}
                </div>
                
                {selectedContact.notes && (
                  <div className="detail-section">
                    <h3>备注</h3>
                    <div className="detail-item">
                      <div className="detail-value">{selectedContact.notes}</div>
                    </div>
                  </div>
                )}
                
                {selectedContact.groupIds.length > 0 && (
                  <div className="detail-section">
                    <h3>所属分组</h3>
                    <div className="detail-item">
                      {selectedContact.groupIds.map(groupId => {
                        const group = getGroupById(groupId);
                        return group ? (
                          <span key={groupId} className="group-tag">
                            {group.name}
                          </span>
                        ) : null;
                      })}
                    </div>
                  </div>
                )}
                
                <div className="detail-section">
                  <h3>其他信息</h3>
                  <div className="detail-item">
                    <div className="detail-label">创建时间</div>
                    <div className="detail-value">
                      {new Date(selectedContact.createdAt).toLocaleString('zh-CN')}
                    </div>
                  </div>
                  <div className="detail-item">
                    <div className="detail-label">更新时间</div>
                    <div className="detail-value">
                      {new Date(selectedContact.updatedAt).toLocaleString('zh-CN')}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : filteredContacts.length === 0 ? (
            <div className="empty-state">
              <h3>暂无联系人</h3>
              <p>
                {searchQuery 
                  ? '没有找到匹配的联系人，请尝试其他搜索条件' 
                  : '点击"添加联系人"按钮开始添加您的第一个联系人'}
              </p>
            </div>
          ) : (
            <div className="contact-list">
              {filteredContacts.map(contact => (
                <div 
                  key={contact.id} 
                  className="contact-card"
                  onClick={() => handleViewContactDetail(contact)}
                >
                  <div className="contact-header">
                    <div className="contact-name">{contact.name}</div>
                    <div className="contact-actions" onClick={(e) => e.stopPropagation()}>
                      <button 
                        className="action-btn edit-btn"
                        onClick={() => handleEditContact(contact)}
                      >
                        编辑
                      </button>
                      <button 
                        className="action-btn delete-btn"
                        onClick={() => handleDeleteContact(contact)}
                      >
                        删除
                      </button>
                    </div>
                  </div>
                  
                  <div className="contact-info">
                    <div className="contact-label">联系电话</div>
                    <div className="phone-list">
                      {contact.phones.slice(0, 2).map((phone, index) => (
                        <div key={index} className="phone-item">
                          <span className="phone-label">{phone.type}</span>
                          <span className="phone-number">{phone.number}</span>
                        </div>
                      ))}
                      {contact.phones.length > 2 && (
                        <div className="phone-item">
                          <span className="phone-label">更多</span>
                          <span className="phone-number">+{contact.phones.length - 2} 个号码</span>
                        </div>
                      )}
                    </div>
                  </div>
                  
                  {contact.notes && (
                    <div className="contact-info">
                      <div className="contact-label">备注</div>
                      <div className="contact-value" style={{ 
                        whiteSpace: 'nowrap', 
                        overflow: 'hidden', 
                        textOverflow: 'ellipsis' 
                      }}>
                        {contact.notes}
                      </div>
                    </div>
                  )}
                  
                  {contact.groupIds.length > 0 && (
                    <div className="contact-group">
                      {contact.groupIds.map(groupId => {
                        const group = getGroupById(groupId);
                        return group ? (
                          <span key={groupId} className="group-tag">
                            {group.name}
                          </span>
                        ) : null;
                      })}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
      
      {showAddContactModal && (
        <div className="modal-overlay" onClick={() => setShowAddContactModal(false)}>
          <div className="modal modal-large" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>添加联系人</h2>
              <button className="close-btn" onClick={() => setShowAddContactModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>姓名 *</label>
                <input
                  type="text"
                  className="form-input"
                  value={newContactForm.name}
                  onChange={(e) => setNewContactForm(prev => ({ ...prev, name: e.target.value }))}
                  placeholder="请输入姓名"
                />
                {formErrors.name && <div className="error-message">{formErrors.name}</div>}
              </div>
              
              <div className="form-group">
                <label>电话号码 *</label>
                {formErrors.phones && <div className="error-message">{formErrors.phones}</div>}
                {newContactForm.phones.map((phone, index) => (
                  <div key={index} className="phone-input-group">
                    <select
                      className="phone-type-select"
                      value={phone.type}
                      onChange={(e) => handlePhoneChange(index, 'type', e.target.value)}
                    >
                      <option value="手机">手机</option>
                      <option value="家庭">家庭</option>
                      <option value="工作">工作</option>
                      <option value="其他">其他</option>
                    </select>
                    <input
                      type="text"
                      className="form-input phone-number-input"
                      value={phone.number}
                      onChange={(e) => handlePhoneChange(index, 'number', e.target.value)}
                      placeholder="请输入电话号码"
                    />
                    {newContactForm.phones.length > 1 && (
                      <button
                        type="button"
                        className="remove-phone-btn"
                        onClick={() => handleRemovePhoneField(index)}
                      >
                        删除
                      </button>
                    )}
                  </div>
                ))}
                <button
                  type="button"
                  className="add-phone-btn"
                  onClick={handleAddPhoneField}
                >
                  + 添加号码
                </button>
              </div>
              
              <div className="form-group">
                <label>备注</label>
                <textarea
                  className="form-textarea"
                  value={newContactForm.notes}
                  onChange={(e) => setNewContactForm(prev => ({ ...prev, notes: e.target.value }))}
                  placeholder="请输入备注信息"
                />
              </div>
              
              {groups.length > 0 && (
                <div className="form-group">
                  <label>所属分组</label>
                  <div className="checkbox-group">
                    {groups.map(group => (
                      <label key={group.id} className="checkbox-item">
                        <input
                          type="checkbox"
                          checked={newContactForm.groupIds.includes(group.id)}
                          onChange={() => handleGroupToggle(group.id)}
                        />
                        {group.name}
                      </label>
                    ))}
                  </div>
                </div>
              )}
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowAddContactModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-primary"
                onClick={handleSubmitAddContact}
              >
                保存
              </button>
            </div>
          </div>
        </div>
      )}
      
      {showEditContactModal && (
        <div className="modal-overlay" onClick={() => setShowEditContactModal(false)}>
          <div className="modal modal-large" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>编辑联系人</h2>
              <button className="close-btn" onClick={() => setShowEditContactModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>姓名 *</label>
                <input
                  type="text"
                  className="form-input"
                  value={newContactForm.name}
                  onChange={(e) => setNewContactForm(prev => ({ ...prev, name: e.target.value }))}
                  placeholder="请输入姓名"
                />
                {formErrors.name && <div className="error-message">{formErrors.name}</div>}
              </div>
              
              <div className="form-group">
                <label>电话号码 *</label>
                {formErrors.phones && <div className="error-message">{formErrors.phones}</div>}
                {newContactForm.phones.map((phone, index) => (
                  <div key={index} className="phone-input-group">
                    <select
                      className="phone-type-select"
                      value={phone.type}
                      onChange={(e) => handlePhoneChange(index, 'type', e.target.value)}
                    >
                      <option value="手机">手机</option>
                      <option value="家庭">家庭</option>
                      <option value="工作">工作</option>
                      <option value="其他">其他</option>
                    </select>
                    <input
                      type="text"
                      className="form-input phone-number-input"
                      value={phone.number}
                      onChange={(e) => handlePhoneChange(index, 'number', e.target.value)}
                      placeholder="请输入电话号码"
                    />
                    {newContactForm.phones.length > 1 && (
                      <button
                        type="button"
                        className="remove-phone-btn"
                        onClick={() => handleRemovePhoneField(index)}
                      >
                        删除
                      </button>
                    )}
                  </div>
                ))}
                <button
                  type="button"
                  className="add-phone-btn"
                  onClick={handleAddPhoneField}
                >
                  + 添加号码
                </button>
              </div>
              
              <div className="form-group">
                <label>备注</label>
                <textarea
                  className="form-textarea"
                  value={newContactForm.notes}
                  onChange={(e) => setNewContactForm(prev => ({ ...prev, notes: e.target.value }))}
                  placeholder="请输入备注信息"
                />
              </div>
              
              {groups.length > 0 && (
                <div className="form-group">
                  <label>所属分组</label>
                  <div className="checkbox-group">
                    {groups.map(group => (
                      <label key={group.id} className="checkbox-item">
                        <input
                          type="checkbox"
                          checked={newContactForm.groupIds.includes(group.id)}
                          onChange={() => handleGroupToggle(group.id)}
                        />
                        {group.name}
                      </label>
                    ))}
                  </div>
                </div>
              )}
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowEditContactModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-primary"
                onClick={handleSubmitEditContact}
              >
                保存
              </button>
            </div>
          </div>
        </div>
      )}
      
      {showDeleteContactModal && deletingContact && (
        <div className="modal-overlay" onClick={() => setShowDeleteContactModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>确认删除</h2>
              <button className="close-btn" onClick={() => setShowDeleteContactModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="delete-confirm-text">
                确定要删除联系人 <strong>"{deletingContact.name}"</strong> 吗？
                <br />
                此操作不可撤销。
              </div>
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowDeleteContactModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-danger"
                onClick={handleConfirmDeleteContact}
              >
                确认删除
              </button>
            </div>
          </div>
        </div>
      )}
      
      {showAddGroupModal && (
        <div className="modal-overlay" onClick={() => setShowAddGroupModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>添加分组</h2>
              <button className="close-btn" onClick={() => setShowAddGroupModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>分组名称 *</label>
                <input
                  type="text"
                  className="form-input"
                  value={newGroupName}
                  onChange={(e) => setNewGroupName(e.target.value)}
                  placeholder="请输入分组名称"
                />
                {formErrors.name && <div className="error-message">{formErrors.name}</div>}
              </div>
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowAddGroupModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-primary"
                onClick={handleSubmitAddGroup}
              >
                保存
              </button>
            </div>
          </div>
        </div>
      )}
      
      {showEditGroupModal && editingGroup && (
        <div className="modal-overlay" onClick={() => setShowEditGroupModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>编辑分组</h2>
              <button className="close-btn" onClick={() => setShowEditGroupModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="form-group">
                <label>分组名称 *</label>
                <input
                  type="text"
                  className="form-input"
                  value={editGroupName}
                  onChange={(e) => setEditGroupName(e.target.value)}
                  placeholder="请输入分组名称"
                />
                {formErrors.name && <div className="error-message">{formErrors.name}</div>}
              </div>
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowEditGroupModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-primary"
                onClick={handleSubmitEditGroup}
              >
                保存
              </button>
            </div>
          </div>
        </div>
      )}
      
      {showDeleteGroupModal && deletingGroup && (
        <div className="modal-overlay" onClick={() => setShowDeleteGroupModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>确认删除</h2>
              <button className="close-btn" onClick={() => setShowDeleteGroupModal(false)}>
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="delete-confirm-text">
                确定要删除分组 <strong>"{deletingGroup.name}"</strong> 吗？
                <br />
                该分组下的联系人不会被删除，只会移除与该分组的关联。
              </div>
            </div>
            <div className="modal-footer">
              <button
                className="btn btn-secondary"
                onClick={() => setShowDeleteGroupModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-danger"
                onClick={handleConfirmDeleteGroup}
              >
                确认删除
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
