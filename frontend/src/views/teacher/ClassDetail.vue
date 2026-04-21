<template>
  <div class="class-detail-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-button link @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
          <span>班级详情</span>
          <el-button type="primary" @click="saveClassInfo" :loading="saving">
            保存
          </el-button>
        </div>
      </template>
      
      <el-form :model="classInfo" :rules="classRules" ref="classFormRef" label-width="120px" style="max-width: 600px">
        <el-form-item label="班级名称" prop="name">
          <el-input v-model="classInfo.name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="班级描述" prop="description">
          <el-input
            v-model="classInfo.description"
            type="textarea"
            :rows="3"
            placeholder="请输入班级描述"
          />
        </el-form-item>
        <el-form-item label="学生人数">
          <el-tag type="info">{{ classInfo.students?.length || 0 }} 人</el-tag>
        </el-form-item>
        <el-form-item label="创建时间">
          {{ formatDateTime(classInfo.createdAt) }}
        </el-form-item>
      </el-form>
    </el-card>
    
    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>学生列表</span>
          <div class="header-actions">
            <el-button type="primary" link @click="showAddStudent = true">
              <el-icon><Plus /></el-icon>
              添加学生
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="classInfo.students" style="width: 100%" v-loading="loading" stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="studentId" label="学号" min-width="120" />
        <el-table-column prop="name" label="姓名" min-width="100" />
        <el-table-column label="性别" min-width="80">
          <template #default="scope">
            <el-tag :type="scope.row.gender === '男' ? 'primary' : 'danger'" size="small">
              {{ scope.row.gender }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="120">
          <template #default="scope">
            <el-button type="danger" link @click="removeStudent(scope.row)">
              <el-icon><Delete /></el-icon>
              移除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="classInfo.students?.length === 0" description="暂无学生" />
    </el-card>
    
    <el-dialog
      v-model="showAddStudent"
      title="添加学生"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="addStudentFormRef"
        :model="addStudentForm"
        :rules="addStudentRules"
        label-width="80px"
      >
        <el-form-item label="学号" prop="studentId">
          <el-input v-model="addStudentForm.studentId" placeholder="请输入学号" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="addStudentForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-radio-group v-model="addStudentForm.gender">
            <el-radio value="男">男</el-radio>
            <el-radio value="女">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="addStudentForm.username" placeholder="学生登录账号" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="addStudentForm.password" type="password" placeholder="初始密码" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddStudent = false">取消</el-button>
        <el-button type="primary" :loading="adding" @click="confirmAddStudent">
          确认添加
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { classApi, studentApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const route = useRoute()

const loading = ref(false)
const saving = ref(false)
const adding = ref(false)
const showAddStudent = ref(false)
const classFormRef = ref(null)
const addStudentFormRef = ref(null)

const classInfo = reactive({
  _id: '',
  name: '',
  description: '',
  students: []
})

const addStudentForm = reactive({
  studentId: '',
  name: '',
  gender: '男',
  username: '',
  password: '123456'
})

const classRules = {
  name: [
    { required: true, message: '请输入班级名称', trigger: 'blur' }
  ]
}

const addStudentRules = {
  studentId: [
    { required: true, message: '请输入学号', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ]
}

const formatDateTime = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-'
}

const loadClassDetail = async () => {
  loading.value = true
  try {
    const response = await classApi.getById(route.params.id)
    const data = response.data.class || {}
    classInfo._id = data._id
    classInfo.name = data.name
    classInfo.description = data.description
    classInfo.students = data.students || []
    classInfo.createdAt = data.createdAt
  } catch (error) {
    console.error('加载班级详情失败:', error)
    ElMessage.error('加载班级详情失败')
  } finally {
    loading.value = false
  }
}

const saveClassInfo = async () => {
  const valid = await classFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  saving.value = true
  try {
    await classApi.update(classInfo._id, {
      name: classInfo.name,
      description: classInfo.description
    })
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '保存失败')
  } finally {
    saving.value = false
  }
}

const confirmAddStudent = async () => {
  const valid = await addStudentFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  adding.value = true
  try {
    await studentApi.create({
      ...addStudentForm,
      classId: classInfo._id
    })
    ElMessage.success('添加成功')
    showAddStudent.value = false
    resetAddStudentForm()
    loadClassDetail()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '添加失败')
  } finally {
    adding.value = false
  }
}

const resetAddStudentForm = () => {
  addStudentForm.studentId = ''
  addStudentForm.name = ''
  addStudentForm.gender = '男'
  addStudentForm.username = ''
  addStudentForm.password = '123456'
}

const removeStudent = async (student) => {
  try {
    await ElMessageBox.confirm(`确定要移除学生 ${student.name} 吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await studentApi.delete(student._id)
    ElMessage.success('移除成功')
    loadClassDetail()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '移除失败')
    }
  }
}

onMounted(() => {
  loadClassDetail()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}
</style>
