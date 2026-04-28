import React, { useState, useEffect } from 'react';
import CustomerList from './CustomerList';
import Statistics from './Statistics';

function Dashboard({ currentUser, onLogout }) {
  const isAdmin = currentUser.role === 'admin';
  
  const [activePage, setActivePage] = useState(isAdmin ? 'statistics' : 'customers');
  const [selectedCustomer, setSelectedCustomer] = useState(null);

  useEffect(() => {
    if (isAdmin) {
      setActivePage('statistics');
    }
  }, [isAdmin]);

  const getRoleText = () => {
    return isAdmin ? '管理员' : '销售员';
  };

  const handleCustomerSelect = (customer) => {
    setSelectedCustomer(customer);
  };

  const handleBackToList = () => {
    setSelectedCustomer(null);
  };

  return (
    <div className="dashboard">
      <div className="sidebar">
        <div className="sidebar-header">
          <h2>CRM管理系统</h2>
          <p>{currentUser.name} ({getRoleText()})</p>
        </div>
        <div className="sidebar-nav">
          {!isAdmin && (
            <div
              className={`nav-item ${activePage === 'customers' ? 'active' : ''}`}
              onClick={() => {
                setActivePage('customers');
                setSelectedCustomer(null);
              }}
            >
              客户管理
            </div>
          )}
          {isAdmin && (
            <div
              className={`nav-item ${activePage === 'statistics' ? 'active' : ''}`}
              onClick={() => {
                setActivePage('statistics');
                setSelectedCustomer(null);
              }}
            >
              统计分析
            </div>
          )}
        </div>
        <div className="sidebar-footer">
          <button
            className="btn btn-secondary"
            style={{ width: '100%' }}
            onClick={onLogout}
          >
            退出登录
          </button>
        </div>
      </div>
      <div className="main-content">
        {!isAdmin && activePage === 'customers' && (
          <CustomerList
            currentUser={currentUser}
            selectedCustomer={selectedCustomer}
            onCustomerSelect={handleCustomerSelect}
            onBackToList={handleBackToList}
          />
        )}
        {isAdmin && activePage === 'statistics' && (
          <Statistics />
        )}
      </div>
    </div>
  );
}

export default Dashboard;
