<template>
  <div class="locations">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>打卡地点管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增地点
          </el-button>
        </div>
      </template>

      <el-table :data="locations" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="地点名称" width="200" />
        <el-table-column prop="address" label="地址" show-overflow-tooltip />
        <el-table-column prop="latitude" label="纬度" width="150" />
        <el-table-column prop="longitude" label="经度" width="150" />
        <el-table-column prop="radius" label="打卡范围" width="120">
          <template #default="scope">
            {{ scope.row.radius }} 米
          </template>
        </el-table-column>
        <el-table-column prop="isActive" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.isActive ? 'success' : 'danger'">
              {{ scope.row.isActive ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑地点' : '新增地点'" width="500px">
      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="100px"
      >
        <el-form-item label="地点名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入地点名称" />
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input
            v-model="form.address"
            type="textarea"
            placeholder="请输入详细地址"
            :rows="2"
          />
        </el-form-item>
        <el-form-item label="纬度" prop="latitude">
          <el-input-number
            v-model="form.latitude"
            :min="-90"
            :max="90"
            :precision="6"
            style="width: 100%"
          />
          <div style="margin-top: 5px; font-size: 12px; color: #909399">
            示例: 39.9042 (北京纬度)
          </div>
        </el-form-item>
        <el-form-item label="经度" prop="longitude">
          <el-input-number
            v-model="form.longitude"
            :min="-180"
            :max="180"
            :precision="6"
            style="width: 100%"
          />
          <div style="margin-top: 5px; font-size: 12px; color: #909399">
            示例: 116.4074 (北京经度)
          </div>
        </el-form-item>
        <el-form-item label="打卡范围" prop="radius">
          <el-input-number
            v-model="form.radius"
            :min="10"
            :max="10000"
            style="width: 100%"
          />
          <span style="margin-left: 10px; color: #909399">米</span>
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="form.description"
            type="textarea"
            placeholder="请输入描述（可选）"
            :rows="2"
          />
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="form.isActive" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { locationApi } from '@/api'

const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const locations = ref([])
const formRef = ref(null)
const editId = ref(null)

const form = reactive({
  name: '',
  address: '',
  latitude: 0,
  longitude: 0,
  radius: 1000,
  description: '',
  isActive: true
})

const rules = {
  name: [
    { required: true, message: '请输入地点名称', trigger: 'blur' }
  ],
  address: [
    { required: true, message: '请输入地址', trigger: 'blur' }
  ],
  latitude: [
    { required: true, message: '请输入纬度', trigger: 'blur' }
  ],
  longitude: [
    { required: true, message: '请输入经度', trigger: 'blur' }
  ]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await locationApi.getAll()
    locations.value = res.locations || []
  } catch (error) {
    console.error('Load locations error:', error)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  editId.value = null
  resetForm()
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  editId.value = row._id
  Object.assign(form, {
    name: row.name,
    address: row.address,
    latitude: row.latitude,
    longitude: row.longitude,
    radius: row.radius,
    description: row.description || '',
    isActive: row.isActive
  })
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确认删除此打卡地点吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })

  try {
    await locationApi.delete(row._id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    console.error('Delete error:', error)
  }
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    address: '',
    latitude: 0,
    longitude: 0,
    radius: 1000,
    description: '',
    isActive: true
  })
}

const handleSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  saving.value = true
  try {
    const data = { ...form }
    
    if (isEdit.value) {
      await locationApi.update(editId.value, data)
      ElMessage.success('更新成功')
    } else {
      await locationApi.create(data)
      ElMessage.success('创建成功')
    }

    dialogVisible.value = false
    loadData()
  } catch (error) {
    console.error('Save error:', error)
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.locations {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
