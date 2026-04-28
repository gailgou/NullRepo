<template>
  <div>
    <div class="admin-dashboard-cards">
      <div class="admin-dashboard-card">
        <div class="admin-dashboard-card-value" style="color: #e6a23c;">
          {{ dashboardData.pending_posts }}
        </div>
        <div class="admin-dashboard-card-label">待审核帖子</div>
      </div>
      <div class="admin-dashboard-card">
        <div class="admin-dashboard-card-value" style="color: #f56c6c;">
          {{ dashboardData.pending_reports }}
        </div>
        <div class="admin-dashboard-card-label">待处理举报</div>
      </div>
      <div class="admin-dashboard-card">
        <div class="admin-dashboard-card-value" style="color: #67c23a;">
          {{ dashboardData.approved_posts }}
        </div>
        <div class="admin-dashboard-card-label">已通过帖子</div>
      </div>
      <div class="admin-dashboard-card">
        <div class="admin-dashboard-card-value" style="color: #909399;">
          {{ dashboardData.removed_posts }}
        </div>
        <div class="admin-dashboard-card-label">已下架帖子</div>
      </div>
    </div>
    
    <div class="card">
      <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">快速操作</h3>
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <el-button type="primary" @click="goTo('/admin/review')">
          <el-icon><DocumentChecked /></el-icon>
          审核待处理帖子
        </el-button>
        <el-button type="warning" @click="goTo('/admin/reports')">
          <el-icon><Warning /></el-icon>
          处理举报
        </el-button>
        <el-button @click="goTo('/admin/posts')">
          <el-icon><List /></el-icon>
          查看所有帖子
        </el-button>
      </div>
    </div>
    
    <div class="card">
      <h3 style="margin-bottom: 16px; font-size: 16px; color: #303133;">平台统计</h3>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="总帖子数">
          {{ dashboardData.total_posts }}
        </el-descriptions-item>
        <el-descriptions-item label="待审核">
          <el-tag type="warning">{{ dashboardData.pending_posts }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="已通过">
          <el-tag type="success">{{ dashboardData.approved_posts }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="已下架">
          <el-tag type="info">{{ dashboardData.removed_posts }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="待处理举报">
          <el-tag type="danger">{{ dashboardData.pending_reports }}</el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { DocumentChecked, Warning, List } from '@element-plus/icons-vue'
import { getDashboard } from '@/api/admin'

const router = useRouter()

const dashboardData = ref({
  pending_posts: 0,
  pending_reports: 0,
  total_posts: 0,
  approved_posts: 0,
  removed_posts: 0
})

const goTo = (path) => {
  router.push(path)
}

const fetchDashboard = async () => {
  try {
    const res = await getDashboard()
    dashboardData.value = res.data
  } catch (error) {
    console.error('获取仪表盘数据失败:', error)
  }
}

onMounted(() => {
  fetchDashboard()
})
</script>
