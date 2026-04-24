<template>
  <div class="course-manage">
    <div class="action-bar">
      <button class="btn btn-primary" @click="openCreateModal">
        + 新增课程
      </button>
    </div>

    <div v-if="loading" class="loading-state">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="courses.length === 0" class="empty-state">
      <p>暂无课程，请点击上方按钮添加课程</p>
    </div>
    
    <div v-else class="card">
      <div class="card-header">课程列表</div>
      <div class="card-body">
        <table class="table">
          <thead>
            <tr>
              <th>课程名称</th>
              <th>上课时间</th>
              <th>上课地点</th>
              <th>容量</th>
              <th>已选人数</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="course in courses" :key="course.id">
              <td>
                <strong>{{ course.name }}</strong>
              </td>
              <td>
                {{ getDayText(course.day_of_week) }} 
                {{ course.start_time }} - {{ course.end_time }}
              </td>
              <td>{{ course.location }}</td>
              <td>{{ course.capacity }}</td>
              <td>
                <span :class="course.enrolled >= course.capacity ? 'text-danger' : ''">
                  {{ course.enrolled }}
                </span>
              </td>
              <td>
                <span 
                  class="badge" 
                  :class="course.is_locked || course.enrolled >= course.capacity ? 'badge-danger' : 'badge-success'"
                >
                  {{ course.is_locked ? '已锁定' : (course.enrolled >= course.capacity ? '已满员' : '可选') }}
                </span>
              </td>
              <td>
                <div class="action-buttons">
                  <button 
                    class="btn btn-primary btn-small"
                    @click="openEditModal(course)"
                  >
                    编辑
                  </button>
                  <button 
                    class="btn btn-info btn-small"
                    @click="viewSelections(course)"
                  >
                    选课情况
                  </button>
                  <button 
                    class="btn btn-danger btn-small"
                    @click="handleDeleteCourse(course)"
                  >
                    删除
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 新增/编辑课程弹窗 -->
    <div v-if="showCourseModal" class="modal-overlay" @click.self="showCourseModal = false">
      <div class="modal" style="min-width: 500px;">
        <div class="modal-header">
          <span>{{ isEdit ? '编辑课程' : '新增课程' }}</span>
          <span class="modal-close" @click="showCourseModal = false">&times;</span>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleSubmit">
            <div class="form-group">
              <label class="form-label">课程名称 *</label>
              <input 
                type="text" 
                v-model="courseForm.name" 
                class="form-input" 
                placeholder="请输入课程名称"
                required
              />
            </div>
            <div class="form-row">
              <div class="form-group" style="flex: 1;">
                <label class="form-label">星期 *</label>
                <select v-model="courseForm.day_of_week" class="form-select" required>
                  <option value="1">周一</option>
                  <option value="2">周二</option>
                  <option value="3">周三</option>
                  <option value="4">周四</option>
                  <option value="5">周五</option>
                  <option value="6">周六</option>
                  <option value="7">周日</option>
                </select>
              </div>
              <div class="form-group" style="flex: 1;">
                <label class="form-label">开始时间 *</label>
                <input 
                  type="time" 
                  v-model="courseForm.start_time" 
                  class="form-input"
                  required
                />
              </div>
              <div class="form-group" style="flex: 1;">
                <label class="form-label">结束时间 *</label>
                <input 
                  type="time" 
                  v-model="courseForm.end_time" 
                  class="form-input"
                  required
                />
              </div>
            </div>
            <div class="form-row">
              <div class="form-group" style="flex: 1;">
                <label class="form-label">上课地点 *</label>
                <input 
                  type="text" 
                  v-model="courseForm.location" 
                  class="form-input" 
                  placeholder="请输入上课地点"
                  required
                />
              </div>
              <div class="form-group" style="flex: 1;">
                <label class="form-label">课程容量 *</label>
                <input 
                  type="number" 
                  v-model.number="courseForm.capacity" 
                  class="form-input" 
                  placeholder="请输入课程容量"
                  min="1"
                  required
                />
              </div>
            </div>
            <div class="form-group">
              <label class="form-label">课程描述</label>
              <textarea 
                v-model="courseForm.description" 
                class="form-input" 
                rows="3"
                placeholder="请输入课程描述（可选）"
                style="resize: vertical;"
              ></textarea>
            </div>
            <div class="modal-footer" style="padding: 0; margin-top: 20px;">
              <button type="button" class="btn btn-default" @click="showCourseModal = false">取消</button>
              <button type="submit" class="btn btn-primary" :disabled="submitting">
                {{ submitting ? '提交中...' : (isEdit ? '保存修改' : '创建课程') }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- 选课情况弹窗 -->
    <div v-if="showSelectionModal" class="modal-overlay" @click.self="showSelectionModal = false">
      <div class="modal" style="min-width: 600px;">
        <div class="modal-header">
          <span>选课情况 - {{ currentCourse?.name }}</span>
          <span class="modal-close" @click="showSelectionModal = false">&times;</span>
        </div>
        <div class="modal-body">
          <div v-if="loadingSelections" class="loading-state">
            <p>加载中...</p>
          </div>
          <div v-else-if="courseSelections.length === 0" class="empty-state">
            <p>暂无学生选择此课程</p>
          </div>
          <div v-else>
            <div class="selection-stats">
              <span>已选人数: <strong>{{ courseSelections.length }}</strong> 人</span>
            </div>
            <table class="table">
              <thead>
                <tr>
                  <th>学号</th>
                  <th>姓名</th>
                  <th>选课时间</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="selection in courseSelections" :key="selection.id">
                  <td>{{ selection.username }}</td>
                  <td>{{ selection.student_name }}</td>
                  <td>{{ formatDate(selection.selected_at) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- 删除确认弹窗 -->
    <div v-if="showDeleteModal" class="modal-overlay" @click.self="showDeleteModal = false">
      <div class="modal">
        <div class="modal-header">
          <span>确认删除</span>
          <span class="modal-close" @click="showDeleteModal = false">&times;</span>
        </div>
        <div class="modal-body">
          <p>您确定要删除课程 <strong>{{ currentCourse?.name }}</strong> 吗？</p>
          <p style="color: var(--danger-color); font-size: 13px; margin-top: 10px;">
            ⚠️ 此操作将同时删除该课程的所有选课记录，且无法恢复！
          </p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-default" @click="showDeleteModal = false">取消</button>
          <button class="btn btn-danger" :disabled="deleting" @click="confirmDelete">
            {{ deleting ? '删除中...' : '确认删除' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useUserStore } from '../../store/user'

const userStore = useUserStore()
const courses = ref([])
const loading = ref(true)
const submitting = ref(false)
const deleting = ref(false)
const loadingSelections = ref(false)

const showCourseModal = ref(false)
const showSelectionModal = ref(false)
const showDeleteModal = ref(false)

const isEdit = ref(false)
const currentCourse = ref(null)
const courseSelections = ref([])

const courseForm = ref({
  name: '',
  day_of_week: 1,
  start_time: '08:00',
  end_time: '09:40',
  location: '',
  capacity: 30,
  description: ''
})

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

const loadCourses = async () => {
  loading.value = true
  try {
    const result = await window.electronAPI.getCoursesByTeacher(userStore.user.value.id)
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

const openCreateModal = () => {
  isEdit.value = false
  currentCourse.value = null
  courseForm.value = {
    name: '',
    day_of_week: 1,
    start_time: '08:00',
    end_time: '09:40',
    location: '',
    capacity: 30,
    description: ''
  }
  showCourseModal.value = true
}

const openEditModal = (course) => {
  isEdit.value = true
  currentCourse.value = course
  courseForm.value = {
    id: course.id,
    name: course.name,
    day_of_week: course.day_of_week,
    start_time: course.start_time,
    end_time: course.end_time,
    location: course.location,
    capacity: course.capacity,
    description: course.description || ''
  }
  showCourseModal.value = true
}

const handleSubmit = async () => {
  if (!courseForm.value.name || !courseForm.value.location) {
    showToast('请填写必填项', 'error')
    return
  }

  submitting.value = true
  try {
    const courseData = {
      ...courseForm.value,
      teacher_id: userStore.user.value.id,
      teacher_name: userStore.user.value.name
    }

    let result
    if (isEdit.value) {
      result = await window.electronAPI.updateCourse(courseData)
    } else {
      result = await window.electronAPI.createCourse(courseData)
    }

    if (result.success) {
      showToast(isEdit.value ? '修改成功' : '创建成功', 'success')
      showCourseModal.value = false
      loadCourses()
    } else {
      showToast(result.message || '操作失败', 'error')
    }
  } catch (error) {
    showToast('操作失败，请重试', 'error')
  } finally {
    submitting.value = false
  }
}

const handleDeleteCourse = (course) => {
  currentCourse.value = course
  showDeleteModal.value = true
}

const confirmDelete = async () => {
  if (!currentCourse.value) return

  deleting.value = true
  try {
    const result = await window.electronAPI.deleteCourse(currentCourse.value.id)
    if (result.success) {
      showToast('删除成功', 'success')
      showDeleteModal.value = false
      loadCourses()
    } else {
      showToast(result.message || '删除失败', 'error')
    }
  } catch (error) {
    showToast('删除失败，请重试', 'error')
  } finally {
    deleting.value = false
  }
}

const viewSelections = async (course) => {
  currentCourse.value = course
  showSelectionModal.value = true
  courseSelections.value = []
  loadingSelections.value = true

  try {
    const result = await window.electronAPI.getCourseSelections(course.id)
    if (result.success) {
      courseSelections.value = result.selections
    }
  } catch (error) {
    console.error('加载选课情况失败:', error)
    showToast('加载选课情况失败', 'error')
  } finally {
    loadingSelections.value = false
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
.course-manage {
  width: 100%;
}

.action-bar {
  margin-bottom: 20px;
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

.action-buttons {
  display: flex;
  gap: 8px;
}

.text-danger {
  color: var(--danger-color);
  font-weight: 600;
}

.form-row {
  display: flex;
  gap: 16px;
}

.selection-stats {
  margin-bottom: 16px;
  padding: 10px 16px;
  background-color: var(--bg-color);
  border-radius: var(--radius);
  font-size: 14px;
  color: var(--text-secondary);
}
</style>
