const express = require('express');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const ruleController = require('../controllers/ruleController');

const router = express.Router();

router.get(
  '/default',
  authenticateToken,
  ruleController.getDefaultRule
);

router.get(
  '/',
  authenticateToken,
  ruleController.getAllRules
);

router.get(
  '/:id',
  authenticateToken,
  ruleController.getRuleById
);

router.post(
  '/',
  authenticateToken,
  authorizeRoles('admin'),
  ruleController.createRule
);

router.put(
  '/:id',
  authenticateToken,
  authorizeRoles('admin'),
  ruleController.updateRule
);

router.delete(
  '/:id',
  authenticateToken,
  authorizeRoles('admin'),
  ruleController.deleteRule
);

module.exports = router;
