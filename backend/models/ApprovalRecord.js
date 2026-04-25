const { Model, DataTypes } = require('sequelize');
const sequelize = require('../config/database');

class ApprovalRecord extends Model {}

ApprovalRecord.init(
  {
    id: {
      type: DataTypes.INTEGER,
      primaryKey: true,
      autoIncrement: true
    },
    action: {
      type: DataTypes.ENUM('approve', 'reject', 'comment'),
      allowNull: false,
      validate: {
        notEmpty: true
      }
    },
    comment: {
      type: DataTypes.TEXT,
      allowNull: true
    },
    step: {
      type: DataTypes.INTEGER,
      allowNull: false,
      defaultValue: 0
    },
    requestId: {
      type: DataTypes.INTEGER,
      allowNull: false,
      references: {
        model: 'approval_requests',
        key: 'id'
      }
    },
    approverId: {
      type: DataTypes.INTEGER,
      allowNull: false,
      references: {
        model: 'users',
        key: 'id'
      }
    }
  },
  {
    sequelize,
    modelName: 'ApprovalRecord',
    tableName: 'approval_records',
    timestamps: true
  }
);

module.exports = ApprovalRecord;
