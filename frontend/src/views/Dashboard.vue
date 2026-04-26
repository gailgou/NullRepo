<template>
  <div class="dashboard">
    <el-row :gutter="20" class="welcome-section">
      <el-col :span="24">
        <el-card>
          <div class="welcome">
            <h2>欢迎回来，{{ userStore.user?.name }}！</h2>
            <p>{{ currentDate }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="stats-section">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon icon-primary">
            <el-icon><Check /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ todayAttendance?.clockIn ? '已打卡' : '未打卡' }}</div>
            <div class="stat-label">今日上班打卡</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon icon-success">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ todayAttendance?.clockOut ? '已打卡' : '未打卡' }}</div>
            <div class="stat-label">今日下班打卡</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon icon-warning">
            <el-icon><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ personalStats?.present || 0 }} 天</div>
            <div class="stat-label">本月出勤天数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon icon-danger">
            <el-icon><Bell /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ pendingMakeUpCards }} 条</div>
            <div class="stat-label">待处理补卡</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>今日考勤规则</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="上班时间">{{ rule?.morningShiftStart || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="下班时间">{{ rule?.afternoonShiftEnd || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="迟到阈值">{{ rule?.lateThreshold || 5 }} 分钟</el-descriptions-item>
            <el-descriptions-item label="早退阈值">{{ rule?.earlyLeaveThreshold || 5 }} 分钟</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>打卡地点</span>
          </template>
          <el-table :data="locations" style="width: 100%" :empty-text="暂无打卡地点">
            <el-table-column prop="name" label="地点名称" />
            <el-table-column prop="address" label="地址" />
            <el-table-column prop="radius" label="打卡范围">
              <template #default="scope">
                {{ scope.row.radius }} 米
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="goToAttendance">
              <el-icon><Clock /></el-icon>
              立即打卡
            </el-button>
            <el-button size="large" @click="goToHistory">
              <el-icon><Document /></el-icon>
              查看考勤历史
            </el-button>
            <el-button size="large" @click="goToMakeUpCard">
              <el-icon><EditPen /></el-icon>
              申请补卡
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import { useUserStore } from '@/stores/user'
import { attendanceApi, ruleApi, locationApi, statisticsApi, makeUpCardApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()

const currentDate = computed(() => dayjs().format('YYYY年MM月DD日 dddd'))

const todayAttendance = ref(null)
const rule = ref(null)
const locations = ref([])
const personalStats = ref(null)
const pendingMakeUpCards = ref(0)

const loadData = async () => {
  try {
    const [attendanceRes, ruleRes, locationsRes, statsRes] = await Promise.all([
      attendanceApi.getToday().catch(() => ({})),
      ruleApi.getDefault().catch(() => ({})),
      locationApi.getAll().catch(() => ({ locations: [] })),
      statisticsApi.getPersonal({
        year: dayjs().year(),
        month: dayjs().month() + 1
      }).catch(() => ({ statistics: {} }))
    ])

    todayAttendance.value = attendanceRes.attendance
    rule.value = ruleRes.rule
    locations.value = locationsRes.locations || []
    personalStats.value = statsRes.statistics

    if (userStore.isApprover) {
      try {
        const pendingRes = await makeUpCardApi.getPending({ limit: 1 })
        pendingMakeUpCards.value = pendingRes.pagination?.totalItems || 0
      } catch (e) {
        pendingMakeUpCards.value = 0
      }
    }
  } catch (error) {
    console.error('Load dashboard data error:', error)
  }
}

const goToAttendance = () => router.push('/attendance')
const goToHistory = () => router.push('/attendance-history')
const goToMakeUpCard = () => router.push('/makeup-card')

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.welcome-section {
  margin-bottom: 20px;
}

.welcome h2 {
  margin: 0 0 10px 0;
  color: #303133;
}

.welcome p {
  margin: 0;
  color: #909399;
}

.stats-section {
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 8px;
}

.stat-card :deep(.el-card__body) {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: #fff;
}

.icon-primary {
  background: linear-gradient(135deg, #409eff, #66b1ff);
}

.icon-success {
  background: linear-gradient(135deg, #67c23a, #85ce61);
}

.icon-warning {
  background: linear-gradient(135deg, #e6a23c, #ebb563);
}

.icon-danger {
  background: linear-gradient(135deg, #f56c6c, #f78989);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.quick-actions {
  display: flex;
  gap: 15px;
}
</style>
