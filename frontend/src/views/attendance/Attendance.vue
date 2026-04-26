<template>
  <div class="attendance">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>今日考勤状态</span>
          </template>
          <div class="attendance-status">
            <div class="time-display">
              <div class="current-time">{{ currentTime }}</div>
              <div class="current-date">{{ currentDate }}</div>
            </div>
            
            <div class="clock-buttons">
              <el-button
                type="primary"
                size="large"
                :disabled="!canClockIn"
                :loading="clockingIn"
                @click="handleClockIn"
                style="width: 150px"
              >
                <el-icon><ArrowUp /></el-icon>
                上班打卡
              </el-button>
              <el-button
                type="success"
                size="large"
                :disabled="!canClockOut"
                :loading="clockingOut"
                @click="handleClockOut"
                style="width: 150px"
              >
                <el-icon><ArrowDown /></el-icon>
                下班打卡
              </el-button>
            </div>

            <div class="status-cards">
              <div class="status-card">
                <div class="status-label">上班打卡</div>
                <div class="status-value" :class="clockInStatus.class">
                  {{ clockInStatus.text }}
                </div>
                <div v-if="todayAttendance?.clockIn" class="status-time">
                  {{ formatTime(todayAttendance.clockIn) }}
                </div>
              </div>
              <div class="status-card">
                <div class="status-label">下班打卡</div>
                <div class="status-value" :class="clockOutStatus.class">
                  {{ clockOutStatus.text }}
                </div>
                <div v-if="todayAttendance?.clockOut" class="status-time">
                  {{ formatTime(todayAttendance.clockOut) }}
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>位置信息</span>
          </template>
          <div class="location-info">
            <div v-if="locationLoading" class="loading-location">
              <el-icon class="is-loading"><Loading /></el-icon>
              <span>正在获取位置...</span>
            </div>
            <div v-else-if="userLocation" class="location-detail">
              <div class="location-item">
                <span class="label">当前位置：</span>
                <span class="value">{{ userLocation.address || '未知地址' }}</span>
              </div>
              <div class="location-item">
                <span class="label">纬度：</span>
                <span class="value">{{ userLocation.latitude }}</span>
              </div>
              <div class="location-item">
                <span class="label">经度：</span>
                <span class="value">{{ userLocation.longitude }}</span>
              </div>
              <div class="location-item">
                <span class="label">最近打卡点：</span>
                <span class="value" :class="locationValid ? 'valid' : 'invalid'">
                  {{ closestLocation?.name || '无' }}
                  <span v-if="closestLocation">
                    (距离 {{ Math.round(closestLocation.distance) }} 米)
                  </span>
                </span>
              </div>
            </div>
            <div v-else class="location-error">
              <el-icon><Warning /></el-icon>
              <span>无法获取位置信息，请确保浏览器已授权定位权限</span>
            </div>
          </div>
        </el-card>

        <el-card style="margin-top: 20px">
          <template #header>
            <span>考勤规则</span>
          </template>
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="上班时间">{{ rule?.morningShiftStart || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="下班时间">{{ rule?.afternoonShiftEnd || '未设置' }}</el-descriptions-item>
            <el-descriptions-item label="迟到判定">超过上班时间 {{ rule?.lateThreshold || 5 }} 分钟</el-descriptions-item>
            <el-descriptions-item label="早退判定">提前下班时间 {{ rule?.earlyLeaveThreshold || 5 }} 分钟</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>打卡地点列表</span>
          </template>
          <el-table :data="locations" style="width: 100%" :empty-text="暂无打卡地点">
            <el-table-column prop="name" label="地点名称" width="200" />
            <el-table-column prop="address" label="地址" />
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
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { attendanceApi, ruleApi, locationApi } from '@/api'

const currentTime = ref('')
const currentDate = ref('')
const todayAttendance = ref(null)
const rule = ref(null)
const locations = ref([])
const userLocation = ref(null)
const closestLocation = ref(null)
const locationValid = ref(false)
const locationLoading = ref(true)
const clockingIn = ref(false)
const clockingOut = ref(false)

let timeInterval = null

const clockInStatus = computed(() => {
  if (!todayAttendance.value) {
    return { text: '未打卡', class: 'status-pending' }
  }
  if (todayAttendance.value.clockIn) {
    if (todayAttendance.value.status === 'late') {
      return { text: '迟到', class: 'status-late' }
    }
    return { text: '正常', class: 'status-normal' }
  }
  return { text: '未打卡', class: 'status-pending' }
})

const clockOutStatus = computed(() => {
  if (!todayAttendance.value) {
    return { text: '未打卡', class: 'status-pending' }
  }
  if (todayAttendance.value.clockOut) {
    if (todayAttendance.value.status === 'early_leave') {
      return { text: '早退', class: 'status-early' }
    }
    return { text: '正常', class: 'status-normal' }
  }
  return { text: '未打卡', class: 'status-pending' }
})

const canClockIn = computed(() => {
  return userLocation.value && locationValid.value && !todayAttendance.value?.clockIn
})

const canClockOut = computed(() => {
  return userLocation.value && locationValid.value && 
         todayAttendance.value?.clockIn && !todayAttendance.value?.clockOut
})

const updateTime = () => {
  const now = dayjs()
  currentTime.value = now.format('HH:mm:ss')
  currentDate.value = now.format('YYYY年MM月DD日 dddd')
}

const getDeviceInfo = () => {
  const userAgent = navigator.userAgent
  let deviceType = 'desktop'
  let deviceModel = 'Unknown'
  let osVersion = 'Unknown'

  if (/Android/.test(userAgent)) {
    deviceType = 'android'
    const match = userAgent.match(/Android\s([\d.]+)/)
    if (match) osVersion = match[1]
  } else if (/iPhone|iPad|iPod/.test(userAgent)) {
    deviceType = 'ios'
    const match = userAgent.match(/OS\s([\d_]+)/)
    if (match) osVersion = match[1].replace(/_/g, '.')
    if (/iPad/.test(userAgent)) {
      deviceModel = 'iPad'
    } else if (/iPod/.test(userAgent)) {
      deviceModel = 'iPod'
    } else {
      deviceModel = 'iPhone'
    }
  } else if (/Mac/.test(userAgent)) {
    deviceType = 'macos'
    const match = userAgent.match(/Mac\sOS\sX\s([\d_.]+)/)
    if (match) osVersion = match[1].replace(/_/g, '.')
  } else if (/Windows/.test(userAgent)) {
    deviceType = 'windows'
    const match = userAgent.match(/Windows\sNT\s([\d.]+)/)
    if (match) osVersion = match[1]
  } else if (/Linux/.test(userAgent)) {
    deviceType = 'linux'
  }

  return {
    deviceType,
    deviceModel,
    osVersion,
    appVersion: '1.0.0',
    ipAddress: ''
  }
}

const getLocation = () => {
  locationLoading.value = true
  
  if (!navigator.geolocation) {
    locationLoading.value = false
    ElMessage.warning('您的浏览器不支持地理定位')
    return
  }

  navigator.geolocation.getCurrentPosition(
    async (position) => {
      userLocation.value = {
        latitude: position.coords.latitude,
        longitude: position.coords.longitude,
        address: `纬度: ${position.coords.latitude.toFixed(6)}, 经度: ${position.coords.longitude.toFixed(6)}`
      }

      try {
        const res = await locationApi.getAll({ isActive: true })
        locations.value = res.locations || []

        if (locations.value.length > 0) {
          checkLocationValid()
        }
      } catch (error) {
        console.error('Get locations error:', error)
      } finally {
        locationLoading.value = false
      }
    },
    (error) => {
      locationLoading.value = false
      let message = '无法获取位置信息'
      switch (error.code) {
        case error.PERMISSION_DENIED:
          message = '用户拒绝了地理定位请求'
          break
        case error.POSITION_UNAVAILABLE:
          message = '位置信息不可用'
          break
        case error.TIMEOUT:
          message = '获取位置超时'
          break
      }
      ElMessage.warning(message)
    },
    {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 0
    }
  )
}

const checkLocationValid = () => {
  if (!userLocation.value || locations.value.length === 0) {
    locationValid.value = false
    closestLocation.value = null
    return
  }

  let minDistance = Infinity
  let closest = null

  for (const loc of locations.value) {
    if (!loc.isActive) continue
    
    const distance = calculateDistance(
      userLocation.value.latitude,
      userLocation.value.longitude,
      loc.latitude,
      loc.longitude
    )

    if (distance < minDistance) {
      minDistance = distance
      closest = { ...loc, distance }
    }
  }

  closestLocation.value = closest
  locationValid.value = closest && closest.distance <= closest.radius
}

const calculateDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371000
  const dLat = toRadians(lat2 - lat1)
  const dLon = toRadians(lon2 - lon1)
  
  const a = 
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRadians(lat1)) * Math.cos(toRadians(lat2)) * 
    Math.sin(dLon / 2) * Math.sin(dLon / 2)
  
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
  const distance = R * c
  
  return distance
}

const toRadians = (degrees) => {
  return degrees * (Math.PI / 180)
}

const formatTime = (time) => {
  return dayjs(time).format('HH:mm:ss')
}

const loadAttendanceData = async () => {
  try {
    const [attendanceRes, ruleRes] = await Promise.all([
      attendanceApi.getToday(),
      ruleApi.getDefault().catch(() => ({ rule: null }))
    ])
    todayAttendance.value = attendanceRes.attendance
    rule.value = ruleRes.rule
  } catch (error) {
    console.error('Load attendance data error:', error)
  }
}

const handleClockIn = async () => {
  if (!userLocation.value) {
    ElMessage.warning('请先获取位置信息')
    return
  }

  if (!locationValid.value) {
    ElMessage.warning('当前位置不在打卡范围内')
    return
  }

  clockingIn.value = true
  try {
    const device = getDeviceInfo()
    const res = await attendanceApi.clockIn({
      latitude: userLocation.value.latitude,
      longitude: userLocation.value.longitude,
      address: userLocation.value.address,
      device
    })
    ElMessage.success(res.message || '上班打卡成功')
    await loadAttendanceData()
  } catch (error) {
    console.error('Clock in error:', error)
  } finally {
    clockingIn.value = false
  }
}

const handleClockOut = async () => {
  if (!userLocation.value) {
    ElMessage.warning('请先获取位置信息')
    return
  }

  if (!locationValid.value) {
    ElMessage.warning('当前位置不在打卡范围内')
    return
  }

  clockingOut.value = true
  try {
    const device = getDeviceInfo()
    const res = await attendanceApi.clockOut({
      latitude: userLocation.value.latitude,
      longitude: userLocation.value.longitude,
      address: userLocation.value.address,
      device
    })
    ElMessage.success(res.message || '下班打卡成功')
    await loadAttendanceData()
  } catch (error) {
    console.error('Clock out error:', error)
  } finally {
    clockingOut.value = false
  }
}

onMounted(() => {
  updateTime()
  timeInterval = setInterval(updateTime, 1000)
  loadAttendanceData()
  getLocation()
})

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval)
  }
})
</script>

<style scoped>
.attendance {
  padding: 0;
}

.time-display {
  text-align: center;
  padding: 20px 0;
}

.current-time {
  font-size: 48px;
  font-weight: 600;
  color: #303133;
}

.current-date {
  font-size: 16px;
  color: #909399;
  margin-top: 10px;
}

.clock-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
  padding: 20px 0;
}

.status-cards {
  display: flex;
  justify-content: center;
  gap: 40px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.status-card {
  text-align: center;
}

.status-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.status-value {
  font-size: 18px;
  font-weight: 600;
}

.status-normal {
  color: #67c23a;
}

.status-pending {
  color: #909399;
}

.status-late {
  color: #e6a23c;
}

.status-early {
  color: #f56c6c;
}

.status-time {
  font-size: 14px;
  color: #606266;
  margin-top: 5px;
}

.loading-location,
.location-error {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 40px 0;
  color: #909399;
}

.loading-location .el-icon,
.location-error .el-icon {
  font-size: 24px;
}

.location-detail {
  padding: 10px 0;
}

.location-item {
  display: flex;
  padding: 8px 0;
  border-bottom: 1px solid #ebeef5;
}

.location-item:last-child {
  border-bottom: none;
}

.location-item .label {
  width: 100px;
  color: #909399;
}

.location-item .value {
  flex: 1;
  color: #303133;
}

.location-item .value.valid {
  color: #67c23a;
}

.location-item .value.invalid {
  color: #f56c6c;
}
</style>
