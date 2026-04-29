<template>
  <div class="settings">
    <el-card>
      <template #header>
        <span>系统设置</span>
      </template>

      <el-divider content-position="left">数据同步设置</el-divider>
      
      <el-descriptions :column="1" border>
        <el-descriptions-item label="当前数据库路径">
          <div class="path-display">
            <el-tag size="large" effect="plain">{{ currentDbPath }}</el-tag>
            <el-button type="primary" link @click="selectDbPath">
              <el-icon><FolderOpened /></el-icon>
              更改数据库位置
            </el-button>
          </div>
        </el-descriptions-item>
      </el-descriptions>

      <el-alert type="info" style="margin-top: 20px;" :closable="false">
        <template #title>
          多设备数据同步说明
        </template>
        <p>本系统通过SQLite数据库文件实现多设备数据同步。您可以：</p>
        <ol style="margin: 10px 0 0 20px;">
          <li>将数据库文件存放在云同步目录（如iCloud Drive、OneDrive、Dropbox等）</li>
          <li>在不同设备上选择同一个数据库文件位置</li>
          <li>云盘会自动同步数据库文件，实现多设备数据共享</li>
        </ol>
        <p style="margin-top: 10px;"><strong>注意</strong>：请确保同一时间只有一个设备在访问数据库文件，避免数据冲突。</p>
      </el-alert>

      <el-divider content-position="left">默认调仓阈值</el-divider>

      <el-form :model="settings" label-width="150px">
        <el-form-item label="默认调仓阈值 (分)">
          <el-slider
            v-model="settings.rebalanceThreshold"
            :min="5"
            :max="50"
            :step="5"
            :show-input="true"
            style="width: 400px;"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveSettings">保存设置</el-button>
          <el-button @click="loadSettings">重置</el-button>
        </el-form-item>
      </el-form>

      <el-divider content-position="left">数据管理</el-divider>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>
              <span>导出数据</span>
            </template>
            <p style="margin-bottom: 15px;">导出所有策略和仓位记录数据</p>
            <el-button type="success" @click="exportData">
              <el-icon><Download /></el-icon>
              导出数据
            </el-button>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="never">
            <template #header>
              <span>关于系统</span>
            </template>
            <el-descriptions :column="1">
              <el-descriptions-item label="系统名称">个人仓位量化管理系统</el-descriptions-item>
              <el-descriptions-item label="版本号">1.0.0</el-descriptions-item>
              <el-descriptions-item label="技术架构">Electron + Vue.js + SQLite</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { FolderOpened, Download } from '@element-plus/icons-vue'

const currentDbPath = ref('')

const settings = reactive({
  rebalanceThreshold: 20
})

const loadDbPath = async () => {
  try {
    currentDbPath.value = await window.electronAPI.getCurrentDbPath()
  } catch (error) {
    console.error('获取数据库路径失败:', error)
  }
}

const selectDbPath = async () => {
  try {
    const path = await window.electronAPI.selectDbPath()
    if (path) {
      ElMessage.warning('数据库位置变更需要重启应用才能生效')
    }
  } catch (error) {
    console.error('选择数据库路径失败:', error)
    ElMessage.error('选择数据库路径失败')
  }
}

const loadSettings = async () => {
  try {
    const savedSettings = await window.electronAPI.getConfig('settings')
    if (savedSettings) {
      settings.rebalanceThreshold = savedSettings.rebalanceThreshold || 20
    }
  } catch (error) {
    console.error('加载设置失败:', error)
  }
}

const saveSettings = async () => {
  try {
    await window.electronAPI.saveConfig('settings', {
      rebalanceThreshold: settings.rebalanceThreshold
    })
    ElMessage.success('设置保存成功')
  } catch (error) {
    console.error('保存设置失败:', error)
    ElMessage.error('保存设置失败')
  }
}

const exportData = async () => {
  try {
    const strategies = await window.electronAPI.getStrategies()
    const allData = []
    
    for (const strategy of strategies) {
      const scoreRanges = await window.electronAPI.getScoreRanges(strategy.id)
      const positions = await window.electronAPI.getPositionRecords(strategy.id, 1000)
      const rebalances = await window.electronAPI.getRebalanceHistory(strategy.id, 1000)
      
      allData.push({
        strategy,
        scoreRanges,
        positions,
        rebalances
      })
    }
    
    const dataStr = JSON.stringify(allData, null, 2)
    const blob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `portfolio-backup-${new Date().toISOString().split('T')[0]}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
    
    ElMessage.success('数据导出成功')
  } catch (error) {
    console.error('导出数据失败:', error)
    ElMessage.error('导出数据失败')
  }
}

onMounted(() => {
  loadDbPath()
  loadSettings()
})
</script>

<style scoped>
.settings {
  padding: 0;
}

.path-display {
  display: flex;
  align-items: center;
  gap: 15px;
}
</style>
