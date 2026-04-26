function calculateDistance(lat1, lon1, lat2, lon2) {
  const R = 6371000;
  const dLat = toRadians(lat2 - lat1);
  const dLon = toRadians(lon2 - lon1);
  
  const a = 
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRadians(lat1)) * Math.cos(toRadians(lat2)) * 
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
  
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  const distance = R * c;
  
  return distance;
}

function toRadians(degrees) {
  return degrees * (Math.PI / 180);
}

function isWithinRadius(lat1, lon1, lat2, lon2, radius) {
  const distance = calculateDistance(lat1, lon1, lat2, lon2);
  return distance <= radius;
}

function getClosestLocation(userLat, userLon, locations) {
  if (!locations || locations.length === 0) {
    return null;
  }
  
  let closest = null;
  let minDistance = Infinity;
  
  for (const location of locations) {
    if (!location.isActive) continue;
    
    const distance = calculateDistance(
      userLat, userLon, 
      location.latitude, location.longitude
    );
    
    if (distance < minDistance) {
      minDistance = distance;
      closest = {
        ...location.toObject(),
        distance: distance
      };
    }
  }
  
  return closest;
}

module.exports = {
  calculateDistance,
  isWithinRadius,
  getClosestLocation
};
