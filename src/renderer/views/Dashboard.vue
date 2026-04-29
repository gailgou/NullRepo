<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon strategy-icon">
              <el-icon :size="30"><SetUp /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ strategyCount }}</div>
              <div class="stat-label">策略数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon position-icon">
              <el-icon :size="30"><Odometer /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ recordCount }}</div>
              <div class="stat-label">仓位记录</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon rebalance-icon">
              <el-icon :size="30"><Refresh /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ rebalanceCount }}</div>
              <div class="stat-label">调仓次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon capital-icon">
              <el-icon :size="30"><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ formatMoney(totalCapital) }}</div>
              <div class="stat-label">最新总资产</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近仓位记录</span>
          </template>
          <el-table :data="recentPositions" style="width: 100%" v-loading="loading">
            <el-table-column prop="record_date" label="日期" width="120" />
            <el-table-column prop="market_score" label="市场评分" width="100" />
            <el-table-column prop="total_capital" label="总资产" width="120">
              <template #default="scope">
                {{ formatMoney(scope.row.total_capital) }}
              </template>
            </el-table-column>
            <el-table-column prop="dividend_amount" label="红利" width="120">
              <template #default="scope">
                {{ formatMoney(scope.row.dividend_amount) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>最近调仓记录</span>
          </template>
          <el-table :data="recentRebalances" style="width: 100%" v-loading="loading">
            <el-table-column prop="created_at" label="时间" width="160">
              <template #default="scope">
                {{ formatDateTime(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="previous_score" label="上月评分" width="100" />
            <el-table-column prop="new_score" label="本月评分" width="100" />
            <el-table-column prop="score_difference" label="分数差" width="80" />
            <el-table-column prop="needs_rebalance" label="是否调仓" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.needs_rebalance ? 'danger' : 'success'">
                  {{ scope.row.needs_rebalance ? '是' : '否' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快速操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="$router.push('/strategies')">
              <el-icon><SetUp /></el-icon>
              管理策略
            </el-button>
            <el-button type="success" size="large" @click="$router.push('/position-calculator')">
              <el-icon><Coin /></el-icon>
              计算仓位
            </el-button>
            <el-button type="warning" size="large" @click="$router.push('/rebalance')">
              <el-icon><Refresh /></el-icon>
              月度调仓
            </el-button>
            <el-button type="info" size="large" @click="$router.push('/charts')">
              <el-icon><TrendCharts /></el-icon>
              查看图表
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { SetUp, Odometer, Refresh, Money, Coin, TrendCharts } from '@element-plus/icons-vue'

const loading = ref(true)
const strategyCount = ref(0)
const recordCount = ref(0)
const rebalanceCount = ref(0)
const totalCapital = ref(0)
const recentPositions = ref([])
const recentRebalances = ref([])

const formatMoney = (value) => {
  if (!value) return '¥0'
  return `¥${value.toLocaleString('zh-CN')}`
}

const formatDateTime = (value) => {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

const loadDashboardData = async () => {
  loading.value = true
  try {
    const strategies = await window.electronAPI.getStrategies()
    strategyCount.value = strategies.length

    if (strategies.length > 0) {
      const strategyId = strategies[0].id
      
      const positions = await window.electronAPI.getPositionRecords(strategyId, 10)
      recordCount.value = positions.length
      recentPositions.value = positions
      
      if (positions.length > 0) {
        totalCapital.value = positions[0].total_capital
      }

      const rebalances = await window.electronAPI.getRebalanceHistory(strategyId, 10)
      rebalanceCount.value = rebalances.length
      recentRebalances.value = rebalances
    }
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.stat-card {
  height: 100px;
}

.stat-content {
  display: flex;
  align-items: center;
  height: 100%;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 15px;
}

.strategy-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.position-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.rebalance-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.capital-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.quick-actions {
  display: flex;
  gap: 20px;
  justify-content: center;
  padding: 20px 0;
}

.quick-actions .el-button {
  padding: 20px 40px;
  font-size: 16px;
}
</style>
