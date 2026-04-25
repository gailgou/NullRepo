import React, { createContext, useContext, useEffect, useState } from 'react';
import { io } from 'socket.io-client';
import { useAuth } from './AuthContext';

const SocketContext = createContext();

export const useSocket = () => {
  const context = useContext(SocketContext);
  if (!context) {
    throw new Error('useSocket must be used within a SocketProvider');
  }
  return context;
};

export const SocketProvider = ({ children }) => {
  const { token } = useAuth();
  const [socket, setSocket] = useState(null);
  const [approvalUpdates, setApprovalUpdates] = useState([]);

  useEffect(() => {
    if (token) {
      const newSocket = io('http://localhost:3001', {
        query: { token }
      });

      newSocket.on('connect', () => {
        console.log('WebSocket 连接成功');
      });

      newSocket.on('approval:created', (data) => {
        console.log('新的审批创建:', data);
        setApprovalUpdates(prev => [...prev, { type: 'created', data, time: new Date() }]);
      });

      newSocket.on('approval:updated', (data) => {
        console.log('审批状态更新:', data);
        setApprovalUpdates(prev => [...prev, { type: 'updated', data, time: new Date() }]);
      });

      newSocket.on('disconnect', () => {
        console.log('WebSocket 断开连接');
      });

      setSocket(newSocket);

      return () => {
        newSocket.disconnect();
      };
    } else {
      if (socket) {
        socket.disconnect();
        setSocket(null);
      }
    }
  }, [token]);

  const clearUpdates = () => {
    setApprovalUpdates([]);
  };

  const value = {
    socket,
    approvalUpdates,
    clearUpdates
  };

  return <SocketContext.Provider value={value}>{children}</SocketContext.Provider>;
};
