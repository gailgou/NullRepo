<template>
  <div class="course-list">
    <div class="search-bar">
      <input 
        type="text" 
        v-model="searchKeyword" 
        class="form-input" 
        placeholder="搜索课程名称、教师、地点..."
        style="max-width: 300px;"
      />
    </div>
    
    <div v-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="filteredCourses.length === 0" class="empty-state">
      <p>暂无课程数据</p>
    </div>
    
    <div v-else class="course-grid">
      <div v-for="course in filteredCourses" :key="course.id" class="course-card">
        <div class="course-header">
          <h4 class="course-name">{{ course.name }}</h4>
          <span 
            class="badge" 
            :class="getStatusBadgeClass(course)"
          >
            {{ getStatusText(course) }}
          </span>
        </div>
        <div class="course-info">
          <div class="info-item">
            <span class="info-label">授课教师:</span>
            <span class="info-value">{{ course.teacher_name }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">上课时间:</span>
            <span class="info-value">{{ getDayText(course.day_of_week) }} {{ course.start_time }} - {{ course.end_time }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">上课地点:</span>
            <span class="info-value">{{ course.location }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">名额情况:</span>
            <span class="info-value">
              <span :class="course.remaining <= 5 ? 'text-warning' : ''">
                {{ course.enrolled }} / {{ course.capacity }}
              </span>
              <span v-if="course.remaining > 0" class="remaining-text">(剩余{{ course.remaining }}个名额)</span>
            </span>
          </div>
        </div>
        <div v-if="course.description" class="course-description">
          <p>{{ course.description }}</p>
        </div>
        <div class="course-footer">
          <button 
            class="btn btn-primary btn-small" 
            :disabled="!canSelectCourse(course)"
            @click="handleSelectCourse(course)"
          >
            {{ getSelectButtonText(course) }}
          </button>
        </div>
      </div>
    </div>

    <!-- 选课确认弹窗 -->
    <div v-if="showConfirmModal" class="modal-overlay" @click.self="showConfirmModal = false">
      <div class="modal">
        <div class="modal-header">
          <span>确认选课</span>
          <span class="modal-close" @click="showConfirmModal = false">&times;</span>
        </div>
        <div class="modal-body">
          <p>您确定要选择以下课程吗？</p>
          <div class="confirm-info" v-if="selectedCourse">
            <p><strong>课程名称:</strong> {{ selectedCourse.name }}</p>
            <p><strong>授课教师:</strong> {{ selectedCourse.teacher_name }}</p>
            <p><strong>上课时间:</strong> {{ getDayText(selectedCourse.day_of_week) }} {{ selectedCourse.start_time }} - {{ selectedCourse.end_time }}</p>
            <p><strong>上课地点:</strong> {{ selectedCourse.location }}</p>
          </div>
          <p v-if="timeConflict" class="conflict-warning">
            ⚠️ 该课程与您已选课程存在时间冲突！
          </p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-default" @click="showConfirmModal = false">取消</button>
          <button 
            class="btn btn-primary" 
            :disabled="selecting || timeConflict"
            @click="confirmSelect"
          >
            {{ selecting ? '选课中...' : '确认选课' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../../store/user'

const userStore = useUserStore()
const courses = ref([])
const myCourseIds = ref([])
const searchKeyword = ref('')
const loading = ref(true)
const showConfirmModal = ref(false)
const selectedCourse = ref(null)
const timeConflict = ref(false)
const selecting = ref(false)

const filteredCourses = computed(() => {
  if (!searchKeyword.value) {
    return courses.value
  }
  const keyword = searchKeyword.value.toLowerCase()
  return courses.value.filter(course => 
    course.name.toLowerCase().includes(keyword) ||
    course.teacher_name.toLowerCase().includes(keyword) ||
    course.location.toLowerCase().includes(keyword)
  )
})

const getDayText = (day) => {
  const days = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return days[day] || ''
}

const getStatusBadgeClass = (course) => {
  if (course.is_locked || course.enrolled >= course.capacity) {
    return 'badge-danger'
  }
  if (course.remaining <= 5) {
    return 'badge-warning'
  }
  return 'badge-success'
}

const getStatusText = (course) => {
  if (myCourseIds.value.includes(course.id)) {
    return '已选'
  }
  if (course.is_locked) {
    return '已锁定'
  }
  if (course.enrolled >= course.capacity) {
    return '已满员'
  }
  if (course.remaining <= 5) {
    return '名额紧张'
  }
  return '可选'
}

const canSelectCourse = (course) => {
  if (myCourseIds.value.includes(course.id)) return false
  if (course.is_locked) return false
  if (course.enrolled >= course.capacity) return false
  return true
}

const getSelectButtonText = (course) => {
  if (myCourseIds.value.includes(course.id)) {
    return '已选择'
  }
  if (course.is_locked) {
    return '已锁定'
  }
  if (course.enrolled >= course.capacity) {
    return '已满员'
  }
  return '选择课程'
}

const loadCourses = async () => {
  loading.value = true
  try {
    const result = await window.electronAPI.getAllCourses()
    if (result.success) {
      courses.value = result.courses
    }
  } catch (error) {
    console.error('加载课程失败:', error)
    showToast('加载课程失败', 'error')
  } finally {
    loading.value = false
  }
}

const loadMyCourses = async () => {
  try {
    const result = await window.electronAPI.getStudentSelections(userStore.user.value.id)
    if (result.success) {
      myCourseIds.value = result.selections.map(s => s.course_id)
    }
  } catch (error) {
    console.error('加载我的课程失败:', error)
  }
}

const handleSelectCourse = async (course) => {
  selectedCourse.value = course
  timeConflict.value = false
  showConfirmModal.value = true
  
  // 检查时间冲突
  try {
    const result = await window.electronAPI.checkConflict(userStore.user.value.id, course.id)
    if (result.success) {
      timeConflict.value = result.hasConflict
    }
  } catch (error) {
    console.error('检查时间冲突失败:', error)
  }
}

const confirmSelect = async () => {
  if (!selectedCourse.value) return
  
  selecting.value = true
  try {
    const result = await window.electronAPI.selectCourse(
      userStore.user.value.id,
      selectedCourse.value.id
    )
    
    if (result.success) {
      showToast(result.message, 'success')
      showConfirmModal.value = false
      loadCourses()
      loadMyCourses()
    } else {
      showToast(result.message, 'error')
    }
  } catch (error) {
    showToast('选课失败，请重试', 'error')
  } finally {
    selecting.value = false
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
  loadCourses()
  loadMyCourses()
})
</script>

<style scoped>
.course-list {
  width: 100%;
}

.search-bar {
  margin-bottom: 20px;
}

.loading-state {
  text-align: center;
  padding: 60px;
  color: var(--text-placeholder);
}

.course-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.course-card {
  background-color: var(--white);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.course-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.course-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: var(--white);
}

.course-name {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
}

.course-info {
  padding: 16px 20px;
}

.info-item {
  display: flex;
  margin-bottom: 8px;
  font-size: 14px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-label {
  color: var(--text-secondary);
  min-width: 70px;
}

.info-value {
  color: var(--text-color);
  flex: 1;
}

.remaining-text {
  color: var(--text-secondary);
  font-size: 12px;
  margin-left: 4px;
}

.text-warning {
  color: var(--warning-color);
  font-weight: 600;
}

.course-description {
  padding: 0 20px 16px;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.course-footer {
  padding: 12px 20px 16px;
  border-top: 1px solid var(--border-color);
}

.confirm-info {
  background-color: var(--bg-color);
  padding: 16px;
  border-radius: var(--radius);
  margin-top: 12px;
}

.confirm-info p {
  margin-bottom: 8px;
  font-size: 14px;
}

.confirm-info p:last-child {
  margin-bottom: 0;
}

.conflict-warning {
  margin-top: 12px;
  padding: 12px;
  background-color: #fef0f0;
  color: var(--danger-color);
  border-radius: var(--radius);
  font-size: 14px;
}
</style>
