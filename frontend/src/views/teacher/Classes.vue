<template>
  <div class="classes-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>班级列表</span>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            创建班级
          </el-button>
        </div>
      </template>
      
      <el-table :data="classes" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="班级名称" min-width="200" />
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column label="学生人数" min-width="100">
          <template #default="scope">
            {{ scope.row.students?.length || 0 }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" min-width="180">
          <template #default="scope">
            {{ formatDate(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="250" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="viewClass(scope.row)">
              查看详情
            </el-button>
            <el-button type="primary" link @click="editClass(scope.row)">
              编辑
            </el-button>
            <el-button
              type="danger"
              link
              :disabled="scope.row.students?.length > 0"
              @click="deleteClass(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="classes.length === 0 && !loading" description="暂无班级数据" />
    </el-card>
    
    <el-dialog
      v-model="showCreateDialog"
      :title="isEdit ? '编辑班级' : '创建班级'"
      width="500px"
    >
      <el-form
        ref="classFormRef"
        :model="classForm"
        :rules="classRules"
        label-width="80px"
      >
        <el-form-item label="班级名称" prop="name">
          <el-input v-model="classForm.name" placeholder="请输入班级名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="classForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入班级描述"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="submitClass">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { classApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()

const loading = ref(false)
const classes = ref([])
const showCreateDialog = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const classFormRef = ref(null)
const editingClassId = ref(null)

const classForm = reactive({
  name: '',
  description: ''
})

const classRules = {
  name: [{ required: true, message: '请输入班级名称', trigger: 'blur' }]
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const loadClasses = async () => {
  loading.value = true
  try {
    const response = await classApi.getAll()
    classes.value = response.data.classes || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  } finally {
    loading.value = false
  }
}

const viewClass = (row) => {
  router.push(`/classes/${row._id}`)
}

const editClass = (row) => {
  isEdit.value = true
  editingClassId.value = row._id
  classForm.name = row.name
  classForm.description = row.description || ''
  showCreateDialog.value = true
}

const deleteClass = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该班级吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await classApi.delete(row._id)
    ElMessage.success('删除成功')
    loadClasses()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '删除失败')
    }
  }
}

const submitClass = async () => {
  const valid = await classFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitLoading.value = true
  try {
    if (isEdit.value) {
      await classApi.update(editingClassId.value, classForm)
      ElMessage.success('更新成功')
    } else {
      await classApi.create(classForm)
      ElMessage.success('创建成功')
    }
    
    showCreateDialog.value = false
    loadClasses()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

showCreateDialog.value = false
isEdit.value = false
classForm.name = ''
classForm.description = ''
editingClassId.value = null

onMounted(() => {
  loadClasses()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
