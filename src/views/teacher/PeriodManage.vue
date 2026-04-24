<template>
  <div class="period-manage">
    <div class="card">
      <div class="card-header">选课周期管理</div>
      <div class="card-body">
        <div v-if="loading" class="loading-state">
          <p>加载中...</p>
        </div>
        
        <div v-else>
          <div v-if="currentPeriod" class="current-period">
            <h4>当前选课周期</h4>
            <div class="period-info">
              <div class="info-row">
                <span class="info-label">开始日期:</span>
                <span class="info-value">{{ currentPeriod.start_date }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">结束日期:</span>
                <span class="info-value">{{ currentPeriod.end_date }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">状态:</span>
                <span class="badge" :class="isPeriodActive ? 'badge-success' : 'badge-danger'">
                  {{ isPeriodActive ? '选课进行中' : '选课已结束' }}
                </span>
              </div>
              <div class="info-row">
                <span class="info-label">说明:</span>
                <span class="info-value text-secondary">
                  {{ getPeriodDescription() }}
                </span>
              </div>
            </div>
          </div>

          <div v-else class="empty-state">
            <p>暂无选课周期配置</p>
          </div>

          <div class="update-section">
            <h4>设置新的选课周期</h4>
            <form @submit.prevent="handleUpdatePeriod" class="update-form">
              <div class="form-row">
                <div class="form-group" style="flex: 1;">
                  <label class="form-label">开始日期 *</label>
                  <input 
                    type="date" 
                    v-model="periodForm.start_date" 
                    class="form-input"
                    required
                  />
                </div>
                <div class="form-group" style="flex: 1;">
                  <label class="form-label">结束日期 *</label>
                  <input 
                    type="date" 
                    v-model="periodForm.end_date" 
                    class="form-input"
                    required
                  />
                </div>
              </div>
              <div class="form-actions">
                <button type="submit" class="btn btn-primary" :disabled="submitting">
                  {{ submitting ? '保存中...' : '保存选课周期' }}
                </button>
              </div>
            </form>
          </div>

          <div class="tips-section">
            <h4>使用说明</h4>
            <ul class="tips-list">
              <li>
                <span class="tip-icon">📅</span>
                <span>选课周期决定了学生是否可以进行选课和退课操作</span>
              </li>
              <li>
                <span class="tip-icon">✅</span>
                <span>只有在选课周期内，学生才能选择或退选课程</span>
              </li>
              <li>
                <span class="tip-icon">🔒</span>
                <span>选课周期结束后，学生将无法进行选课和退课操作</span>
              </li>
              <li>
                <span class="tip-icon">⚠️</span>
                <span>设置新的选课周期会覆盖当前的周期设置</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../../utils/api'

const loading = ref(true)
const submitting = ref(false)
const currentPeriod = ref(null)

const periodForm = ref({
  start_date: '',
  end_date: ''
})

const isPeriodActive = computed(() => {
  if (!currentPeriod.value) return false
  const today = new Date().toISOString().split('T')[0]
  return currentPeriod.value.is_active && 
         today >= currentPeriod.value.start_date && 
         today <= currentPeriod.value.end_date
})

const getPeriodDescription = () => {
  if (!currentPeriod.value) return ''
  const today = new Date().toISOString().split('T')[0]
  const startDate = currentPeriod.value.start_date
  const endDate = currentPeriod.value.end_date
  
  if (today < startDate) {
    return '选课尚未开始，请等待选课周期开始'
  } else if (today > endDate) {
    return '选课周期已结束，学生无法进行选课操作'
  } else {
    return '当前正处于选课周期内，学生可以正常选课和退课'
  }
}

const loadCurrentPeriod = async () => {
  loading.value = true
  try {
    const result = await api.getCurrentPeriod()
    if (result.success && result.period) {
      currentPeriod.value = result.period
      // 设置表单默认值
      periodForm.value.start_date = result.period.start_date
      periodForm.value.end_date = result.period.end_date
    } else {
      // 设置默认日期（本月1日到月底）
      const today = new Date()
      const startDate = new Date(today.getFullYear(), today.getMonth(), 1)
      const endDate = new Date(today.getFullYear(), today.getMonth() + 1, 0)
      
      periodForm.value.start_date = startDate.toISOString().split('T')[0]
      periodForm.value.end_date = endDate.toISOString().split('T')[0]
    }
  } catch (error) {
    console.error('加载选课周期失败:', error)
    showToast('加载选课周期失败', 'error')
  } finally {
    loading.value = false
  }
}

const handleUpdatePeriod = async () => {
  if (!periodForm.value.start_date || !periodForm.value.end_date) {
    showToast('请填写完整的日期', 'error')
    return
  }

  if (periodForm.value.start_date > periodForm.value.end_date) {
    showToast('开始日期不能晚于结束日期', 'error')
    return
  }

  submitting.value = true
  try {
    const result = await api.updatePeriod(periodForm.value)
    if (result.success) {
      showToast('选课周期设置成功', 'success')
      loadCurrentPeriod()
    } else {
      showToast(result.message || '设置失败', 'error')
    }
  } catch (error) {
    showToast('设置失败，请重试', 'error')
  } finally {
    submitting.value = false
  }
}

const showToast = (message, type) => {
  const existingToast = document.querySelector('.toast')
  if (existingToast) {
    existingToast.remove()
  }

  const toast = document.createElement('div')
  toast.className = `toast toast-${type}`
  toast.textContent = message
  document.body.appendChild(toast)

  setTimeout(() => {
    toast.remove()
  }, 3000)
}

onMounted(() => {
  loadCurrentPeriod()
})
</script>

<style scoped>
.period-manage {
  width: 100%;
}

.loading-state {
  text-align: center;
  padding: 60px;
  color: var(--text-placeholder);
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--text-placeholder);
}

.current-period {
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px dashed var(--border-color);
}

.current-period h4 {
  font-size: 16px;
  color: var(--text-color);
  margin-bottom: 16px;
}

.period-info {
  background-color: var(--bg-color);
  padding: 20px;
  border-radius: var(--radius);
}

.info-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.info-row:last-child {
  margin-bottom: 0;
}

.info-label {
  min-width: 80px;
  font-size: 14px;
  color: var(--text-secondary);
}

.info-value {
  font-size: 14px;
  color: var(--text-color);
}

.text-secondary {
  color: var(--text-secondary);
}

.update-section {
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px dashed var(--border-color);
}

.update-section h4 {
  font-size: 16px;
  color: var(--text-color);
  margin-bottom: 16px;
}

.update-form {
  max-width: 500px;
}

.form-row {
  display: flex;
  gap: 16px;
}

.form-actions {
  margin-top: 20px;
}

.tips-section h4 {
  font-size: 16px;
  color: var(--text-color);
  margin-bottom: 16px;
}

.tips-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.tips-list li {
  display: flex;
  align-items: flex-start;
  margin-bottom: 12px;
  font-size: 14px;
  color: var(--text-secondary);
}

.tips-list li:last-child {
  margin-bottom: 0;
}

.tip-icon {
  margin-right: 10px;
  font-size: 16px;
}
</style>
