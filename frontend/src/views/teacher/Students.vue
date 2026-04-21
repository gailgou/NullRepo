<template>
  <div class="students-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>学生列表</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            添加学生
          </el-button>
        </div>
      </template>
      
      <div class="filter-section">
        <el-select v-model="filter.classId" placeholder="选择班级" clearable style="width: 200px" @change="loadStudents">
          <el-option
            v-for="cls in classes"
            :key="cls._id"
            :label="cls.name"
            :value="cls._id"
          />
        </el-select>
      </div>
      
      <el-table :data="students" style="width: 100%" v-loading="loading" stripe>
        <el-table-column prop="studentId" label="学号" min-width="120" />
        <el-table-column prop="name" label="姓名" min-width="100" />
        <el-table-column prop="gender" label="性别" min-width="80" />
        <el-table-column label="班级" min-width="150">
          <template #default="scope">
            {{ scope.row.class?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="电话" min-width="120" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column label="操作" min-width="180" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="editStudent(scope.row)">
              编辑
            </el-button>
            <el-button type="danger" link @click="deleteStudent(scope.row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="students.length === 0 && !loading" description="暂无学生数据" />
    </el-card>
    
    <el-dialog
      v-model="showCreateDialog"
      :title="isEdit ? '编辑学生' : '添加学生'"
      width="600px"
    >
      <el-form
        ref="studentFormRef"
        :model="studentForm"
        :rules="studentRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="studentForm.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="学号" prop="studentId">
              <el-input v-model="studentForm.studentId" placeholder="请输入学号" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="studentForm.gender" placeholder="请选择性别" style="width: 100%">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
                <el-option label="未知" value="未知" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="班级" prop="classId">
              <el-select v-model="studentForm.classId" placeholder="请选择班级" style="width: 100%">
                <el-option
                  v-for="cls in classes"
                  :key="cls._id"
                  :label="cls.name"
                  :value="cls._id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="电话" prop="phone">
              <el-input v-model="studentForm.phone" placeholder="请输入电话" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="studentForm.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-divider v-if="!isEdit">创建登录账号</el-divider>
        
        <el-row :gutter="20" v-if="!isEdit">
          <el-col :span="12">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="studentForm.username" placeholder="请输入用户名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="密码" prop="password">
              <el-input v-model="studentForm.password" type="password" placeholder="请输入密码" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submitStudent">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { studentApi, classApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const students = ref([])
const classes = ref([])
const filter = reactive({
  classId: ''
})
const showCreateDialog = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const studentFormRef = ref(null)
const editingStudentId = ref(null)

const studentForm = reactive({
  name: '',
  studentId: '',
  gender: '未知',
  classId: '',
  phone: '',
  email: '',
  username: '',
  password: ''
})

const studentRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  studentId: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  classId: [{ required: true, message: '请选择班级', trigger: 'change' }]
}

const loadClasses = async () => {
  try {
    const response = await classApi.getAll()
    classes.value = response.data.classes || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const loadStudents = async () => {
  loading.value = true
  try {
    const response = await studentApi.getAll()
    let allStudents = response.data.students || []
    
    if (filter.classId) {
      allStudents = allStudents.filter(s => s.class?._id === filter.classId)
    }
    
    students.value = allStudents
  } catch (error) {
    console.error('加载学生列表失败:', error)
  } finally {
    loading.value = false
  }
}

const editStudent = (row) => {
  isEdit.value = true
  editingStudentId.value = row._id
  studentForm.name = row.name
  studentForm.studentId = row.studentId
  studentForm.gender = row.gender
  studentForm.classId = row.class?._id || ''
  studentForm.phone = row.phone || ''
  studentForm.email = row.email || ''
  showCreateDialog.value = true
}

const deleteStudent = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该学生吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await studentApi.delete(row._id)
    ElMessage.success('删除成功')
    loadStudents()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '删除失败')
    }
  }
}

const submitStudent = async () => {
  const valid = await studentFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    const data = {
      name: studentForm.name,
      studentId: studentForm.studentId,
      gender: studentForm.gender,
      classId: studentForm.classId,
      phone: studentForm.phone,
      email: studentForm.email
    }

    if (!isEdit.value && studentForm.username && studentForm.password) {
      data.username = studentForm.username
      data.password = studentForm.password
    }

    if (isEdit.value) {
      await studentApi.update(editingStudentId.value, data)
      ElMessage.success('更新成功')
    } else {
      await studentApi.create(data)
      ElMessage.success('添加成功')
    }
    
    showCreateDialog.value = false
    loadStudents()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

const resetForm = () => {
  isEdit.value = false
  editingStudentId.value = null
  studentForm.name = ''
  studentForm.studentId = ''
  studentForm.gender = '未知'
  studentForm.classId = ''
  studentForm.phone = ''
  studentForm.email = ''
  studentForm.username = ''
  studentForm.password = ''
}

showCreateDialog.value = false
resetForm()

onMounted(() => {
  loadClasses()
  loadStudents()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 15px;
}
</style>
