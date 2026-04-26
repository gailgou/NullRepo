const express = require('express');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const upload = require('../middleware/upload');
const makeUpCardController = require('../controllers/makeUpCardController');

const router = express.Router();

router.post(
  '/',
  authenticateToken,
  upload.array('evidence', 5),
  makeUpCardController.createMakeUpCard
);

router.get(
  '/my',
  authenticateToken,
  makeUpCardController.getMyMakeUpCards
);

router.get(
  '/pending',
  authenticateToken,
  authorizeRoles('approver', 'admin'),
  makeUpCardController.getPendingMakeUpCards
);

router.get(
  '/',
  authenticateToken,
  authorizeRoles('admin', 'approver'),
  makeUpCardController.getAllMakeUpCards
);

router.get(
  '/:id',
  authenticateToken,
  makeUpCardController.getMakeUpCardById
);

router.put(
  '/:id/approve',
  authenticateToken,
  authorizeRoles('approver', 'admin'),
  makeUpCardController.approveMakeUpCard
);

router.put(
  '/:id/reject',
  authenticateToken,
  authorizeRoles('approver', 'admin'),
  makeUpCardController.rejectMakeUpCard
);

module.exports = router;
