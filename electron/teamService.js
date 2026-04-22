const { v4: uuidv4 } = require('uuid');
const { readJsonFile, writeJsonFile } = require('./storage');
const { logAction, ACTION_TYPES, TARGET_TYPES, getUserById } = require('./logService');

const ROLES = {
  OWNER: 'owner',
  ADMIN: 'admin',
  MEMBER: 'member',
  VIEWER: 'viewer',
};

const PERMISSIONS = {
  owner: ['read', 'write', 'admin', 'delete'],
  admin: ['read', 'write', 'admin'],
  member: ['read', 'write'],
  viewer: ['read'],
};

function getTeams() {
  return readJsonFile('teams.json');
}

function createTeam(name, description, ownerId) {
  try {
    const teams = getTeams();
    const owner = getUserById(ownerId);
    
    if (!owner) {
      return { success: false, message: '用户不存在' };
    }
    
    const newTeam = {
      id: uuidv4(),
      name,
      description: description || '',
      ownerId,
      members: [],
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    
    teams.push(newTeam);
    writeJsonFile('teams.json', teams);
    
    logAction({
      operatorId: ownerId,
      operatorName: owner.displayName,
      action: ACTION_TYPES.TEAM_CREATE,
      targetType: TARGET_TYPES.TEAM,
      targetId: newTeam.id,
      targetName: newTeam.name,
      details: `创建团队: ${name}`,
    });
    
    return { success: true, team: newTeam };
  } catch (error) {
    console.error('创建团队失败:', error);
    return { success: false, message: '创建团队失败，请稍后重试' };
  }
}

function addTeamMember(teamId, userId, role, operatorId) {
  try {
    const teams = getTeams();
    const team = teams.find(t => t.id === teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'admin')) {
      return { success: false, message: '权限不足' };
    }
    
    const user = getUserById(userId);
    if (!user) {
      return { success: false, message: '用户不存在' };
    }
    
    const existingMember = team.members.find(m => m.userId === userId);
    if (existingMember) {
      return { success: false, message: '该用户已在团队中' };
    }
    
    if (team.ownerId === userId) {
      return { success: false, message: '团队创建者已自动拥有所有权限' };
    }
    
    const member = {
      userId,
      role: role || ROLES.MEMBER,
      joinedAt: new Date().toISOString(),
    };
    
    team.members.push(member);
    team.updatedAt = new Date().toISOString();
    writeJsonFile('teams.json', teams);
    
    const operator = getUserById(operatorId);
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TEAM_MEMBER_ADD,
      targetType: TARGET_TYPES.TEAM,
      targetId: teamId,
      targetName: team.name,
      details: `添加成员 ${user.displayName} 到团队，角色: ${role || ROLES.MEMBER}`,
    });
    
    return { success: true, team };
  } catch (error) {
    console.error('添加成员失败:', error);
    return { success: false, message: '添加成员失败，请稍后重试' };
  }
}

function updateMemberRole(teamId, userId, role, operatorId) {
  try {
    const teams = getTeams();
    const team = teams.find(t => t.id === teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'admin')) {
      return { success: false, message: '权限不足' };
    }
    
    if (team.ownerId === userId) {
      return { success: false, message: '团队创建者角色不可修改' };
    }
    
    const member = team.members.find(m => m.userId === userId);
    if (!member) {
      return { success: false, message: '该用户不在团队中' };
    }
    
    const oldRole = member.role;
    member.role = role;
    team.updatedAt = new Date().toISOString();
    writeJsonFile('teams.json', teams);
    
    const operator = getUserById(operatorId);
    const user = getUserById(userId);
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TEAM_MEMBER_UPDATE,
      targetType: TARGET_TYPES.TEAM,
      targetId: teamId,
      targetName: team.name,
      details: `修改成员 ${user.displayName} 的角色: ${oldRole} -> ${role}`,
    });
    
    return { success: true, team };
  } catch (error) {
    console.error('修改角色失败:', error);
    return { success: false, message: '修改角色失败，请稍后重试' };
  }
}

function removeTeamMember(teamId, userId, operatorId) {
  try {
    const teams = getTeams();
    const team = teams.find(t => t.id === teamId);
    
    if (!team) {
      return { success: false, message: '团队不存在' };
    }
    
    if (!hasPermission(team, operatorId, 'admin')) {
      return { success: false, message: '权限不足' };
    }
    
    if (team.ownerId === userId) {
      return { success: false, message: '团队创建者不可移除' };
    }
    
    const memberIndex = team.members.findIndex(m => m.userId === userId);
    if (memberIndex === -1) {
      return { success: false, message: '该用户不在团队中' };
    }
    
    const removedMember = team.members[memberIndex];
    team.members.splice(memberIndex, 1);
    team.updatedAt = new Date().toISOString();
    writeJsonFile('teams.json', teams);
    
    const operator = getUserById(operatorId);
    const user = getUserById(userId);
    logAction({
      operatorId,
      operatorName: operator.displayName,
      action: ACTION_TYPES.TEAM_MEMBER_REMOVE,
      targetType: TARGET_TYPES.TEAM,
      targetId: teamId,
      targetName: team.name,
      details: `从团队移除成员 ${user.displayName}，原角色: ${removedMember.role}`,
    });
    
    return { success: true, team };
  } catch (error) {
    console.error('移除成员失败:', error);
    return { success: false, message: '移除成员失败，请稍后重试' };
  }
}

function hasPermission(team, userId, permission) {
  if (team.ownerId === userId) {
    return true;
  }
  
  const member = team.members.find(m => m.userId === userId);
  if (!member) {
    return false;
  }
  
  const userPermissions = PERMISSIONS[member.role] || [];
  return userPermissions.includes(permission);
}

function getUserRole(team, userId) {
  if (team.ownerId === userId) {
    return ROLES.OWNER;
  }
  
  const member = team.members.find(m => m.userId === userId);
  return member ? member.role : null;
}

module.exports = {
  ROLES,
  PERMISSIONS,
  getTeams,
  createTeam,
  addTeamMember,
  updateMemberRole,
  removeTeamMember,
  hasPermission,
  getUserRole,
};
