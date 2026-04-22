<template>
  <div class="teams-page">
    <div class="page-header">
      <h2>团队管理</h2>
      <button @click="showCreateModal = true" class="btn btn-primary">
        ➕ 创建团队
      </button>
    </div>
    
    <div v-if="userTeams.length === 0" class="empty-state">
      <div class="empty-icon">👥</div>
      <h3>还没有团队</h3>
      <p>创建一个新团队开始协作吧！</p>
      <button @click="showCreateModal = true" class="btn btn-primary">
        创建团队
      </button>
    </div>
    
    <div v-else class="teams-list">
      <div v-for="team in userTeams" :key="team.id" class="team-card">
        <div class="team-header">
          <div class="team-info">
            <h3>{{ team.name }}</h3>
            <p class="team-description">{{ team.description || '暂无描述' }}</p>
          </div>
          <div class="team-meta">
            <span class="team-owner" v-if="team.ownerId === currentUser?.id">
              👑 您是创建者
            </span>
            <span class="member-count">
              👥 {{ team.members.length + 1 }} 人
            </span>
          </div>
        </div>
        
        <div class="team-actions">
          <button 
            @click="selectTeam(team)" 
            class="btn btn-secondary"
            :class="{ active: currentTeam?.id === team.id }"
          >
            切换到此团队
          </button>
          <button 
            @click="openMemberModal(team)" 
            class="btn btn-secondary"
          >
            管理成员
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>创建新团队</h3>
          <button @click="showCreateModal = false" class="btn-close">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>团队名称</label>
            <input v-model="newTeam.name" type="text" placeholder="请输入团队名称" />
          </div>
          <div class="form-group">
            <label>团队描述</label>
            <textarea v-model="newTeam.description" placeholder="请输入团队描述（可选）" rows="3"></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="showCreateModal = false" class="btn btn-secondary">取消</button>
          <button @click="createTeam" class="btn btn-primary" :disabled="!newTeam.name">创建</button>
        </div>
      </div>
    </div>
    
    <div v-if="showMemberModal" class="modal-overlay modal-large" @click.self="showMemberModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3>管理成员 - {{ selectedTeamForMembers?.name }}</h3>
          <button @click="showMemberModal = false" class="btn-close">✕</button>
        </div>
        <div class="modal-body">
          <div class="members-section">
            <h4>当前成员</h4>
            <div class="members-list">
              <div class="member-item">
                <div class="member-info">
                  <span class="member-name">{{ getMemberName(selectedTeamForMembers?.ownerId) }}</span>
                  <span class="member-badge owner">创建者</span>
                </div>
              </div>
              <div v-for="member in selectedTeamForMembers?.members" :key="member.userId" class="member-item">
                <div class="member-info">
                  <span class="member-name">{{ getMemberName(member.userId) }}</span>
                  <span class="member-badge" :class="member.role">
                    {{ getRoleLabel(member.role) }}
                  </span>
                </div>
                <div class="member-actions">
                  <select v-model="member.role" @change="updateMemberRole(member.userId, member.role)" class="role-select">
                    <option value="admin">管理员</option>
                    <option value="member">成员</option>
                    <option value="viewer">查看者</option>
                  </select>
                  <button 
                    @click="removeMember(member.userId)" 
                    class="btn btn-danger btn-sm"
                  >
                    移除
                  </button>
                </div>
              </div>
            </div>
          </div>
          
          <div class="add-member-section">
            <h4>添加成员</h4>
            <div class="add-member-form">
              <select v-model="selectedUserToAdd" class="user-select">
                <option value="">选择用户</option>
                <option 
                  v-for="user in availableUsers" 
                  :key="user.id" 
                  :value="user.id"
                >
                  {{ user.displayName || user.username }}
                </option>
              </select>
              <select v-model="selectedRoleToAdd" class="role-select">
                <option value="admin">管理员</option>
                <option value="member">成员</option>
                <option value="viewer">查看者</option>
              </select>
              <button 
                @click="addMember" 
                class="btn btn-primary"
                :disabled="!selectedUserToAdd"
              >
                添加
              </button>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="showMemberModal = false" class="btn btn-secondary">关闭</button>
        </div>
      </div>
    </div>
    
    <div v-if="message" class="message" :class="messageType">
      {{ message }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { useTeamStore } from '@/stores/team';

const authStore = useAuthStore();
const teamStore = useTeamStore();

const currentUser = computed(() => authStore.currentUser);
const userTeams = computed(() => teamStore.userTeams);
const currentTeam = computed(() => teamStore.currentTeam);

const showCreateModal = ref(false);
const showMemberModal = ref(false);
const selectedTeamForMembers = ref(null);
const message = ref('');
const messageType = ref('success');

const newTeam = ref({
  name: '',
  description: '',
});

const selectedUserToAdd = ref('');
const selectedRoleToAdd = ref('member');

const allUsers = ref([]);

onMounted(async () => {
  await teamStore.loadTeams();
  await loadAllUsers();
});

const availableUsers = computed(() => {
  if (!selectedTeamForMembers.value) return [];
  const currentMembers = [
    selectedTeamForMembers.value.ownerId,
    ...selectedTeamForMembers.value.members.map(m => m.userId)
  ];
  return allUsers.value.filter(u => !currentMembers.includes(u.id) && u.id !== currentUser.value?.id);
});

const loadAllUsers = async () => {
  try {
    const result = await window.electronAPI.getAllUsers();
    if (result.success) {
      allUsers.value = result.users;
    }
  } catch (error) {
    console.error('加载用户列表失败:', error);
  }
};

const createTeam = async () => {
  if (!newTeam.value.name.trim()) {
    showMessage('请输入团队名称', 'error');
    return;
  }
  
  const result = await teamStore.createTeam(
    newTeam.value.name,
    newTeam.value.description,
    currentUser.value.id
  );
  
  if (result.success) {
    showMessage('团队创建成功！', 'success');
    showCreateModal.value = false;
    newTeam.value = { name: '', description: '' };
    await teamStore.loadTeams();
  } else {
    showMessage(result.message, 'error');
  }
};

const selectTeam = (team) => {
  teamStore.currentTeam = team;
  showMessage(`已切换到团队: ${team.name}`, 'success');
};

const openMemberModal = async (team) => {
  await loadAllUsers();
  selectedTeamForMembers.value = { ...team };
  showMemberModal.value = true;
};

const getMemberName = (userId) => {
  const user = allUsers.value.find(u => u.id === userId);
  return user ? (user.displayName || user.username) : '未知用户';
};

const getRoleLabel = (role) => {
  const labels = {
    owner: '创建者',
    admin: '管理员',
    member: '成员',
    viewer: '查看者',
  };
  return labels[role] || role;
};

const addMember = async () => {
  if (!selectedUserToAdd.value || !selectedTeamForMembers.value) return;
  
  const result = await teamStore.addMember(
    selectedTeamForMembers.value.id,
    selectedUserToAdd.value,
    selectedRoleToAdd.value,
    currentUser.value.id
  );
  
  if (result.success) {
    showMessage('成员添加成功！', 'success');
    selectedTeamForMembers.value = result.team;
    selectedUserToAdd.value = '';
    await teamStore.loadTeams();
  } else {
    showMessage(result.message, 'error');
  }
};

const updateMemberRole = async (userId, role) => {
  if (!selectedTeamForMembers.value) return;
  
  const result = await teamStore.updateMemberRole(
    selectedTeamForMembers.value.id,
    userId,
    role,
    currentUser.value.id
  );
  
  if (result.success) {
    showMessage('角色更新成功！', 'success');
    await teamStore.loadTeams();
  } else {
    showMessage(result.message, 'error');
  }
};

const removeMember = async (userId) => {
  if (!selectedTeamForMembers.value) return;
  
  const result = await teamStore.removeMember(
    selectedTeamForMembers.value.id,
    userId,
    currentUser.value.id
  );
  
  if (result.success) {
    showMessage('成员移除成功！', 'success');
    selectedTeamForMembers.value = result.team;
    await teamStore.loadTeams();
  } else {
    showMessage(result.message, 'error');
  }
};

const showMessage = (msg, type = 'success') => {
  message.value = msg;
  messageType.value = type;
  setTimeout(() => {
    message.value = '';
  }, 3000);
};
</script>

<style scoped>
.teams-page {
  max-width: 1000px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  color: #1f2937;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
  transform: translateY(-1px);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.btn-secondary.active {
  background: #dbeafe;
  color: #1d4ed8;
  border-color: #93c5fd;
}

.btn-danger {
  background: #fee2e2;
  color: #dc2626;
}

.btn-danger:hover {
  background: #fecaca;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  border: 2px dashed #e5e7eb;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  color: #374151;
}

.empty-state p {
  margin: 0 0 20px 0;
  color: #6b7280;
}

.teams-list {
  display: grid;
  gap: 16px;
}

.team-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
  transition: all 0.2s;
}

.team-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-color: #d1d5db;
}

.team-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.team-info h3 {
  margin: 0 0 4px 0;
  color: #1f2937;
  font-size: 18px;
}

.team-description {
  margin: 0;
  color: #6b7280;
  font-size: 14px;
}

.team-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.team-owner {
  background: #fef3c7;
  color: #92400e;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
}

.member-count {
  color: #6b7280;
  font-size: 13px;
}

.team-actions {
  display: flex;
  gap: 12px;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 12px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-large .modal {
  max-width: 600px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  margin: 0;
  color: #1f2937;
}

.btn-close {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  color: #6b7280;
  padding: 0;
  line-height: 1;
}

.btn-close:hover {
  color: #374151;
}

.modal-body {
  padding: 20px;
  overflow-y: auto;
  flex: 1;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #374151;
  font-weight: 500;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px;
  border-top: 1px solid #e5e7eb;
}

.members-section,
.add-member-section {
  margin-bottom: 24px;
}

.members-section:last-child,
.add-member-section:last-child {
  margin-bottom: 0;
}

.members-section h4,
.add-member-section h4 {
  margin: 0 0 12px 0;
  color: #374151;
  font-size: 14px;
}

.members-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.member-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
}

.member-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.member-name {
  font-weight: 500;
  color: #1f2937;
}

.member-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.member-badge.owner {
  background: #fef3c7;
  color: #92400e;
}

.member-badge.admin {
  background: #dbeafe;
  color: #1d4ed8;
}

.member-badge.member {
  background: #d1fae5;
  color: #065f46;
}

.member-badge.viewer {
  background: #e5e7eb;
  color: #374151;
}

.member-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.role-select,
.user-select {
  padding: 6px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}

.add-member-form {
  display: flex;
  gap: 12px;
}

.add-member-form select {
  flex: 1;
}

.message {
  position: fixed;
  top: 80px;
  right: 20px;
  padding: 12px 20px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 1001;
  animation: slideIn 0.3s ease;
}

.message.success {
  background: #d1fae5;
  color: #065f46;
  border: 1px solid #6ee7b7;
}

.message.error {
  background: #fee2e2;
  color: #dc2626;
  border: 1px solid #fca5a5;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(100px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}
</style>
