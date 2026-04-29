<template>
  <div class="history">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-select v-model="selectedStrategyId" placeholder="选择策略" style="width: 200px;" @change="loadHistory">
            <el-option
              v-for="strategy in strategies"
              :key="strategy.id"
              :label="strategy.name"
              :value="strategy.id"
            />
          </el-select>
          <el-tabs v-model="activeTab" type="card" style="flex: 1; margin-left: 20px;">
            <el-tab-pane label="仓位记录" name="position">
              <template #label>
                <el-icon><Document /></el-icon>
                仓位记录
              </template>
            </el-tab-pane>
            <el-tab-pane label="调仓历史" name="rebalance">
              <template #label>
                <el-icon><Refresh /></el-icon>
                调仓历史
              </template>
            </el-tab-pane>
          </el-tabs>
        </div>
      </template>

      <div v-if="activeTab === 'position'">
        <el-table :data="positionRecords" style="width: 100%" v-loading="loading">
          <el-table-column prop="record_date" label="记录日期" width="120" />
          <el-table-column prop="market_score" label="市场评分" width="100">
            <template #default="scope">
              <el-tag :type="getScoreTagType(scope.row.market_score)">
                {{ scope.row.market_score }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="total_capital" label="总股本">
            <template #default="scope">
              {{ formatMoney(scope.row.total_capital) }}
            </template>
          </el-table-column>
          <el-table-column prop="dividend_amount" label="红利">
            <template #default="scope">
              {{ formatMoney(scope.row.dividend_amount) }}
              <span class="ratio">({{ formatRatio(scope.row.dividend_ratio) }})</span>
            </template>
          </el-table-column>
          <el-table-column prop="broad_market_amount" label="宽基">
            <template #default="scope">
              {{ formatMoney(scope.row.broad_market_amount) }}
              <span class="ratio">({{ formatRatio(scope.row.broad_market_ratio) }})</span>
            </template>
          </el-table-column>
          <el-table-column prop="satellite_amount" label="卫星">
            <template #default="scope">
              {{ formatMoney(scope.row.satellite_amount) }}
              <span class="ratio">({{ formatRatio(scope.row.satellite_ratio) }})</span>
            </template>
          </el-table-column>
          <el-table-column prop="cash_amount" label="现金">
            <template #default="scope">
              {{ formatMoney(scope.row.cash_amount) }}
              <span class="ratio">({{ formatRatio(scope.row.cash_ratio) }})</span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div v-else>
        <el-table :data="rebalanceHistory" style="width: 100%" v-loading="loading">
          <el-table-column prop="created_at" label="操作时间" width="180">
            <template #default="scope">
              {{ formatDateTime(scope.row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column prop="previous_score" label="上月评分" width="100" />
          <el-table-column prop="new_score" label="本月评分" width="100" />
          <el-table-column prop="score_difference" label="分数差" width="80">
            <template #default="scope">
              <span :class="scope.row.score_difference > 0 ? 'text-success' : scope.row.score_difference < 0 ? 'text-danger' : ''">
                {{ scope.row.score_difference > 0 ? '+' : '' }}{{ scope.row.score_difference }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="rebalance_threshold" label="调仓阈值" width="100" />
          <el-table-column prop="needs_rebalance" label="是否调仓" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.needs_rebalance ? 'danger' : 'success'">
                {{ scope.row.needs_rebalance ? '是' : '否' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="调仓详情" min-width="300">
            <template #default="scope">
              <div class="rebalance-detail">
                <div>
                  <strong>红利:</strong> 
                  <span :class="scope.row.new_dividend_amount - scope.row.previous_dividend_amount > 0 ? 'text-success' : 'text-danger'">
                    {{ scope.row.new_dividend_amount - scope.row.previous_dividend_amount > 0 ? '+' : '' }}
                    {{ formatMoney(scope.row.new_dividend_amount - scope.row.previous_dividend_amount) }}
                  </span>
                </div>
                <div>
                  <strong>宽基:</strong> 
                  <span :class="scope.row.new_broad_market_amount - scope.row.previous_broad_market_amount > 0 ? 'text-success' : 'text-danger'">
                    {{ scope.row.new_broad_market_amount - scope.row.previous_broad_market_amount > 0 ? '+' : '' }}
                    {{ formatMoney(scope.row.new_broad_market_amount - scope.row.previous_broad_market_amount) }}
                  </span>
                </div>
                <div>
                  <strong>卫星:</strong> 
                  <span :class="scope.row.new_satellite_amount - scope.row.previous_satellite_amount > 0 ? 'text-success' : 'text-danger'">
                    {{ scope.row.new_satellite_amount - scope.row.previous_satellite_amount > 0 ? '+' : '' }}
                    {{ formatMoney(scope.row.new_satellite_amount - scope.row.previous_satellite_amount) }}
                  </span>
                </div>
                <div>
                  <strong>现金:</strong> 
                  <span :class="scope.row.new_cash_amount - scope.row.previous_cash_amount > 0 ? 'text-success' : 'text-danger'">
                    {{ scope.row.new_cash_amount - scope.row.previous_cash_amount > 0 ? '+' : '' }}
                    {{ formatMoney(scope.row.new_cash_amount - scope.row.previous_cash_amount) }}
                  </span>
                </div>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Document, Refresh } from '@element-plus/icons-vue'

const loading = ref(false)
const strategies = ref([])
const selectedStrategyId = ref(null)
const activeTab = ref('position')
const positionRecords = ref([])
const rebalanceHistory = ref([])

const formatMoney = (value) => {
  if (!value) return '¥0'
  return `¥${value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const formatRatio = (value) => {
  return `${(value * 100).toFixed(2)}%`
}

const formatDateTime = (value) => {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

const getScoreTagType = (score) => {
  if (score >= 70) return 'success'
  if (score >= 50) return 'warning'
  return 'danger'
}

const loadStrategies = async () => {
  try {
    strategies.value = await window.electronAPI.getStrategies()
    if (strategies.value.length > 0) {
      selectedStrategyId.value = strategies.value[0].id
      loadHistory()
    }
  } catch (error) {
    console.error('加载策略列表失败:', error)
  }
}

const loadHistory = async () => {
  if (!selectedStrategyId.value) return
  
  loading.value = true
  try {
    positionRecords.value = await window.electronAPI.getPositionRecords(selectedStrategyId.value, 100)
    rebalanceHistory.value = await window.electronAPI.getRebalanceHistory(selectedStrategyId.value, 100)
  } catch (error) {
    console.error('加载历史记录失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.history {
  padding: 0;
}

.card-header {
  display: flex;
  align-items: center;
}

.ratio {
  color: #909399;
  font-size: 12px;
  margin-left: 5px;
}

.rebalance-detail {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 5px;
  font-size: 12px;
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
