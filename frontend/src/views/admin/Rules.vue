<template>
  <div class="rules">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>考勤规则管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增规则
          </el-button>
        </div>
      </template>

      <el-table :data="rules" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="规则名称" width="200">
          <template #default="scope">
            <span>{{ scope.row.name }}</span>
            <el-tag v-if="scope.row.isDefault" type="primary" size="small" style="margin-left: 8px">默认</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column prop="morningShiftStart" label="上班时间" width="100" />
        <el-table-column prop="afternoonShiftEnd" label="下班时间" width="100" />
        <el-table-column prop="lateThreshold" label="迟到阈值" width="100">
          <template #default="scope">
            {{ scope.row.lateThreshold }} 分钟
          </template>
        </el-table-column>
        <el-table-column prop="earlyLeaveThreshold" label="早退阈值" width="100">
          <template #default="scope">
            {{ scope.row.earlyLeaveThreshold }} 分钟
          </template>
        </el-table-column>
        <el-table-column prop="isActive" label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.isActive ? 'success' : 'danger'" size="small">
              {{ scope.row.isActive ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleEdit(scope.row)">编辑</el-button>
            <el-button 
              type="success" 
              link 
              @click="handleSetDefault(scope.row)"
              :disabled="scope.row.isDefault"
            >
              设为默认
            </el-button>
            <el-button 
              type="danger" 
              link 
              @click="handleDelete(scope.row)"
              :disabled="scope.row.isDefault"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑规则' : '新增规则'" width="600px">
      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="120px"
      >
        <el-form-item label="规则名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入规则名称" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            placeholder="请输入规则描述"
            :rows="2"
          />
        </el-form-item>
        <el-form-item label="工作日期" prop="workDays">
          <el-checkbox-group v-model="form.workDays">
            <el-checkbox label="1">周一</el-checkbox>
            <el-checkbox label="2">周二</el-checkbox>
            <el-checkbox label="3">周三</el-checkbox>
            <el-checkbox label="4">周四</el-checkbox>
            <el-checkbox label="5">周五</el-checkbox>
            <el-checkbox label="6">周六</el-checkbox>
            <el-checkbox label="0">周日</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="上午上班" prop="morningShiftStart">
          <el-time-picker
            v-model="form.morningShiftStart"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="选择上班时间"
          />
          <span style="margin: 0 10px; color: #909399">至</span>
          <el-time-picker
            v-model="form.morningShiftEnd"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="选择上午下班时间"
          />
        </el-form-item>
        <el-form-item label="下午上班" prop="afternoonShiftStart">
          <el-time-picker
            v-model="form.afternoonShiftStart"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="选择下午上班时间"
          />
          <span style="margin: 0 10px; color: #909399">至</span>
          <el-time-picker
            v-model="form.afternoonShiftEnd"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="选择下班时间"
          />
        </el-form-item>
        <el-form-item label="迟到阈值" prop="lateThreshold">
          <el-input-number v-model="form.lateThreshold" :min="0" :max="120" />
          <span style="margin-left: 10px; color: #909399">分钟（超过此时间记为迟到）</span>
        </el-form-item>
        <el-form-item label="早退阈值" prop="earlyLeaveThreshold">
          <el-input-number v-model="form.earlyLeaveThreshold" :min="0" :max="120" />
          <span style="margin-left: 10px; color: #909399">分钟（提前此时间记为早退）</span>
        </el-form-item>
        <el-form-item label="旷工阈值" prop="absentThreshold">
          <el-input-number v-model="form.absentThreshold" :min="0" :max="480" />
          <span style="margin-left: 10px; color: #909399">分钟（迟到/早退超过此时间记为旷工）</span>
        </el-form-item>
        <el-form-item label="日工作时长" prop="workHoursPerDay">
          <el-input-number v-model="form.workHoursPerDay" :min="0" :max="24" :precision="1" />
          <span style="margin-left: 10px; color: #909399">小时</span>
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="form.isDefault" />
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
import { ruleApi } from '@/api'

const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const rules = ref([])
const formRef = ref(null)
const editId = ref(null)

const form = reactive({
  name: '',
  description: '',
  workDays: [1, 2, 3, 4, 5],
  morningShiftStart: '09:00',
  morningShiftEnd: '12:00',
  afternoonShiftStart: '13:30',
  afternoonShiftEnd: '18:00',
  lateThreshold: 5,
  earlyLeaveThreshold: 5,
  absentThreshold: 30,
  workHoursPerDay: 7.5,
  isDefault: false,
  isActive: true
})

const formRules = {
  name: [
    { required: true, message: '请输入规则名称', trigger: 'blur' }
  ],
  workDays: [
    { required: true, message: '请选择工作日期', trigger: 'change' }
  ]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await ruleApi.getAll()
    rules.value = res.rules || []
  } catch (error) {
    console.error('Load rules error:', error)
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
    description: row.description || '',
    workDays: row.workDays || [1, 2, 3, 4, 5],
    morningShiftStart: row.morningShiftStart,
    morningShiftEnd: row.morningShiftEnd,
    afternoonShiftStart: row.afternoonShiftStart,
    afternoonShiftEnd: row.afternoonShiftEnd,
    lateThreshold: row.lateThreshold,
    earlyLeaveThreshold: row.earlyLeaveThreshold,
    absentThreshold: row.absentThreshold,
    workHoursPerDay: row.workHoursPerDay,
    isDefault: row.isDefault,
    isActive: row.isActive
  })
  dialogVisible.value = true
}

const handleSetDefault = async (row) => {
  await ElMessageBox.confirm('确认将此规则设为默认规则吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })

  try {
    await ruleApi.update(row._id, { isDefault: true })
    ElMessage.success('已设为默认规则')
    loadData()
  } catch (error) {
    console.error('Set default error:', error)
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确认删除此规则吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })

  try {
    await ruleApi.delete(row._id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    console.error('Delete error:', error)
  }
}

const resetForm = () => {
  Object.assign(form, {
    name: '',
    description: '',
    workDays: [1, 2, 3, 4, 5],
    morningShiftStart: '09:00',
    morningShiftEnd: '12:00',
    afternoonShiftStart: '13:30',
    afternoonShiftEnd: '18:00',
    lateThreshold: 5,
    earlyLeaveThreshold: 5,
    absentThreshold: 30,
    workHoursPerDay: 7.5,
    isDefault: false,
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
      await ruleApi.update(editId.value, data)
      ElMessage.success('更新成功')
    } else {
      await ruleApi.create(data)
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
.rules {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
