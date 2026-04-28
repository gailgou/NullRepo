const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  login: (username, password) => 
    ipcRenderer.invoke('login', { username, password }),
  
  getUsers: () => ipcRenderer.invoke('getUsers'),
  
  getCustomers: (salesId) => 
    ipcRenderer.invoke('getCustomers', { salesId }),
  
  createCustomer: (customer) => 
    ipcRenderer.invoke('createCustomer', customer),
  
  updateCustomer: (id, updates) => 
    ipcRenderer.invoke('updateCustomer', { id, updates }),
  
  deleteCustomer: (id) => 
    ipcRenderer.invoke('deleteCustomer', { id }),
  
  getFollowupRecords: (customerId) => 
    ipcRenderer.invoke('getFollowupRecords', { customerId }),
  
  createFollowupRecord: (record) => 
    ipcRenderer.invoke('createFollowupRecord', record),
  
  getStatistics: () => ipcRenderer.invoke('getStatistics'),
});
