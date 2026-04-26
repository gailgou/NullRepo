const express = require('express');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const statisticsController = require('../controllers/statisticsController');

const router = express.Router();

router.get(
  '/daily',
  authenticateToken,
  authorizeRoles('admin', 'approver'),
  statisticsController.getDailyStatistics
);

router.get(
  '/monthly',
  authenticateToken,
  authorizeRoles('admin', 'approver'),
  statisticsController.getMonthlyStatistics
);

router.get(
  '/personal',
  authenticateToken,
  statisticsController.getPersonalStatistics
);

module.exports = router;
