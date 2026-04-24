<template>
  <div class="my-courses">
    <div v-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="courses.length === 0" class="empty-state">
      <p>您还没有选择任何课程</p>
      <router-link to="/student/courses" class="btn btn-primary mt-20">
        去选课
      </router-link>
    </div>
    
    <div v-else>
      <div class="card mb-20">
        <div class="card-header">
          <span>我的课程表</span>
          <span class="text-secondary" style="font-size: 14px; font-weight: normal;">
            共 {{ courses.length }} 门课程
          </span>
        </div>
        <div class="card-body">
          <table class="table">
            <thead>
              <tr>
                <th>课程名称</th>
                <th>授课教师</th>
                <th>上课时间</th>
                <th>上课地点</th>
                <th>选课时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in courses" :key="item.id">
                <td>
                  <strong>{{ item.course_name }}</strong>
                </td>
                <td>{{ item.teacher_name }}</td>
                <td>
                  {{ getDayText(item.day_of_week) }} 
                  {{ item.start_time }} - {{ item.end_time }}
                </td>
                <td>{{ item.location }}</td>
                <td>{{ formatDate(item.selected_at) }}</td>
                <td>
                  <button 
                    class="btn btn-danger btn-small"
                    @click="handleDropCourse(item)"
                  >
                    退课
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- 课程时间表视图 -->
      <div class="card">
        <div class="card-header">课程时间安排</div>
        <div class="card-body">
          <div class="schedule-table">
            <div class="schedule-header">
              <div class="time-cell">时间</div>
              <div v-for="day in weekDays" :key="day" class="day-cell">
                {{ day }}
              </div>
            </div>
            <div v-for="timeSlot in timeSlots" :key="timeSlot.label" class="schedule-row">
              <div class="time-cell">{{ timeSlot.label }}</div>
              <div 
                v-for="day in 7" 
                :key="day" 
                class="day-cell"
              >
                <div 
                  v-for="course in getCoursesAtTime(day, timeSlot)" 
                  :key="course.id"
                  class="course-slot"
                  :style="{ backgroundColor: getCourseColor(course.course_id) }"
                >
                  <div class="course-slot-name">{{ course.course_name }}</div>
                  <div class="course-slot-info">{{ course.location }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 退课确认弹窗 -->
    <div v-if="showDropModal" class="modal-overlay" @click.self="showDropModal = false">
      <div class="modal">
        <div class="modal-header">
          <span>确认退课</span>
          <span class="modal-close" @click="showDropModal = false">&times;</span>
        </div>
        <div class="modal-body">
          <p>您确定要退选以下课程吗？</p>
          <div class="confirm-info" v-if="selectedCourse">
            <p><strong>课程名称:</strong> {{ selectedCourse.course_name }}</p>
            <p><strong>授课教师:</strong> {{ selectedCourse.teacher_name }}</p>
            <p><strong>上课时间:</strong> {{ getDayText(selectedCourse.day_of_week) }} {{ selectedCourse.start_time }} - {{ selectedCourse.end_time }}</p>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-default" @click="showDropModal = false">取消</button>
          <button 
            class="btn btn-danger" 
            :disabled="dropping"
            @click="confirmDrop"
          >
            {{ dropping ? '退课中...' : '确认退课' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../store/user'
import { api } from '../../utils/api'

const userStore = useUserStore()
const courses = ref([])
const loading = ref(true)
const showDropModal = ref(false)
const selectedCourse = ref(null)
const dropping = ref(false)

const weekDays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
const timeSlots = [
  { label: '08:00-09:40', start: '08:00', end: '09:40' },
  { label: '10:00-11:40', start: '10:00', end: '11:40' },
  { label: '14:00-15:40', start: '14:00', end: '15:40' },
  { label: '16:00-17:40', start: '16:00', end: '17:40' },
  { label: '19:00-20:40', start: '19:00', end: '20:40' }
]

const courseColors = [
  '#667eea', '#f093fb', '#4facfe', '#43e97b', '#fa709a',
  '#fee140', '#30cfd0', '#a8edea', '#f5576c', '#4d5bf9'
]
const colorMap = {}

const getDayText = (day) => {
  const days = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return days[day] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getCourseColor = (courseId) => {
  if (!colorMap[courseId]) {
    const index = Object.keys(colorMap).length % courseColors.length
    colorMap[courseId] = courseColors[index]
  }
  return colorMap[courseId]
}

const timeToMinutes = (time) => {
  const [hours, minutes] = time.split(':').map(Number)
  return hours * 60 + minutes
}

const getCoursesAtTime = (day, timeSlot) => {
  return courses.value.filter(course => {
    if (course.day_of_week !== day) return false
    const courseStart = timeToMinutes(course.start_time)
    const courseEnd = timeToMinutes(course.end_time)
    const slotStart = timeToMinutes(timeSlot.start)
    const slotEnd = timeToMinutes(timeSlot.end)
    return !(courseEnd <= slotStart || courseStart >= slotEnd)
  })
}

const loadCourses = async () => {
  loading.value = true
  try {
    const result = await api.getStudentSelections(userStore.user.value.id)
    if (result.success) {
      courses.value = result.selections
    }
  } catch (error) {
    console.error('加载我的课程失败:', error)
    showToast('加载课程失败', 'error')
  } finally {
    loading.value = false
  }
}

const handleDropCourse = (course) => {
  selectedCourse.value = course
  showDropModal.value = true
}

const confirmDrop = async () => {
  if (!selectedCourse.value) return
  
  dropping.value = true
  try {
    const result = await api.dropCourse(
      userStore.user.value.id,
      selectedCourse.value.course_id
    )
    
    if (result.success) {
      showToast(result.message, 'success')
      showDropModal.value = false
      loadCourses()
    } else {
      showToast(result.message, 'error')
    }
  } catch (error) {
    showToast('退课失败，请重试', 'error')
  } finally {
    dropping.value = false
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
})
</script>

<style scoped>
.my-courses {
  width: 100%;
}

.loading-state {
  text-align: center;
  padding: 60px;
  color: var(--text-placeholder);
}

.empty-state {
  text-align: center;
  padding: 60px;
  color: var(--text-placeholder);
}

.text-secondary {
  color: var(--text-secondary);
}

.mt-20 {
  margin-top: 20px;
}

.mb-20 {
  margin-bottom: 20px;
}

.schedule-table {
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  overflow: hidden;
}

.schedule-header {
  display: grid;
  grid-template-columns: 100px repeat(7, 1fr);
  background-color: var(--bg-color);
  border-bottom: 1px solid var(--border-color);
}

.schedule-row {
  display: grid;
  grid-template-columns: 100px repeat(7, 1fr);
  border-bottom: 1px solid var(--border-color);
  min-height: 80px;
}

.schedule-row:last-child {
  border-bottom: none;
}

.time-cell {
  padding: 10px;
  text-align: center;
  font-size: 12px;
  color: var(--text-secondary);
  border-right: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: center;
}

.day-cell {
  padding: 5px;
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.day-cell:last-child {
  border-right: none;
}

.schedule-header .day-cell {
  padding: 12px;
  text-align: center;
  font-weight: 600;
  color: var(--text-color);
}

.course-slot {
  padding: 6px 8px;
  border-radius: 4px;
  color: white;
  font-size: 11px;
  min-height: 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.course-slot-name {
  font-weight: 600;
  margin-bottom: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.course-slot-info {
  opacity: 0.9;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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
</style>
