<template>
  <div class="strategies">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>策略列表</span>
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon>
            新建策略
          </el-button>
        </div>
      </template>
      
      <el-table :data="strategies" style="width: 100%" v-loading="loading">
        <el-table-column prop="name" label="策略名称" min-width="150" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="editStrategy(scope.row)">编辑</el-button>
            <el-button type="success" link @click="manageScoreRanges(scope.row)">评分区间</el-button>
            <el-button type="danger" link @click="deleteStrategy(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="strategyDialogVisible" :title="editingStrategy ? '编辑策略' : '新建策略'" width="500px">
      <el-form :model="strategyForm" :rules="strategyRules" ref="strategyFormRef" label-width="80px">
        <el-form-item label="策略名称" prop="name">
          <el-input v-model="strategyForm.name" placeholder="请输入策略名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="strategyForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入策略描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="strategyDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveStrategy">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="scoreRangesDialogVisible" title="评分区间配置" width="900px">
      <div class="score-ranges-info">
        <el-alert type="info" :closable="false">
          <template #title>
            当前策略: {{ currentStrategy?.name || '未选择' }}
          </template>
          请配置不同评分区间对应的四大资产（红利/宽基/卫星/现金）仓位占比。<br/>
          <strong>计算规则</strong>：按区间上限线性插值计算。例如评分在区间内时，仓位占比从区间下限配置线性过渡到区间上限配置。<br/>
          <strong>注意</strong>：每个评分区间内的四大资产占比之和必须等于 100%。
        </el-alert>
      </div>
      
      <div class="add-range-btn" style="margin: 20px 0;">
        <el-button type="success" @click="addScoreRange">
          <el-icon><Plus /></el-icon>
          添加评分区间
        </el-button>
      </div>

      <el-table :data="scoreRanges" style="width: 100%" border>
        <el-table-column label="评分区间" min-width="180">
          <template #default="scope">
            <div style="display: flex; align-items: center; gap: 5px;">
              <el-input-number 
                v-model="scope.row.minScore" 
                :precision="2"
                :step="0.1"
                :min="0"
                :max="100"
                style="width: 100px;"
                size="small"
              />
              <span>~</span>
              <el-input-number 
                v-model="scope.row.maxScore" 
                :precision="2"
                :step="0.1"
                :min="0"
                :max="100"
                style="width: 100px;"
                size="small"
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column label="红利 (%)" width="120">
          <template #default="scope">
            <el-input-number 
              v-model="scope.row.dividendRatio" 
              :precision="2"
              :step="5"
              :min="0"
              :max="100"
              size="small"
            />
          </template>
        </el-table-column>
        <el-table-column label="宽基 (%)" width="120">
          <template #default="scope">
            <el-input-number 
              v-model="scope.row.broadMarketRatio" 
              :precision="2"
              :step="5"
              :min="0"
              :max="100"
              size="small"
            />
          </template>
        </el-table-column>
        <el-table-column label="卫星 (%)" width="120">
          <template #default="scope">
            <el-input-number 
              v-model="scope.row.satelliteRatio" 
              :precision="2"
              :step="5"
              :min="0"
              :max="100"
              size="small"
            />
          </template>
        </el-table-column>
        <el-table-column label="现金 (%)" width="120">
          <template #default="scope">
            <el-input-number 
              v-model="scope.row.cashRatio" 
              :precision="2"
              :step="5"
              :min="0"
              :max="100"
              size="small"
            />
          </template>
        </el-table-column>
        <el-table-column label="合计" width="100">
          <template #default="scope">
            <div :class="getTotalClass(scope.row)">
              {{ getTotal(scope.row).toFixed(2) }}%
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="scope">
            <el-button type="danger" link @click="removeScoreRange(scope.$index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="scoreRangesDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveScoreRanges">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const loading = ref(false)
const strategies = ref([])
const strategyDialogVisible = ref(false)
const scoreRangesDialogVisible = ref(false)
const editingStrategy = ref(null)
const currentStrategy = ref(null)
const strategyFormRef = ref(null)

const strategyForm = reactive({
  name: '',
  description: ''
})

const strategyRules = {
  name: [{ required: true, message: '请输入策略名称', trigger: 'blur' }]
}

const scoreRanges = ref([
  {
    minScore: 0,
    maxScore: 30,
    dividendRatio: 10,
    broadMarketRatio: 10,
    satelliteRatio: 0,
    cashRatio: 80
  },
  {
    minScore: 30,
    maxScore: 50,
    dividendRatio: 20,
    broadMarketRatio: 20,
    satelliteRatio: 10,
    cashRatio: 50
  },
  {
    minScore: 50,
    maxScore: 70,
    dividendRatio: 30,
    broadMarketRatio: 30,
    satelliteRatio: 20,
    cashRatio: 20
  },
  {
    minScore: 70,
    maxScore: 100,
    dividendRatio: 35,
    broadMarketRatio: 35,
    satelliteRatio: 25,
    cashRatio: 5
  }
])

const formatDateTime = (value) => {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

const loadStrategies = async () => {
  loading.value = true
  try {
    strategies.value = await window.electronAPI.getStrategies()
  } catch (error) {
    console.error('加载策略列表失败:', error)
    ElMessage.error('加载策略列表失败')
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  editingStrategy.value = null
  strategyForm.name = ''
  strategyForm.description = ''
  strategyDialogVisible.value = true
}

const editStrategy = (strategy) => {
  editingStrategy.value = strategy
  strategyForm.name = strategy.name
  strategyForm.description = strategy.description || ''
  strategyDialogVisible.value = true
}

const saveStrategy = async () => {
  if (!strategyFormRef.value) return
  
  await strategyFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (editingStrategy.value) {
          await window.electronAPI.updateStrategy(
            editingStrategy.value.id,
            strategyForm.name,
            strategyForm.description
          )
          ElMessage.success('策略更新成功')
        } else {
          await window.electronAPI.createStrategy(
            strategyForm.name,
            strategyForm.description
          )
          ElMessage.success('策略创建成功')
        }
        strategyDialogVisible.value = false
        loadStrategies()
      } catch (error) {
        console.error('保存策略失败:', error)
        ElMessage.error('保存策略失败')
      }
    }
  })
}

const deleteStrategy = async (strategy) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除策略"${strategy.name}"吗？此操作将同时删除该策略下的所有评分区间配置。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await window.electronAPI.deleteStrategy(strategy.id)
    ElMessage.success('策略删除成功')
    loadStrategies()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除策略失败:', error)
      ElMessage.error('删除策略失败')
    }
  }
}

const manageScoreRanges = async (strategy) => {
  currentStrategy.value = strategy
  try {
    const ranges = await window.electronAPI.getScoreRanges(strategy.id)
    if (ranges.length > 0) {
      scoreRanges.value = ranges.map(r => ({
        minScore: r.min_score,
        maxScore: r.max_score,
        dividendRatio: r.dividend_ratio * 100,
        broadMarketRatio: r.broad_market_ratio * 100,
        satelliteRatio: r.satellite_ratio * 100,
        cashRatio: r.cash_ratio * 100
      }))
    }
    scoreRangesDialogVisible.value = true
  } catch (error) {
    console.error('加载评分区间失败:', error)
    ElMessage.error('加载评分区间失败')
  }
}

const addScoreRange = () => {
  const lastRange = scoreRanges.value[scoreRanges.value.length - 1]
  const newMin = lastRange ? lastRange.maxScore : 0
  const newMax = Math.min(newMin + 20, 100)
  
  scoreRanges.value.push({
    minScore: newMin,
    maxScore: newMax,
    dividendRatio: 25,
    broadMarketRatio: 25,
    satelliteRatio: 25,
    cashRatio: 25
  })
}

const removeScoreRange = (index) => {
  scoreRanges.value.splice(index, 1)
}

const getTotal = (range) => {
  return range.dividendRatio + range.broadMarketRatio + range.satelliteRatio + range.cashRatio
}

const getTotalClass = (range) => {
  const total = getTotal(range)
  if (Math.abs(total - 100) < 0.01) {
    return 'total-valid'
  }
  return 'total-invalid'
}

const saveScoreRanges = async () => {
  if (!currentStrategy.value) return
  
  for (const range of scoreRanges.value) {
    const total = getTotal(range)
    if (Math.abs(total - 100) > 0.01) {
      ElMessage.error(`评分区间 [${range.minScore} ~ ${range.maxScore}] 的资产占比合计为 ${total.toFixed(2)}%，必须等于 100%`)
      return
    }
  }
  
  const rangesToSave = scoreRanges.value.map(r => ({
    minScore: r.minScore,
    maxScore: r.maxScore,
    dividendRatio: r.dividendRatio / 100,
    broadMarketRatio: r.broadMarketRatio / 100,
    satelliteRatio: r.satelliteRatio / 100,
    cashRatio: r.cashRatio / 100
  }))
  
  try {
    await window.electronAPI.saveScoreRanges(currentStrategy.value.id, rangesToSave)
    ElMessage.success('评分区间保存成功')
    scoreRangesDialogVisible.value = false
  } catch (error) {
    console.error('保存评分区间失败:', error)
    ElMessage.error('保存评分区间失败')
  }
}

onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.strategies {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.score-ranges-info {
  margin-bottom: 20px;
}

.add-range-btn {
  display: flex;
  justify-content: flex-start;
}

.total-valid {
  color: #67c23a;
  font-weight: bold;
}

.total-invalid {
  color: #f56c6c;
  font-weight: bold;
}
</style>
