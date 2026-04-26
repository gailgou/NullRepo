const express = require('express');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const attendanceController = require('../controllers/attendanceController');

const router = express.Router();

router.post(
  '/clock-in',
  authenticateToken,
  attendanceController.clockIn
);

router.post(
  '/clock-out',
  authenticateToken,
  attendanceController.clockOut
);

router.get(
  '/today',
  authenticateToken,
  attendanceController.getTodayAttendance
);

router.get(
  '/history',
  authenticateToken,
  attendanceController.getAttendanceHistory
);

router.get(
  '/',
  authenticateToken,
  authorizeRoles('admin'),
  attendanceController.getAllAttendances
);

module.exports = router;
