const express = require('express');
const router = express.Router({ mergeParams: true });
const { param, body } = require('express-validator');
const collaborationController = require('../controllers/collaborationController');
const { isAuthenticated, checkAdminPermission } = require('../middleware/auth');

const createInvitationValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID'),
  body('email')
    .isEmail()
    .withMessage('请输入有效的邮箱地址')
    .normalizeEmail(),
  body('permission')
    .optional()
    .isIn(['read', 'write', 'admin'])
    .withMessage('权限只能是 read、write 或 admin'),
  body('message')
    .optional()
    .trim()
    .isLength({ max: 200 })
    .withMessage('邀请消息最多200个字符')
];

const acceptInvitationValidators = [
  body('token')
    .notEmpty()
    .withMessage('邀请令牌不能为空')
];

const updatePermissionValidators = [
  param('collaborationId')
    .isMongoId()
    .withMessage('无效的协作ID'),
  body('permission')
    .notEmpty()
    .withMessage('权限不能为空')
    .isIn(['read', 'write', 'admin'])
    .withMessage('权限只能是 read、write 或 admin')
];

const idParamValidators = [
  param('collaborationId')
    .isMongoId()
    .withMessage('无效的协作ID')
];

const ledgerIdParamValidators = [
  param('ledgerId')
    .isMongoId()
    .withMessage('无效的账本ID')
];

router.get('/invitations', isAuthenticated, collaborationController.getUserCollaborations);

router.get('/invitations/:token', collaborationController.getInvitationByToken);

router.post('/invitations/accept', isAuthenticated, acceptInvitationValidators, collaborationController.acceptInvitation);

router.get('/:ledgerId/collaborations', isAuthenticated, ledgerIdParamValidators, checkAdminPermission, collaborationController.getCollaborations);

router.post('/:ledgerId/invitations', isAuthenticated, ledgerIdParamValidators, createInvitationValidators, collaborationController.createInvitation);

router.post('/:collaborationId/decline', isAuthenticated, idParamValidators, collaborationController.declineInvitation);

router.post('/:collaborationId/revoke', isAuthenticated, idParamValidators, collaborationController.revokeCollaboration);

router.put('/:collaborationId/permission', isAuthenticated, updatePermissionValidators, collaborationController.updatePermission);

module.exports = router;
