const sequelize = require('../config/database');

const User = require('./User');
const ApprovalTemplate = require('./ApprovalTemplate');
const ApprovalRequest = require('./ApprovalRequest');
const ApprovalRecord = require('./ApprovalRecord');

User.hasMany(ApprovalRequest, { foreignKey: 'applicantId', as: 'requests' });
ApprovalRequest.belongsTo(User, { foreignKey: 'applicantId', as: 'applicant' });

ApprovalTemplate.hasMany(ApprovalRequest, { foreignKey: 'templateId', as: 'requests' });
ApprovalRequest.belongsTo(ApprovalTemplate, { foreignKey: 'templateId', as: 'template' });

User.hasMany(ApprovalRecord, { foreignKey: 'approverId', as: 'approvalRecords' });
ApprovalRecord.belongsTo(User, { foreignKey: 'approverId', as: 'approver' });

ApprovalRequest.hasMany(ApprovalRecord, { foreignKey: 'requestId', as: 'records' });
ApprovalRecord.belongsTo(ApprovalRequest, { foreignKey: 'requestId', as: 'request' });

const initDatabase = async () => {
  await sequelize.sync({ force: false });
  
  const adminCount = await User.count();
  if (adminCount === 0) {
    await User.create({
      username: 'admin',
      password: 'admin123',
      name: '系统管理员',
      role: 'admin'
    });
    console.log('默认管理员已创建: 用户名 admin, 密码 admin123');
  }
};

module.exports = {
  sequelize,
  User,
  ApprovalTemplate,
  ApprovalRequest,
  ApprovalRecord,
  initDatabase
};
