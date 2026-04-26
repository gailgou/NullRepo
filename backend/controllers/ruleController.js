const AttendanceRule = require('../models/AttendanceRule');

const createRule = async (req, res) => {
  try {
    const {
      name,
      description,
      workDays,
      morningShiftStart,
      morningShiftEnd,
      afternoonShiftStart,
      afternoonShiftEnd,
      lateThreshold,
      earlyLeaveThreshold,
      absentThreshold,
      workHoursPerDay,
      isDefault
    } = req.body;

    if (!name) {
      return res.status(400).json({ 
        message: '请输入规则名称' 
      });
    }

    if (isDefault) {
      await AttendanceRule.updateMany(
        { isDefault: true },
        { isDefault: false }
      );
    }

    const rule = new AttendanceRule({
      name,
      description: description || '',
      workDays: workDays || [1, 2, 3, 4, 5],
      morningShiftStart: morningShiftStart || '09:00',
      morningShiftEnd: morningShiftEnd || '12:00',
      afternoonShiftStart: afternoonShiftStart || '13:30',
      afternoonShiftEnd: afternoonShiftEnd || '18:00',
      lateThreshold: lateThreshold !== undefined ? lateThreshold : 5,
      earlyLeaveThreshold: earlyLeaveThreshold !== undefined ? earlyLeaveThreshold : 5,
      absentThreshold: absentThreshold !== undefined ? absentThreshold : 30,
      workHoursPerDay: workHoursPerDay || 7.5,
      isDefault: isDefault || false
    });

    await rule.save();

    res.status(201).json({
      message: '考勤规则创建成功',
      rule
    });
  } catch (error) {
    res.status(500).json({ 
      message: '创建考勤规则失败', 
      error: error.message 
    });
  }
};

const updateRule = async (req, res) => {
  try {
    const { id } = req.params;
    const {
      name,
      description,
      workDays,
      morningShiftStart,
      morningShiftEnd,
      afternoonShiftStart,
      afternoonShiftEnd,
      lateThreshold,
      earlyLeaveThreshold,
      absentThreshold,
      workHoursPerDay,
      isActive,
      isDefault
    } = req.body;

    const updateData = {};
    if (name) updateData.name = name;
    if (description !== undefined) updateData.description = description;
    if (workDays) updateData.workDays = workDays;
    if (morningShiftStart) updateData.morningShiftStart = morningShiftStart;
    if (morningShiftEnd) updateData.morningShiftEnd = morningShiftEnd;
    if (afternoonShiftStart) updateData.afternoonShiftStart = afternoonShiftStart;
    if (afternoonShiftEnd) updateData.afternoonShiftEnd = afternoonShiftEnd;
    if (lateThreshold !== undefined) updateData.lateThreshold = lateThreshold;
    if (earlyLeaveThreshold !== undefined) updateData.earlyLeaveThreshold = earlyLeaveThreshold;
    if (absentThreshold !== undefined) updateData.absentThreshold = absentThreshold;
    if (workHoursPerDay !== undefined) updateData.workHoursPerDay = workHoursPerDay;
    if (isActive !== undefined) updateData.isActive = isActive;

    if (isDefault) {
      await AttendanceRule.updateMany(
        { isDefault: true },
        { isDefault: false }
      );
      updateData.isDefault = true;
    }

    const updatedRule = await AttendanceRule.findByIdAndUpdate(
      id,
      updateData,
      { new: true, runValidators: true }
    );

    if (!updatedRule) {
      return res.status(404).json({ 
        message: '考勤规则不存在' 
      });
    }

    res.json({
      message: '考勤规则更新成功',
      rule: updatedRule
    });
  } catch (error) {
    res.status(500).json({ 
      message: '更新考勤规则失败', 
      error: error.message 
    });
  }
};

const deleteRule = async (req, res) => {
  try {
    const { id } = req.params;

    const rule = await AttendanceRule.findById(id);
    
    if (!rule) {
      return res.status(404).json({ 
        message: '考勤规则不存在' 
      });
    }

    if (rule.isDefault) {
      return res.status(400).json({ 
        message: '无法删除默认考勤规则，请先设置其他规则为默认' 
      });
    }

    await AttendanceRule.findByIdAndDelete(id);

    res.json({
      message: '考勤规则删除成功'
    });
  } catch (error) {
    res.status(500).json({ 
      message: '删除考勤规则失败', 
      error: error.message 
    });
  }
};

const getRuleById = async (req, res) => {
  try {
    const { id } = req.params;

    const rule = await AttendanceRule.findById(id);

    if (!rule) {
      return res.status(404).json({ 
        message: '考勤规则不存在' 
      });
    }

    res.json({
      rule
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取考勤规则失败', 
      error: error.message 
    });
  }
};

const getAllRules = async (req, res) => {
  try {
    const { isActive } = req.query;
    
    const query = {};
    if (isActive !== undefined) {
      query.isActive = isActive === 'true';
    }

    const rules = await AttendanceRule.find(query)
      .sort({ isDefault: -1, isActive: -1, createdAt: -1 });

    res.json({
      rules
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取考勤规则列表失败', 
      error: error.message 
    });
  }
};

const getDefaultRule = async (req, res) => {
  try {
    const rule = await AttendanceRule.findOne({ isDefault: true, isActive: true }) || 
                 await AttendanceRule.findOne({ isActive: true });

    if (!rule) {
      return res.status(404).json({ 
        message: '未找到可用的考勤规则' 
      });
    }

    res.json({
      rule
    });
  } catch (error) {
    res.status(500).json({ 
      message: '获取默认考勤规则失败', 
      error: error.message 
    });
  }
};

module.exports = {
  createRule,
  updateRule,
  deleteRule,
  getRuleById,
  getAllRules,
  getDefaultRule
};
