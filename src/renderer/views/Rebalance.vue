<template>
  <div class="rebalance">
    <el-card>
      <template #header>
        <span>月度调仓判断</span>
      </template>
      
      <el-form :model="form" :rules="rules" ref="formRef" label-width="140px">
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
            <el-form-item label="调仓阈值 (分)">
              <el-slider
                v-model="form.rebalanceThreshold"
                :min="5"
                :max="50"
                :step="5"
                :show-input="true"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="上月总股本 (元)" prop="previousTotalCapital">
              <el-input-number v-model="form.previousTotalCapital" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="本月总股本 (元)" prop="newTotalCapital">
              <el-input-number v-model="form.newTotalCapital" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="上月市场评分" prop="previousScore">
              <el-slider
                v-model="form.previousScore"
                :min="0"
                :max="100"
                :step="0.1"
                :show-input="true"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="本月市场评分" prop="newScore">
              <el-slider
                v-model="form.newScore"
                :min="0"
                :max="100"
                :step="0.1"
                :show-input="true"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item>
          <el-button type="primary" @click="checkRebalance">判断是否需要调仓</el-button>
          <el-button type="success" @click="saveRebalanceRecord" :disabled="!resultAvailable">保存调仓记录</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="resultAvailable" style="margin-top: 20px;">
      <template #header>
        <div class="result-header">
          <span>调仓判断结果</span>
          <el-tag :type="rebalanceResult.needsRebalance ? 'danger' : 'success'" size="large">
            {{ rebalanceResult.needsRebalance ? '需要调仓' : '无需调仓' }}
          </el-tag>
        </div>
      </template>

      <el-alert 
        :type="rebalanceResult.needsRebalance ? 'error' : 'success'"
        :closable="false"
        style="margin-bottom: 20px;"
      >
        <template #title>
          评分差异分析
        </template>
        <p>上月评分: <strong>{{ form.previousScore }}</strong>，本月评分: <strong>{{ form.newScore }}</strong></p>
        <p>评分差异: <strong>{{ rebalanceResult.scoreDifference.toFixed(2) }} 分</strong></p>
        <p>调仓阈值: <strong>{{ form.rebalanceThreshold }} 分</strong></p>
        <p v-if="rebalanceResult.needsRebalance">
          <strong>判断结论</strong>：评分差异超过调仓阈值，建议执行调仓操作。
        </p>
        <p v-else>
          <strong>判断结论</strong>：评分差异在调仓阈值范围内，无需调仓。
        </p>
      </el-alert>

      <el-divider>仓位对比</el-divider>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>
              <span>上月仓位</span>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="总股本">{{ formatMoney(form.previousTotalCapital) }}</el-descriptions-item>
              <el-descriptions-item label="市场评分">{{ form.previousScore }}</el-descriptions-item>
              <el-descriptions-item label="红利">
                {{ formatMoney(rebalanceResult.previousDividendAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.previousDividendRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="宽基">
                {{ formatMoney(rebalanceResult.previousBroadMarketAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.previousBroadMarketRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="卫星">
                {{ formatMoney(rebalanceResult.previousSatelliteAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.previousSatelliteRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="现金">
                {{ formatMoney(rebalanceResult.previousCashAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.previousCashRatio) }})</span>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>
              <span>本月目标仓位</span>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="总股本">{{ formatMoney(form.newTotalCapital) }}</el-descriptions-item>
              <el-descriptions-item label="市场评分">{{ form.newScore }}</el-descriptions-item>
              <el-descriptions-item label="红利">
                {{ formatMoney(rebalanceResult.newDividendAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.newDividendRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="宽基">
                {{ formatMoney(rebalanceResult.newBroadMarketAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.newBroadMarketRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="卫星">
                {{ formatMoney(rebalanceResult.newSatelliteAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.newSatelliteRatio) }})</span>
              </el-descriptions-item>
              <el-descriptions-item label="现金">
                {{ formatMoney(rebalanceResult.newCashAmount) }}
                <span class="ratio">({{ formatRatio(rebalanceResult.newCashRatio) }})</span>
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>

      <el-divider>调仓操作建议</el-divider>

      <el-table :data="rebalanceDiffs" style="width: 100%">
        <el-table-column prop="asset" label="资产类型" width="120" />
        <el-table-column prop="previous" label="上月金额">
          <template #default="scope">
            {{ formatMoney(scope.row.previous) }}
          </template>
        </el-table-column>
        <el-table-column prop="target" label="目标金额">
          <template #default="scope">
            {{ formatMoney(scope.row.target) }}
          </template>
        </el-table-column>
        <el-table-column prop="diff" label="调仓金额">
          <template #default="scope">
            <span :class="scope.row.diff > 0 ? 'text-success' : scope.row.diff < 0 ? 'text-danger' : ''">
              {{ scope.row.diff > 0 ? '+' : '' }}{{ formatMoney(scope.row.diff) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="action" label="操作建议">
          <template #default="scope">
            <el-tag :type="scope.row.actionType">
              {{ scope.row.action }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { calculateLinearPosition, calculatePositionAmounts, checkRebalanceNeeded } from '@/utils/positionCalculator'

const formRef = ref(null)
const strategies = ref([])
const scoreRanges = ref([])
const resultAvailable = ref(false)

const form = reactive({
  strategyId: null,
  rebalanceThreshold: 20,
  previousTotalCapital: 100000,
  newTotalCapital: 105000,
  previousScore: 50,
  newScore: 75
})

const rebalanceResult = reactive({
  needsRebalance: false,
  scoreDifference: 0,
  previousDividendAmount: 0,
  previousBroadMarketAmount: 0,
  previousSatelliteAmount: 0,
  previousCashAmount: 0,
  previousDividendRatio: 0,
  previousBroadMarketRatio: 0,
  previousSatelliteRatio: 0,
  previousCashRatio: 0,
  newDividendAmount: 0,
  newBroadMarketAmount: 0,
  newSatelliteAmount: 0,
  newCashAmount: 0,
  newDividendRatio: 0,
  newBroadMarketRatio: 0,
  newSatelliteRatio: 0,
  newCashRatio: 0
})

const rebalanceDiffs = computed(() => [
  {
    asset: '红利',
    previous: rebalanceResult.previousDividendAmount,
    target: rebalanceResult.newDividendAmount,
    diff: rebalanceResult.newDividendAmount - rebalanceResult.previousDividendAmount,
    action: getAction(rebalanceResult.newDividendAmount - rebalanceResult.previousDividendAmount),
    actionType: getActionType(rebalanceResult.newDividendAmount - rebalanceResult.previousDividendAmount)
  },
  {
    asset: '宽基',
    previous: rebalanceResult.previousBroadMarketAmount,
    target: rebalanceResult.newBroadMarketAmount,
    diff: rebalanceResult.newBroadMarketAmount - rebalanceResult.previousBroadMarketAmount,
    action: getAction(rebalanceResult.newBroadMarketAmount - rebalanceResult.previousBroadMarketAmount),
    actionType: getActionType(rebalanceResult.newBroadMarketAmount - rebalanceResult.previousBroadMarketAmount)
  },
  {
    asset: '卫星',
    previous: rebalanceResult.previousSatelliteAmount,
    target: rebalanceResult.newSatelliteAmount,
    diff: rebalanceResult.newSatelliteAmount - rebalanceResult.previousSatelliteAmount,
    action: getAction(rebalanceResult.newSatelliteAmount - rebalanceResult.previousSatelliteAmount),
    actionType: getActionType(rebalanceResult.newSatelliteAmount - rebalanceResult.previousSatelliteAmount)
  },
  {
    asset: '现金',
    previous: rebalanceResult.previousCashAmount,
    target: rebalanceResult.newCashAmount,
    diff: rebalanceResult.newCashAmount - rebalanceResult.previousCashAmount,
    action: getAction(rebalanceResult.newCashAmount - rebalanceResult.previousCashAmount),
    actionType: getActionType(rebalanceResult.newCashAmount - rebalanceResult.previousCashAmount)
  }
])

const rules = {
  strategyId: [{ required: true, message: '请选择策略', trigger: 'change' }]
}

const formatMoney = (value) => {
  if (!value) return '¥0'
  return `¥${value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const formatRatio = (value) => {
  return `${(value * 100).toFixed(2)}%`
}

const getAction = (diff) => {
  if (Math.abs(diff) < 0.01) return '保持不变'
  if (diff > 0) return '买入'
  return '卖出'
}

const getActionType = (diff) => {
  if (Math.abs(diff) < 0.01) return 'info'
  if (diff > 0) return 'success'
  return 'danger'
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
    
    const lastPosition = await window.electronAPI.getLastMonthPosition(strategyId)
    if (lastPosition) {
      form.previousTotalCapital = lastPosition.total_capital
      form.previousScore = lastPosition.market_score
      form.newTotalCapital = lastPosition.total_capital
    }
    
    resultAvailable.value = false
  } catch (error) {
    console.error('加载数据失败:', error)
    ElMessage.error('加载数据失败')
  }
}

const checkRebalance = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    if (scoreRanges.value.length === 0) {
      ElMessage.warning('该策略未配置评分区间，请先在策略管理中配置')
      return
    }
    
    const previousRatio = calculateLinearPosition(form.previousScore, scoreRanges.value)
    const newRatio = calculateLinearPosition(form.newScore, scoreRanges.value)
    
    if (!previousRatio || !newRatio) {
      ElMessage.error('无法计算仓位，请检查评分区间配置')
      return
    }
    
    const previousAmounts = calculatePositionAmounts(form.previousTotalCapital, previousRatio)
    const newAmounts = calculatePositionAmounts(form.newTotalCapital, newRatio)
    
    const result = checkRebalanceNeeded(form.previousScore, form.newScore, form.rebalanceThreshold)
    
    rebalanceResult.needsRebalance = result.needsRebalance
    rebalanceResult.scoreDifference = result.scoreDifference
    
    rebalanceResult.previousDividendAmount = previousAmounts.dividendAmount
    rebalanceResult.previousBroadMarketAmount = previousAmounts.broadMarketAmount
    rebalanceResult.previousSatelliteAmount = previousAmounts.satelliteAmount
    rebalanceResult.previousCashAmount = previousAmounts.cashAmount
    rebalanceResult.previousDividendRatio = previousRatio.dividendRatio
    rebalanceResult.previousBroadMarketRatio = previousRatio.broadMarketRatio
    rebalanceResult.previousSatelliteRatio = previousRatio.satelliteRatio
    rebalanceResult.previousCashRatio = previousRatio.cashRatio
    
    rebalanceResult.newDividendAmount = newAmounts.dividendAmount
    rebalanceResult.newBroadMarketAmount = newAmounts.broadMarketAmount
    rebalanceResult.newSatelliteAmount = newAmounts.satelliteAmount
    rebalanceResult.newCashAmount = newAmounts.cashAmount
    rebalanceResult.newDividendRatio = newRatio.dividendRatio
    rebalanceResult.newBroadMarketRatio = newRatio.broadMarketRatio
    rebalanceResult.newSatelliteRatio = newRatio.satelliteRatio
    rebalanceResult.newCashRatio = newRatio.cashRatio
    
    resultAvailable.value = true
    ElMessage.success('调仓判断完成')
  })
}

const saveRebalanceRecord = async () => {
  if (!resultAvailable.value) {
    ElMessage.warning('请先执行调仓判断')
    return
  }
  
  try {
    const record = {
      strategyId: form.strategyId,
      previousTotalCapital: form.previousTotalCapital,
      newTotalCapital: form.newTotalCapital,
      previousScore: form.previousScore,
      newScore: form.newScore,
      scoreDifference: rebalanceResult.scoreDifference,
      rebalanceThreshold: form.rebalanceThreshold,
      needsRebalance: rebalanceResult.needsRebalance,
      previousDividendAmount: rebalanceResult.previousDividendAmount,
      previousBroadMarketAmount: rebalanceResult.previousBroadMarketAmount,
      previousSatelliteAmount: rebalanceResult.previousSatelliteAmount,
      previousCashAmount: rebalanceResult.previousCashAmount,
      newDividendAmount: rebalanceResult.newDividendAmount,
      newBroadMarketAmount: rebalanceResult.newBroadMarketAmount,
      newSatelliteAmount: rebalanceResult.newSatelliteAmount,
      newCashAmount: rebalanceResult.newCashAmount
    }
    
    await window.electronAPI.createRebalanceRecord(record)
    
    if (rebalanceResult.needsRebalance) {
      const positionRecord = {
        strategyId: form.strategyId,
        totalCapital: form.newTotalCapital,
        marketScore: form.newScore,
        dividendAmount: rebalanceResult.newDividendAmount,
        broadMarketAmount: rebalanceResult.newBroadMarketAmount,
        satelliteAmount: rebalanceResult.newSatelliteAmount,
        cashAmount: rebalanceResult.newCashAmount,
        dividendRatio: rebalanceResult.newDividendRatio,
        broadMarketRatio: rebalanceResult.newBroadMarketRatio,
        satelliteRatio: rebalanceResult.newSatelliteRatio,
        cashRatio: rebalanceResult.newCashRatio,
        recordDate: new Date().toISOString().split('T')[0]
      }
      
      await window.electronAPI.createPositionRecord(positionRecord)
    }
    
    ElMessage.success('调仓记录保存成功')
  } catch (error) {
    console.error('保存调仓记录失败:', error)
    ElMessage.error('保存调仓记录失败')
  }
}

onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.rebalance {
  padding: 0;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ratio {
  color: #909399;
  font-size: 12px;
  margin-left: 5px;
}

.text-success {
  color: #67c23a;
  font-weight: bold;
}

.text-danger {
  color: #f56c6c;
  font-weight: bold;
}
</style>
