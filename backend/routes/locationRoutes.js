const express = require('express');
const { authenticateToken, authorizeRoles } = require('../middleware/auth');
const locationController = require('../controllers/locationController');

const router = express.Router();

router.get(
  '/',
  authenticateToken,
  locationController.getAllLocations
);

router.get(
  '/:id',
  authenticateToken,
  locationController.getLocationById
);

router.post(
  '/',
  authenticateToken,
  authorizeRoles('admin'),
  locationController.createLocation
);

router.put(
  '/:id',
  authenticateToken,
  authorizeRoles('admin'),
  locationController.updateLocation
);

router.delete(
  '/:id',
  authenticateToken,
  authorizeRoles('admin'),
  locationController.deleteLocation
);

module.exports = router;
