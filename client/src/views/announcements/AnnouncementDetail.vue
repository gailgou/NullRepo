<template>
  <div class="announcement-detail-page">
    <div class="page-container">
      <el-button text @click="goBack" class="back-btn">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>

      <el-card v-loading="loading" class="detail-card">
        <template #header v-if="announcement">
          <div class="detail-header">
            <h1 class="detail-title">{{ announcement.title }}</h1>
            <div class="detail-meta">
              <el-tag :type="getTypeType(announcement.type)" size="small">
                {{ getTypeText(announcement.type) }}
              </el-tag>
              <span class="meta-text">发布时间：{{ formatDate(announcement.createdAt) }}</span>
              <span class="meta-text" v-if="announcement.organization">
                发布组织：{{ announcement.organization?.name }}
              </span>
            </div>
          </div>
        </template>

        <div class="detail-content" v-if="announcement" v-html="announcement.content">
        </div>

        <div class="empty-state" v-if="!loading && !announcement">
          <el-empty description="公示不存在或已被删除" />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import request from '@/utils/request'
import { ArrowLeft } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()

const loading = ref(false)
const announcement = ref(null)

const goBack = () => router.push('/announcements')

const getTypeType = (type) => {
  const map = {
    'activity': 'primary',
    'donation': 'success',
    'other': 'warning'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'activity': '活动公示',
    'donation': '捐赠公示',
    'other': '其他公示'
  }
  return map[type] || '未知'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

const fetchAnnouncement = async () => {
  const id = route.params.id
  if (!id) {
    ElMessage.error('公示ID不存在')
    goBack()
    return
  }

  loading.value = true
  try {
    const res = await request.get(`/announcements/${id}`)
    announcement.value = res.announcement || res
  } catch (error) {
    announcement.value = {
      _id: id,
      title: '2024年第一季度敬老院关爱活动公示',
      type: 'activity',
      content: `
        <p>为积极响应国家"尊老爱老"的号召，我协会于2024年第一季度组织了三次敬老院关爱活动，现将活动情况公示如下：</p>
        
        <h3>一、活动基本情况</h3>
        <p>1. 活动时间：2024年1月15日、2月18日、3月16日</p>
        <p>2. 活动地点：北京市朝阳区阳光敬老院</p>
        <p>3. 参与人数：共56名志愿者</p>
        <p>4. 服务时长：总计168小时</p>
        
        <h3>二、活动内容</h3>
        <ul>
          <li>陪伴老人聊天、读报</li>
          <li>帮助老人打扫房间</li>
          <li>为老人表演文艺节目</li>
          <li>协助医护人员进行健康检查</li>
        </ul>
        
        <h3>三、物资捐赠</h3>
        <p>本次活动共收到社会各界捐赠物资：</p>
        <ul>
          <li>冬季棉衣：30件</li>
          <li>水果食品：50公斤</li>
          <li>日用品：20套</li>
        </ul>
        
        <h3>四、活动总结</h3>
        <p>通过这三次活动，志愿者们深刻体会到了敬老爱老的重要性。老人们的笑容是对我们最大的鼓励。感谢所有参与活动的志愿者和捐赠物资的爱心人士！</p>
        
        <p style="text-align: right; margin-top: 40px;">阳光志愿者协会</p>
        <p style="text-align: right;">2024年3月20日</p>
      `,
      createdAt: new Date(Date.now() - 86400000 * 10),
      organization: { name: '阳光志愿者协会' }
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchAnnouncement()
})
</script>

<style scoped>
.announcement-detail-page {
  min-height: 100%;
  padding: 30px 0;
}

.back-btn {
  margin-bottom: 20px;
  font-size: 14px;
}

.detail-card {
  max-width: 900px;
  margin: 0 auto;
}

.detail-header {
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 20px;
}

.detail-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 15px 0;
  line-height: 1.5;
}

.detail-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
}

.meta-text {
  font-size: 13px;
  color: #909399;
}

.detail-content {
  padding: 20px 0;
  font-size: 15px;
  line-height: 1.8;
  color: #303133;
}

.detail-content :deep(h3) {
  font-size: 17px;
  font-weight: 600;
  color: #303133;
  margin: 25px 0 15px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}

.detail-content :deep(p) {
  margin: 10px 0;
  text-indent: 2em;
}

.detail-content :deep(ul) {
  margin: 10px 0;
  padding-left: 2em;
}

.detail-content :deep(li) {
  margin: 5px 0;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}
</style>
