<template>
  <div class="position-calculator">
    <el-card>
      <template #header>
        <span>仓位计算</span>
      </template>
      
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="选择策略" prop="strategyId">
              <el-select v-model="form.strategyId" placeholder="请选择策略" style="width: 100%" @change="onStrategyChange">
                <el-option
                  v-for="strategy in strategies"
                  :key="strategy.id"
                  :label="strategy.name"
                  :value="strategy.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="记录日期" prop="recordDate">
              <el-date-picker
                v-model="form.recordDate"
                type="date"
                placeholder="选择日期"
                style="width: 100%"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="总股本 (元)" prop="totalCapital">
              <el-input-number v-model="form.totalCapital" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="市场评分" prop="marketScore">
              <el-slider
                v-model="form.marketScore"
                :min="0"
                :max="100"
                :step="0.1"
                :show-input="true"
                :marks="sliderMarks"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item>
          <el-button type="primary" @click="calculatePosition">计算仓位</el-button>
          <el-button type="success" @click="savePosition" :disabled="!resultAvailable">保存记录</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="resultAvailable" style="margin-top: 20px;">
      <template #header>
        <div class="result-header">
          <span>计算结果</span>
          <el-tag v-if="currentRange">
            当前评分区间: {{ currentRange.min_score }} ~ {{ currentRange.max_score }}
          </el-tag>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :span="6">
          <div class="result-card dividend-card">
            <div class="result-icon">
              <el-icon :size="30"><Coin /></el-icon>
            </div>
            <div class="result-info">
              <div class="result-label">红利</div>
              <div class="result-amount">{{ formatMoney(result.dividendAmount) }}</div>
              <div class="result-ratio">{{ formatRatio(result.dividendRatio) }}</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="result-card broad-market-card">
            <div class="result-icon">
              <el-icon :size="30"><TrendCharts /></el-icon>
            </div>
            <div class="result-info">
              <div class="result-label">宽基</div>
              <div class="result-amount">{{ formatMoney(result.broadMarketAmount) }}</div>
              <div class="result-ratio">{{ formatRatio(result.broadMarketRatio) }}</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="result-card satellite-card">
            <div class="result-icon">
              <el-icon :size="30"><Promotion /></el-icon>
            </div>
            <div class="result-info">
              <div class="result-label">卫星</div>
              <div class="result-amount">{{ formatMoney(result.satelliteAmount) }}</div>
              <div class="result-ratio">{{ formatRatio(result.satelliteRatio) }}</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="result-card cash-card">
            <div class="result-icon">
              <el-icon :size="30"><Money /></el-icon>
            </div>
            <div class="result-info">
              <div class="result-label">现金</div>
              <div class="result-amount">{{ formatMoney(result.cashAmount) }}</div>
              <div class="result-ratio">{{ formatRatio(result.cashRatio) }}</div>
            </div>
          </div>
        </el-col>
      </el-row>

      <el-card style="margin-top: 20px;" shadow="never">
        <template #header>
          <span>计算说明</span>
        </template>
        <el-alert type="info" :closable="false">
          <template #title>
            线性插值计算规则
          </template>
          <p>市场评分: <strong>{{ form.marketScore }}</strong></p>
          <p v-if="previousRange">
            从区间 [{{ previousRange.min_score }} ~ {{ previousRange.max_score }}] 配置线性插值到区间 [{{ currentRange.min_score }} ~ {{ currentRange.max_score }}] 配置
          </p>
          <p v-else>
            使用区间 [{{ currentRange?.min_score }} ~ {{ currentRange?.max_score }}] 的基础配置
          </p>
          <p style="margin-top: 10px;">
            <strong>总股本: {{ formatMoney(form.totalCapital) }}</strong>
          </p>
        </el-alert>
      </el-card>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Coin, TrendCharts, Promotion, Money } from '@element-plus/icons-vue'
import { calculateLinearPosition, calculatePositionAmounts } from '@/utils/positionCalculator'

const formRef = ref(null)
const strategies = ref([])
const scoreRanges = ref([])
const resultAvailable = ref(false)
const currentRange = ref(null)
const previousRange = ref(null)

const form = reactive({
  strategyId: null,
  recordDate: new Date().toISOString().split('T')[0],
  totalCapital: 100000,
  marketScore: 50
})

const result = reactive({
  dividendAmount: 0,
  broadMarketAmount: 0,
  satelliteAmount: 0,
  cashAmount: 0,
  dividendRatio: 0,
  broadMarketRatio: 0,
  satelliteRatio: 0,
  cashRatio: 0
})

const rules = {
  strategyId: [{ required: true, message: '请选择策略', trigger: 'change' }],
  totalCapital: [{ required: true, message: '请输入总股本', trigger: 'blur' }],
  recordDate: [{ required: true, message: '请选择日期', trigger: 'change' }]
}

const sliderMarks = {
  0: '0',
  25: '25',
  50: '50',
  75: '75',
  100: '100'
}

const formatMoney = (value) => {
  if (!value) return '¥0'
  return `¥${value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const formatRatio = (value) => {
  return `${(value * 100).toFixed(2)}%`
}

const loadStrategies = async () => {
  try {
    strategies.value = await window.electronAPI.getStrategies()
  } catch (error) {
    console.error('加载策略列表失败:', error)
    ElMessage.error('加载策略列表失败')
  }
}

const onStrategyChange = async (strategyId) => {
  try {
    scoreRanges.value = await window.electronAPI.getScoreRanges(strategyId)
    resultAvailable.value = false
  } catch (error) {
    console.error('加载评分区间失败:', error)
    ElMessage.error('加载评分区间失败')
  }
}

const calculatePosition = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    if (scoreRanges.value.length === 0) {
      ElMessage.warning('该策略未配置评分区间，请先在策略管理中配置')
      return
    }
    
    const ratio = calculateLinearPosition(form.marketScore, scoreRanges.value)
    
    if (!ratio) {
      ElMessage.error('无法计算仓位，请检查评分区间配置')
      return
    }
    
    const amounts = calculatePositionAmounts(form.totalCapital, ratio)
    
    result.dividendRatio = ratio.dividendRatio
    result.broadMarketRatio = ratio.broadMarketRatio
    result.satelliteRatio = ratio.satelliteRatio
    result.cashRatio = ratio.cashRatio
    
    result.dividendAmount = amounts.dividendAmount
    result.broadMarketAmount = amounts.broadMarketAmount
    result.satelliteAmount = amounts.satelliteAmount
    result.cashAmount = amounts.cashAmount
    
    currentRange.value = ratio.range
    previousRange.value = ratio.previousRange
    
    resultAvailable.value = true
    ElMessage.success('计算成功')
  })
}

const savePosition = async () => {
  if (!resultAvailable.value) {
    ElMessage.warning('请先计算仓位')
    return
  }
  
  try {
    const record = {
      strategyId: form.strategyId,
      totalCapital: form.totalCapital,
      marketScore: form.marketScore,
      dividendAmount: result.dividendAmount,
      broadMarketAmount: result.broadMarketAmount,
      satelliteAmount: result.satelliteAmount,
      cashAmount: result.cashAmount,
      dividendRatio: result.dividendRatio,
      broadMarketRatio: result.broadMarketRatio,
      satelliteRatio: result.satelliteRatio,
      cashRatio: result.cashRatio,
      recordDate: form.recordDate
    }
    
    await window.electronAPI.createPositionRecord(record)
    ElMessage.success('仓位记录保存成功')
  } catch (error) {
    console.error('保存仓位记录失败:', error)
    ElMessage.error('保存仓位记录失败')
  }
}

onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.position-calculator {
  padding: 0;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border-radius: 10px;
  color: white;
}

.result-icon {
  margin-right: 15px;
}

.result-info {
  flex: 1;
}

.result-label {
  font-size: 14px;
  opacity: 0.8;
}

.result-amount {
  font-size: 20px;
  font-weight: bold;
  margin: 5px 0;
}

.result-ratio {
  font-size: 14px;
  opacity: 0.9;
}

.dividend-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.broad-market-card {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.satellite-card {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.cash-card {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}
</style>
