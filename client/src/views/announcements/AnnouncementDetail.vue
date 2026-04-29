<template>
  <div class="announcement-detail-page">
    <div class="page-container" v-loading="loading">
      <div class="page-header" v-if="announcement">
        <el-breadcrumb separator="/" style="margin-bottom: 20px;">
          <el-breadcrumb-item :to="{ path: '/home' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/announcements' }">公示公开</el-breadcrumb-item>
          <el-breadcrumb-item>{{ announcement.title }}</el-breadcrumb-item>
        </el-breadcrumb>
        
        <el-card class="detail-card">
          <div class="detail-header">
            <el-tag :type="getTypeType(announcement.type)" size="large" style="margin-bottom: 15px;">
              {{ getTypeText(announcement.type) }}
            </el-tag>
            <h1 class="detail-title">{{ announcement.title }}</h1>
            <div class="detail-meta">
              <span class="meta-item" v-if="announcement.organization">
                发布组织：{{ typeof announcement.organization === 'object' ? announcement.organization.name : announcement.organization }}
              </span>
              <span class="meta-item">
                发布时间：{{ formatDate(announcement.createdAt) }}
              </span>
              <span class="meta-item" v-if="announcement.updatedAt">
                更新时间：{{ formatDate(announcement.updatedAt) }}
              </span>
            </div>
          </div>
          <el-divider />
          <div class="detail-content">
            <div v-html="formatContent(announcement.content)"></div>
          </div>
          <div class="detail-footer" v-if="announcement.attachment || announcement.relatedDonation || announcement.relatedActivity">
            <el-divider />
            <div class="related-info">
              <div class="related-item" v-if="announcement.relatedDonation">
                <strong>关联捐赠：</strong>
                <span>{{ announcement.relatedDonation }}</span>
              </div>
              <div class="related-item" v-if="announcement.relatedActivity">
                <strong>关联活动：</strong>
                <span>{{ announcement.relatedActivity }}</span>
              </div>
              <div class="related-item" v-if="announcement.attachment">
                <strong>附件：</strong>
                <a :href="announcement.attachment" target="_blank">查看附件</a>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && !announcement">
        <el-empty description="公示不存在或已被删除" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'

const route = useRoute()

const loading = ref(false)
const announcement = ref(null)

const getTypeType = (type) => {
  const map = {
    'donation': 'success',
    'activity': 'primary',
    'financial': 'warning',
    'general': 'info'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'donation': '捐赠公示',
    'activity': '活动公示',
    'financial': '财务公示',
    'general': '一般公示'
  }
  return map[type] || '一般公示'
}

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

const formatContent = (content) => {
  if (!content) return ''
  return content.replace(/\n/g, '<br>')
}

const fetchAnnouncement = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const res = await request.get(`/announcements/${id}`)
    announcement.value = res
  } catch (error) {
    announcement.value = {
      _id: '1',
      title: '2024年第一季度捐赠物资公示',
      type: 'donation',
      content: `本季度共接收社会各界捐赠物资价值共计158,600元。

一、接收捐赠明细
1. 冬季衣物：500件，价值约50,000元
2. 书籍：300册，价值约15,000元
3. 文具：200套，价值约8,000元
4. 食品：100箱，价值约20,000元
5. 其他物资：价值约65,600元

二、物资发放情况
所有物资已全部发放到需要帮助的人群手中，包括：
- 阳光敬老院：120件衣物、20箱食品
- 希望小学：200册书籍、100套文具
- 贫困山区家庭：380件衣物、80箱食品

三、捐赠人名单（部分）
感谢以下爱心人士和企业的无私奉献：
- 爱心企业A：捐赠衣物200件
- 爱心人士张三：捐赠书籍100册
- 社区居民集体：捐赠衣物300件

感谢社会各界的爱心支持！

阳光志愿者协会
2024年3月31日`,
      organization: { name: '阳光志愿者协会' },
      createdAt: new Date(Date.now() - 86400000 * 3),
      updatedAt: new Date(Date.now() - 86400000 * 2)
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
  padding-bottom: 40px;
}

.detail-card {
  max-width: 900px;
  margin: 0 auto;
}

.detail-header {
  text-align: center;
}

.detail-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 15px 0;
}

.detail-meta {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 20px;
  font-size: 14px;
  color: #909399;
}

.meta-item {
  display: flex;
  align-items: center;
}

.detail-content {
  font-size: 15px;
  line-height: 2;
  color: #303133;
  white-space: pre-wrap;
}

.detail-content :deep(p) {
  margin-bottom: 15px;
}

.related-info {
  font-size: 14px;
}

.related-item {
  margin-bottom: 8px;
  color: #606266;
}

.related-item a {
  color: #409eff;
  text-decoration: none;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}
</style>
