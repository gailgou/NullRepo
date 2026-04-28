import React, { useState, useEffect } from 'react';

function Statistics() {
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStatistics();
  }, []);

  const loadStatistics = async () => {
    try {
      setLoading(true);
      const data = await window.electronAPI.getStatistics();
      setStatistics(data);
    } catch (error) {
      console.error('加载统计数据失败:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">加载统计数据中...</div>
    );
  }

  if (!statistics) {
    return (
      <div className="empty-state">
        <p>暂无统计数据</p>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>统计分析</h1>
        <button className="btn btn-secondary" onClick={loadStatistics}>
          刷新数据
        </button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>总客户数</h3>
          <div className="value">{statistics.totalCustomers}</div>
        </div>
        <div className="stat-card potential">
          <h3>潜在客户</h3>
          <div className="value">{statistics.totalPotential}</div>
        </div>
        <div className="stat-card following">
          <h3>跟进中</h3>
          <div className="value">{statistics.totalFollowing}</div>
        </div>
        <div className="stat-card closed">
          <h3>已成交</h3>
          <div className="value">{statistics.totalClosed}</div>
        </div>
        <div className="stat-card lost">
          <h3>已流失</h3>
          <div className="value">{statistics.totalLost}</div>
        </div>
        <div className="stat-card revenue">
          <h3>总成交金额</h3>
          <div className="value">¥{statistics.totalRevenue.toLocaleString()}</div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>客户转化率</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
          <div style={{ flex: 1 }}>
            <div style={{
              width: '100%',
              height: '30px',
              backgroundColor: '#f8f9fa',
              borderRadius: '15px',
              overflow: 'hidden',
              position: 'relative',
            }}>
              <div style={{
                width: `${statistics.totalCustomers > 0 
                  ? (statistics.totalClosed / statistics.totalCustomers * 100) 
                  : 0}%`,
                height: '100%',
                backgroundColor: '#28a745',
                transition: 'width 0.5s ease',
              }} />
            </div>
          </div>
          <div style={{
            fontSize: '2.5rem',
            fontWeight: 'bold',
            color: '#28a745',
          }}>
            {statistics.conversionRate}
          </div>
        </div>
        <p style={{ marginTop: '1rem', color: '#666' }}>
          已成交客户数：{statistics.totalClosed} / 总客户数：{statistics.totalCustomers}
        </p>
      </div>

      <div className="card performance-table">
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>销售员业绩统计</h3>
        {statistics.salesPerformance.length === 0 ? (
          <div className="empty-state">
            <p>暂无销售员数据</p>
          </div>
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>销售员</th>
                  <th>总客户数</th>
                  <th>成交客户数</th>
                  <th>成交金额</th>
                  <th>转化率</th>
                </tr>
              </thead>
              <tbody>
                {statistics.salesPerformance.map((performance) => (
                  <tr key={performance.salesId}>
                    <td style={{ fontWeight: '500' }}>{performance.salesName}</td>
                    <td>{performance.totalCustomers}</td>
                    <td>{performance.closedCustomers}</td>
                    <td style={{ color: '#28a745', fontWeight: '500' }}>
                      ¥{performance.revenue.toLocaleString()}
                    </td>
                    <td>
                      <span style={{
                        color: performance.closedCustomers > 0 ? '#28a745' : '#666',
                        fontWeight: '500',
                      }}>
                        {performance.conversionRate}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="card">
        <h3 style={{ marginBottom: '1rem', color: '#333' }}>客户状态分布</h3>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1.5rem',
        }}>
          <div style={{ textAlign: 'center', padding: '1rem' }}>
            <div style={{
              width: '100px',
              height: '100px',
              borderRadius: '50%',
              backgroundColor: '#fff3cd',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem',
              border: '3px solid #ffc107',
            }}>
              <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#856404' }}>
                {statistics.totalPotential}
              </span>
            </div>
            <p style={{ fontWeight: '500', color: '#333' }}>潜在客户</p>
            <p style={{ color: '#666', fontSize: '0.875rem' }}>
              {statistics.totalCustomers > 0 
                ? (statistics.totalPotential / statistics.totalCustomers * 100).toFixed(1) 
                : 0}%
            </p>
          </div>

          <div style={{ textAlign: 'center', padding: '1rem' }}>
            <div style={{
              width: '100px',
              height: '100px',
              borderRadius: '50%',
              backgroundColor: '#cce5ff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem',
              border: '3px solid #007bff',
            }}>
              <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#004085' }}>
                {statistics.totalFollowing}
              </span>
            </div>
            <p style={{ fontWeight: '500', color: '#333' }}>跟进中</p>
            <p style={{ color: '#666', fontSize: '0.875rem' }}>
              {statistics.totalCustomers > 0 
                ? (statistics.totalFollowing / statistics.totalCustomers * 100).toFixed(1) 
                : 0}%
            </p>
          </div>

          <div style={{ textAlign: 'center', padding: '1rem' }}>
            <div style={{
              width: '100px',
              height: '100px',
              borderRadius: '50%',
              backgroundColor: '#d4edda',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem',
              border: '3px solid #28a745',
            }}>
              <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#155724' }}>
                {statistics.totalClosed}
              </span>
            </div>
            <p style={{ fontWeight: '500', color: '#333' }}>已成交</p>
            <p style={{ color: '#666', fontSize: '0.875rem' }}>
              {statistics.totalCustomers > 0 
                ? (statistics.totalClosed / statistics.totalCustomers * 100).toFixed(1) 
                : 0}%
            </p>
          </div>

          <div style={{ textAlign: 'center', padding: '1rem' }}>
            <div style={{
              width: '100px',
              height: '100px',
              borderRadius: '50%',
              backgroundColor: '#f8d7da',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 1rem',
              border: '3px solid #dc3545',
            }}>
              <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#721c24' }}>
                {statistics.totalLost}
              </span>
            </div>
            <p style={{ fontWeight: '500', color: '#333' }}>已流失</p>
            <p style={{ color: '#666', fontSize: '0.875rem' }}>
              {statistics.totalCustomers > 0 
                ? (statistics.totalLost / statistics.totalCustomers * 100).toFixed(1) 
                : 0}%
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Statistics;
