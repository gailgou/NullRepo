const Location = require('../models/Location');

const createLocation = async (req, res) => {
  try {
    const { name, address, latitude, longitude, radius, description } = req.body;

    if (!name || !address || latitude === undefined || longitude === undefined) {
      return res.status(400).json({ 
        message: '请填写必要的位置信息' 
      });
    }

    if (latitude < -90 || latitude > 90) {
      return res.status(400).json({ 
        message: '纬度值必须在-90到90之间' 
      });
    }

    if (longitude < -180 || longitude > 180) {
      return res.status(400).json({ 
        message: '经度值必须在-180到180之间' 
      });
    }

    if (radius && (radius < 0 || radius > 10000)) {
      return res.status(400).json({ 
        message: '半径值必须在0到10000米之间' 
      });
    }

    const location = new Location({
      name,
      address,
      latitude: parseFloat(latitude),
      longitude: parseFloat(longitude),
      radius: radius || 1000,
      description: description || ''
    });

    await location.save();

    res.status(201).json({
      message: '打卡地点创建成功',
      location
    });
  } catch (error) {
    res.status(500).json({ 
      message: '创建打卡地点失败', 
      error: error.message 
    });
  }
};

const updateLocation = async (req, res) => {
  try {
    const { id } = req.params;
    const { name, address, latitude, longitude, radius, description, isActive } = req.body;

    const updateData = {};
    if (name) updateData.name = name;
    if (address) updateData.address = address;
    if (latitude !== undefined) updateData.latitude = parseFloat(latitude);
    if (longitude !== undefined) updateData.longitude = parseFloat(longitude);
    if (radius !== undefined) updateData.radius = radius;
    if (description !== undefined) updateData.description = description;
    if (isActive !== undefined) updateData.isActive = isActive;

    if (updateData.latitude !== undefined && 
        (updateData.latitude < -90 || updateData.latitude > 90)) {
      return res.status(400).json({ 
        message: '纬度值必须在-90到90之间' 
      });
    }

    if (updateData.longitude !== undefined && 
        (updateData.longitude < -180 || updateData.longitude > 180)) {
      return res.status(400).json({ 
        message: '经度值必须在-180到180之间' 
      });
    }

    if (updateData.radius !== undefined && 
        (updateData.radius < 0 || updateData.radius > 10000)) {
      return res.status(400).json({ 
        message: '半径值必须在0到10000米之间' 
      });
    }

    const updatedLocation = await Location.findByIdAndUpdate(
      id,
      updateData,
      { new: true, runValidators: true }
    );

    if (!updatedLocation) {
      return res.status(404).json({ 
        message: '打卡地点不存在' 
      });
    }

    res.json({
      message: '打卡地点更新成功',
      location: updatedLocation
    });
  } catch (error) {
    res.status(500).json({ 
      message: '更新打卡地点失败', 
      error: error.message 
    });
  }
};

const deleteLocation = async (req, res) => {
  try {
    const { id } = req.params;

    const deletedLocation = await Location.findByIdAndDelete(id);

    if (!deletedLocation) {
      return res.status(404).json({ 
        message: '打卡地点不存在' 
      });
    }

    res.json({
      message: '打卡地点删除成功',
      location: deletedLocation
    });
  } catch (error) {
    res.status(500).json({ 
      message: '删除打卡地点失败', 
      error: error.message 
    });
  }
};

const getLocationById = async (req, res) => {
  try {
    const { id } = req.params;

    const location = await Location.findById(id);

    if (!location) {
      return res.status(404).json({ 
        message: '打卡地点不存在' 
      });
    }

    res.json({
      location
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取打卡地点失败', 
      error: error.message 
    });
  }
};

const getAllLocations = async (req, res) => {
  try {
    const { isActive } = req.query;
    
    const query = {};
    if (isActive !== undefined) {
      query.isActive = isActive === 'true';
    }

    const locations = await Location.find(query)
      .sort({ isActive: -1, createdAt: -1 });

    res.json({
      locations
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取打卡地点列表失败', 
      error: error.message 
    });
  }
};

module.exports = {
  createLocation,
  updateLocation,
  deleteLocation,
  getLocationById,
  getAllLocations
};
