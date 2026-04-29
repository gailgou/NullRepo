<template>
  <div class="announcement-list-page">
    <div class="page-container">
      <div class="page-header">
        <h1 class="page-title">公示公开</h1>
        <p class="page-desc">查看公益组织的捐赠物资与活动情况公示</p>
      </div>
      
      <div class="filter-section">
        <el-select v-model="filterType" placeholder="公示类型" clearable style="width: 180px; margin-right: 15px;" @change="fetchAnnouncements">
          <el-option label="捐赠公示" value="donation" />
          <el-option label="活动公示" value="activity" />
          <el-option label="财务公示" value="financial" />
          <el-option label="一般公示" value="general" />
        </el-select>
      </div>

      <div class="announcement-list" v-loading="loading">
        <el-card 
          class="announcement-card card-hover" 
          shadow="hover"
          v-for="announcement in announcements" 
          :key="announcement._id"
          @click="goDetail(announcement._id)"
        >
          <div class="card-content">
            <div class="card-left">
              <div class="type-icon" :class="`type-${announcement.type}`">
                <el-icon :size="24">
                  <component :is="getTypeIcon(announcement.type)" />
                </el-icon>
              </div>
            </div>
            <div class="card-middle">
              <div class="card-header">
                <el-tag :type="getTypeTagType(announcement.type)" size="small">
                  {{ getTypeText(announcement.type) }}
                </el-tag>
                <span class="publish-date">{{ formatDate(announcement.createdAt) }}</span>
              </div>
              <h3 class="announcement-title">{{ announcement.title }}</h3>
              <p class="announcement-summary">{{ truncate(announcement.content, 100) }}</p>
              <div class="card-footer">
                <span class="org-name" v-if="announcement.organization">
                  发布组织：{{ typeof announcement.organization === 'object' ? announcement.organization.name : '公益组织' }}
                </span>
              </div>
            </div>
            <div class="card-right">
              <el-icon class="arrow-icon"><ArrowRight /></el-icon>
            </div>
          </div>
        </el-card>
      </div>

      <div class="empty-state" v-if="!loading && announcements.length === 0">
        <el-empty description="暂无公示数据" />
      </div>

      <div class="pagination-section" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'
import { 
  ArrowRight, 
  Present, 
  Calendar, 
  Money, 
  Document 
} from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const announcements = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const filterType = ref('')

const goDetail = (id) => {
  router.push(`/announcements/${id}`)
}

const getTypeIcon = (type) => {
  const map = {
    'donation': Present,
    'activity': Calendar,
    'financial': Money,
    'general': Document
  }
  return map[type] || Document
}

const getTypeTagType = (type) => {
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
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const truncate = (text, length) => {
  if (!text) return ''
  if (text.length <= length) return text
  return text.substring(0, length) + '...'
}

const fetchAnnouncements = async () => {
  loading.value = true
  try {
    let url = `/announcements?page=${currentPage.value}&limit=${pageSize.value}`
    if (filterType.value) {
      url += `&type=${filterType.value}`
    }
    
    const res = await request.get(url)
    announcements.value = res.announcements || []
    total.value = res.total || 0
  } catch (error) {
    announcements.value = [
      {
        _id: '1',
        title: '2024年第一季度捐赠物资公示',
        content: '本季度共接收社会各界捐赠物资价值共计158,600元。其中包括：冬季衣物500件、书籍300册、文具200套、食品100箱等。所有物资已全部发放到需要帮助的人群手中。',
        type: 'donation',
        createdAt: new Date(Date.now() - 86400000 * 3),
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '2',
        title: '敬老院关爱活动完成公示',
        content: '2024年1月15日，我协会组织了20名志愿者前往阳光敬老院开展关爱活动。活动内容包括：陪伴老人聊天、帮助打扫卫生、表演节目等。服务时长共计80小时。',
        type: 'activity',
        createdAt: new Date(Date.now() - 86400000 * 7),
        organization: { name: '阳光志愿者协会' }
      },
      {
        _id: '3',
        title: '2024年度财务报告公示',
        content: '一、收入情况：本年度总收入1,280,000元，其中社会捐赠850,000元，政府补贴380,000元，其他收入50,000元。二、支出情况：本年度总支出1,150,000元，其中公益项目支出800,000元，运营成本350,000元。',
        type: 'financial',
        createdAt: new Date(Date.now() - 86400000 * 15),
        organization: { name: '爱心基金会' }
      },
      {
        _id: '4',
        title: '关于2024年春节假期安排的通知',
        content: '根据国家法定节假日安排，本协会将于2024年2月10日至2月17日放假，假期期间暂停接收捐赠和咨询。紧急事务请联系值班电话：138****8888。',
        type: 'general',
        createdAt: new Date(Date.now() - 86400000 * 20),
        organization: { name: '阳光志愿者协会' }
      }
    ]
    total.value = 4
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  fetchAnnouncements()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchAnnouncements()
}

onMounted(() => {
  fetchAnnouncements()
})
</script>

<style scoped>
.announcement-list-page {
  min-height: 100%;
  padding-bottom: 40px;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}

.announcement-list {
  margin-bottom: 30px;
}

.announcement-card {
  margin-bottom: 15px;
  cursor: pointer;
}

.card-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.card-left {
  flex-shrink: 0;
}

.type-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.type-donation {
  background: linear-gradient(135deg, #67c23a20 0%, #67c23a40 100%);
  color: #67c23a;
}

.type-activity {
  background: linear-gradient(135deg, #409eff20 0%, #409eff40 100%);
  color: #409eff;
}

.type-financial {
  background: linear-gradient(135deg, #e6a23c20 0%, #e6a23c40 100%);
  color: #e6a23c;
}

.type-general {
  background: linear-gradient(135deg, #90939920 0%, #90939940 100%);
  color: #909399;
}

.card-middle {
  flex: 1;
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.publish-date {
  font-size: 13px;
  color: #909399;
}

.announcement-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.announcement-summary {
  font-size: 14px;
  color: #606266;
  margin: 0 0 10px 0;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  align-items: center;
}

.org-name {
  font-size: 13px;
  color: #909399;
}

.card-right {
  flex-shrink: 0;
}

.arrow-icon {
  color: #c0c4cc;
  font-size: 20px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination-section {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}
</style>
