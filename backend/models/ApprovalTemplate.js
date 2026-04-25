const { Model, DataTypes } = require('sequelize');
const sequelize = require('../config/database');

class ApprovalTemplate extends Model {}

ApprovalTemplate.init(
  {
    id: {
      type: DataTypes.INTEGER,
      primaryKey: true,
      autoIncrement: true
    },
    name: {
      type: DataTypes.STRING,
      allowNull: false,
      validate: {
        notEmpty: true
      }
    },
    type: {
      type: DataTypes.STRING,
      allowNull: false,
      validate: {
        notEmpty: true
      }
    },
    description: {
      type: DataTypes.TEXT,
      allowNull: true
    },
    requireAttachment: {
      type: DataTypes.BOOLEAN,
      allowNull: false,
      defaultValue: false
    },
    fields: {
      type: DataTypes.JSON,
      allowNull: false,
      defaultValue: []
    },
    approvalSteps: {
      type: DataTypes.JSON,
      allowNull: false,
      defaultValue: []
    },
    isActive: {
      type: DataTypes.BOOLEAN,
      allowNull: false,
      defaultValue: true
    }
  },
  {
    sequelize,
    modelName: 'ApprovalTemplate',
    tableName: 'approval_templates',
    timestamps: true
  }
);

module.exports = ApprovalTemplate;
