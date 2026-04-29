<template>
  <div class="charts">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-select v-model="selectedStrategyId" placeholder="选择策略" style="width: 200px;" @change="loadChartData">
            <el-option
              v-for="strategy in strategies"
              :key="strategy.id"
              :label="strategy.name"
              :value="strategy.id"
            />
          </el-select>
          <div class="chart-controls">
            <el-select v-model="chartType" style="width: 150px; margin-left: 20px;">
              <el-option label="金额走势" value="amount" />
              <el-option label="占比走势" value="ratio" />
            </el-select>
            <el-select v-model="selectedAsset" multiple style="width: 400px; margin-left: 20px;" placeholder="选择资产类型">
              <el-option label="红利" value="dividend" />
              <el-option label="宽基" value="broadMarket" />
              <el-option label="卫星" value="satellite" />
              <el-option label="现金" value="cash" />
            </el-select>
          </div>
        </div>
      </template>

      <div class="charts-container">
        <el-row :gutter="20">
          <el-col :span="24">
            <el-card shadow="never">
              <template #header>
                <span>仓位金额走势</span>
              </template>
              <div class="chart-wrapper">
                <Line v-if="positionRecords.length > 0" :data="amountChartData" :options="chartOptions" />
                <el-empty v-else description="暂无数据" />
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>各资产占比走势</span>
              </template>
              <div class="chart-wrapper">
                <Line v-if="positionRecords.length > 0" :data="ratioChartData" :options="stackedChartOptions" />
                <el-empty v-else description="暂无数据" />
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>最新仓位分布</span>
              </template>
              <div class="chart-wrapper">
                <Doughnut v-if="positionRecords.length > 0" :data="pieChartData" :options="pieChartOptions" />
                <el-empty v-else description="暂无数据" />
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>市场评分走势</span>
              </template>
              <div class="chart-wrapper">
                <Line v-if="positionRecords.length > 0" :data="scoreChartData" :options="scoreChartOptions" />
                <el-empty v-else description="暂无数据" />
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>总资产变化</span>
              </template>
              <div class="chart-wrapper">
                <Line v-if="positionRecords.length > 0" :data="capitalChartData" :options="capitalChartOptions" />
                <el-empty v-else description="暂无数据" />
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { Line, Doughnut } from 'vue-chartjs'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const strategies = ref([])
const selectedStrategyId = ref(null)
const chartType = ref('amount')
const selectedAsset = ref(['dividend', 'broadMarket', 'satellite', 'cash'])
const positionRecords = ref([])

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top'
    },
    tooltip: {
      mode: 'index',
      intersect: false,
      callbacks: {
        label: function(context) {
          let label = context.dataset.label || ''
          if (label) {
            label += ': '
          }
          if (context.parsed.y !== null) {
            label += '¥' + context.parsed.y.toLocaleString('zh-CN')
          }
          return label
        }
      }
    }
  },
  scales: {
    x: {
      display: true,
      title: {
        display: true,
        text: '日期'
      }
    },
    y: {
      display: true,
      title: {
        display: true,
        text: '金额 (元)'
      },
      ticks: {
        callback: function(value) {
          return '¥' + (value / 10000) + '万'
        }
      }
    }
  },
  interaction: {
    mode: 'nearest',
    axis: 'x',
    intersect: false
  }
}

const stackedChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'top'
    },
    tooltip: {
      mode: 'index',
      intersect: false,
      callbacks: {
        label: function(context) {
          let label = context.dataset.label || ''
          if (label) {
            label += ': '
          }
          if (context.parsed.y !== null) {
            label += (context.parsed.y * 100).toFixed(2) + '%'
          }
          return label
        }
      }
    }
  },
  scales: {
    x: {
      stacked: true,
      display: true,
      title: {
        display: true,
        text: '日期'
      }
    },
    y: {
      stacked: true,
      display: true,
      title: {
        display: true,
        text: '占比'
      },
      ticks: {
        callback: function(value) {
          return (value * 100).toFixed(0) + '%'
        }
      },
      min: 0,
      max: 1
    }
  },
  interaction: {
    mode: 'index',
    intersect: false
  }
}

const pieChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'right'
    },
    tooltip: {
      callbacks: {
        label: function(context) {
          let label = context.label || ''
          if (label) {
            label += ': '
          }
          label += '¥' + context.parsed.toLocaleString('zh-CN')
          return label
        }
      }
    }
  }
}

const scoreChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    tooltip: {
      callbacks: {
        label: function(context) {
          return '评分: ' + context.parsed.y
        }
      }
    }
  },
  scales: {
    x: {
      display: true,
      title: {
        display: true,
        text: '日期'
      }
    },
    y: {
      display: true,
      title: {
        display: true,
        text: '评分'
      },
      min: 0,
      max: 100
    }
  }
}

const capitalChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    tooltip: {
      callbacks: {
        label: function(context) {
          return '总资产: ¥' + context.parsed.y.toLocaleString('zh-CN')
        }
      }
    }
  },
  scales: {
    x: {
      display: true,
      title: {
        display: true,
        text: '日期'
      }
    },
    y: {
      display: true,
      title: {
        display: true,
        text: '金额 (元)'
      },
      ticks: {
        callback: function(value) {
          return '¥' + (value / 10000) + '万'
        }
      }
    }
  }
}

const amountChartData = computed(() => {
  const records = [...positionRecords.value].reverse()
  
  return {
    labels: records.map(r => r.record_date),
    datasets: [
      {
        label: '红利',
        data: records.map(r => r.dividend_amount),
        borderColor: '#667eea',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.4,
        fill: true
      },
      {
        label: '宽基',
        data: records.map(r => r.broad_market_amount),
        borderColor: '#f093fb',
        backgroundColor: 'rgba(240, 147, 251, 0.1)',
        tension: 0.4,
        fill: true
      },
      {
        label: '卫星',
        data: records.map(r => r.satellite_amount),
        borderColor: '#4facfe',
        backgroundColor: 'rgba(79, 172, 254, 0.1)',
        tension: 0.4,
        fill: true
      },
      {
        label: '现金',
        data: records.map(r => r.cash_amount),
        borderColor: '#43e97b',
        backgroundColor: 'rgba(67, 233, 123, 0.1)',
        tension: 0.4,
        fill: true
      }
    ]
  }
})

const ratioChartData = computed(() => {
  const records = [...positionRecords.value].reverse()
  
  return {
    labels: records.map(r => r.record_date),
    datasets: [
      {
        label: '红利',
        data: records.map(r => r.dividend_ratio),
        backgroundColor: 'rgba(102, 126, 234, 0.8)',
        borderColor: '#667eea'
      },
      {
        label: '宽基',
        data: records.map(r => r.broad_market_ratio),
        backgroundColor: 'rgba(240, 147, 251, 0.8)',
        borderColor: '#f093fb'
      },
      {
        label: '卫星',
        data: records.map(r => r.satellite_ratio),
        backgroundColor: 'rgba(79, 172, 254, 0.8)',
        borderColor: '#4facfe'
      },
      {
        label: '现金',
        data: records.map(r => r.cash_ratio),
        backgroundColor: 'rgba(67, 233, 123, 0.8)',
        borderColor: '#43e97b'
      }
    ]
  }
})

const pieChartData = computed(() => {
  if (positionRecords.value.length === 0) return { labels: [], datasets: [] }
  
  const latest = positionRecords.value[0]
  
  return {
    labels: ['红利', '宽基', '卫星', '现金'],
    datasets: [
      {
        data: [
          latest.dividend_amount,
          latest.broad_market_amount,
          latest.satellite_amount,
          latest.cash_amount
        ],
        backgroundColor: [
          'rgba(102, 126, 234, 0.8)',
          'rgba(240, 147, 251, 0.8)',
          'rgba(79, 172, 254, 0.8)',
          'rgba(67, 233, 123, 0.8)'
        ],
        borderColor: [
          '#667eea',
          '#f093fb',
          '#4facfe',
          '#43e97b'
        ]
      }
    ]
  }
})

const scoreChartData = computed(() => {
  const records = [...positionRecords.value].reverse()
  
  return {
    labels: records.map(r => r.record_date),
    datasets: [
      {
        label: '市场评分',
        data: records.map(r => r.market_score),
        borderColor: '#e6a23c',
        backgroundColor: 'rgba(230, 162, 60, 0.1)',
        tension: 0.4,
        fill: true
      }
    ]
  }
})

const capitalChartData = computed(() => {
  const records = [...positionRecords.value].reverse()
  
  return {
    labels: records.map(r => r.record_date),
    datasets: [
      {
        label: '总资产',
        data: records.map(r => r.total_capital),
        borderColor: '#409eff',
        backgroundColor: 'rgba(64, 158, 255, 0.1)',
        tension: 0.4,
        fill: true
      }
    ]
  }
})

const loadStrategies = async () => {
  try {
    strategies.value = await window.electronAPI.getStrategies()
    if (strategies.value.length > 0) {
      selectedStrategyId.value = strategies.value[0].id
      loadChartData()
    }
  } catch (error) {
    console.error('加载策略列表失败:', error)
  }
}

const loadChartData = async () => {
  if (!selectedStrategyId.value) return
  
  try {
    positionRecords.value = await window.electronAPI.getPositionRecords(selectedStrategyId.value, 100)
  } catch (error) {
    console.error('加载图表数据失败:', error)
  }
}

onMounted(() => {
  loadStrategies()
})
</script>

<style scoped>
.charts {
  padding: 0;
}

.card-header {
  display: flex;
  align-items: center;
}

.chart-controls {
  display: flex;
  align-items: center;
}

.charts-container {
  margin-top: 20px;
}

.chart-wrapper {
  height: 300px;
}
</style>
