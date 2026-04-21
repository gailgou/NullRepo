<template>
  <div class="statistics-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>统计筛选</span>
          </template>
          
          <el-form inline :model="filterForm">
            <el-form-item label="班级">
              <el-select
                v-model="filterForm.classId"
                placeholder="请选择班级"
                clearable
                style="width: 200px"
                @change="loadStatistics"
              >
                <el-option
                  v-for="cls in classes"
                  :key="cls._id"
                  :label="cls.name"
                  :value="cls._id"
                />
              </el-select>
            </el-form-item>
            
            <el-form-item label="日期范围">
              <el-date-picker
                v-model="dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                style="width: 280px"
                @change="loadStatistics"
              />
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="loadStatistics">
                <el-icon><Search /></el-icon>
                查询
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon icon-blue">
              <el-icon size="24"><Calendar /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.class?.totalDays || 0 }}</div>
              <div class="stat-label">考勤天数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon icon-green">
              <el-icon size="24"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.class?.totalStudents || 0 }}</div>
              <div class="stat-label">学生人数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon icon-purple">
              <el-icon size="24"><TrendCharts /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.attendanceRate || 0 }}%</div>
              <div class="stat-label">出勤率</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-icon icon-orange">
              <el-icon size="24"><List /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.summary?.total || 0 }}</div>
              <div class="stat-label">总记录数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>考勤状态统计</span>
          </template>
          
          <div v-if="statistics.summary" class="status-stats">
            <el-row :gutter="10">
              <el-col :span="8">
                <div class="status-card success">
                  <div class="status-count">{{ statistics.summary.normal || 0 }}</div>
                  <div class="status-label">正常</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="status-card warning">
                  <div class="status-count">{{ statistics.summary.late || 0 }}</div>
                  <div class="status-label">迟到</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="status-card warning">
                  <div class="status-count">{{ statistics.summary.early_leave || 0 }}</div>
                  <div class="status-label">早退</div>
                </div>
              </el-col>
            </el-row>
            <el-row :gutter="10" style="margin-top: 10px">
              <el-col :span="8">
                <div class="status-card danger">
                  <div class="status-count">{{ statistics.summary.absent || 0 }}</div>
                  <div class="status-label">缺勤</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="status-card info">
                  <div class="status-count">{{ statistics.summary.leave || 0 }}</div>
                  <div class="status-label">请假</div>
                </div>
              </el-col>
            </el-row>
          </div>
          
          <el-empty v-else description="暂无统计数据" />
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>学生考勤排行</span>
          </template>
          
          <el-table :data="statistics.studentStats || []" style="width: 100%">
            <el-table-column label="排名" width="60">
              <template #default="scope">
                <el-tag v-if="scope.$index < 3" :type="getRankType(scope.$index)">
                  {{ scope.$index + 1 }}
                </el-tag>
                <span v-else>{{ scope.$index + 1 }}</span>
              </template>
            </el-table-column>
            <el-table-column label="姓名" min-width="100">
              <template #default="scope">
                {{ scope.row.student?.name || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="学号" min-width="100">
              <template #default="scope">
                {{ scope.row.student?.studentId || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="出勤率" min-width="100">
              <template #default="scope">
                <el-progress
                  :percentage="parseFloat(scope.row.attendanceRate) || 0"
                  :color="getProgressColor(scope.row.attendanceRate)"
                />
              </template>
            </el-table-column>
            <el-table-column label="状态" min-width="120">
              <template #default="scope">
                <el-tag size="small" type="success">
                  正常: {{ scope.row.normal }}
                </el-tag>
                <el-tag size="small" type="warning" style="margin-left: 5px">
                  迟/早: {{ scope.row.late + scope.row.early_leave }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          
          <el-empty v-if="!statistics.studentStats || statistics.studentStats.length === 0" description="暂无排行数据" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { statisticsApi, classApi } from '@/api'

const userStore = useUserStore()
const isTeacher = computed(() => userStore.isTeacher)

const classes = ref([])
const filterForm = reactive({
  classId: ''
})
const dateRange = ref([])
const statistics = ref({})

const loadClasses = async () => {
  try {
    const response = await classApi.getAll()
    classes.value = response.data.classes || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const loadStatistics = async () => {
  if (!filterForm.classId) {
    statistics.value = {}
    return
  }
  
  try {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const response = await statisticsApi.getClassStats(filterForm.classId, params)
    statistics.value = response.data.statistics || {}
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

const getRankType = (index) => {
  const types = ['warning', 'info', '']
  return types[index] || ''
}

const getProgressColor = (rate) => {
  const rateNum = parseFloat(rate) || 0
  if (rateNum >= 90) return '#67c23a'
  if (rateNum >= 70) return '#e6a23c'
  return '#f56c6c'
}

onMounted(() => {
  loadClasses()
})
</script>

<style scoped>
.stat-item {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.icon-blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.icon-green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.icon-purple {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.icon-orange {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.stat-info {
  margin-left: 15px;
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

.status-stats {
  padding: 10px 0;
}

.status-card {
  text-align: center;
  padding: 20px;
  border-radius: 8px;
}

.status-card.success {
  background: #f0f9eb;
}

.status-card.warning {
  background: #fdf6ec;
}

.status-card.danger {
  background: #fef0f0;
}

.status-card.info {
  background: #f4f4f5;
}

.status-count {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.status-label {
  font-size: 14px;
  color: #606266;
  margin-top: 8px;
}
</style>
