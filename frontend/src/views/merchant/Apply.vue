<template>
  <div class="merchant-apply">
    <nav class="navbar">
      <div class="container d-flex justify-content-between align-items-center">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
        <div class="d-flex align-items-center">
          <router-link to="/" class="btn btn-secondary mr-10">首页</router-link>
          <router-link to="/profile" class="btn btn-secondary mr-10">个人中心</router-link>
          <button @click="handleLogout" class="btn btn-danger">退出</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div class="row">
        <div class="col" style="max-width: 600px; margin: 0 auto;">
          <div class="card">
            <h2 class="text-center mb-20">商户入驻申请</h2>
            
            <div v-if="applicationStatus">
              <div class="card">
                <h3>当前申请状态</h3>
                <p><strong>企业名称：</strong>{{ applicationStatus.business_name }}</p>
                <p><strong>经营类型：</strong>{{ applicationStatus.business_type }}</p>
                <p><strong>申请状态：</strong>
                  <span :class="{
                    'text-warning': applicationStatus.status === 'pending',
                    'text-success': applicationStatus.status === 'approved',
                    'text-danger': applicationStatus.status === 'rejected'
                  }">
                    {{ statusText }}
                  </span>
                </p>
                <p><strong>提交时间：</strong>{{ applicationStatus.submitted_at }}</p>
                <p v-if="applicationStatus.reviewed_at"><strong>审核时间：</strong>{{ applicationStatus.reviewed_at }}</p>
                <p v-if="applicationStatus.rejection_reason" class="text-danger">
                  <strong>拒绝原因：</strong>{{ applicationStatus.rejection_reason }}
                </p>
              </div>
              
              <div v-if="applicationStatus.status === 'rejected'" class="text-center mt-20">
                <button @click="showForm = true" class="btn">重新提交申请</button>
              </div>
            </div>

            <template v-else>
              <form @submit.prevent="handleSubmitApplication">
                <div class="form-group">
                  <label for="businessName">企业名称 *</label>
                  <input
                    id="businessName"
                    v-model="form.businessName"
                    type="text"
                    placeholder="请输入企业名称"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="businessLicense">营业执照编号 *</label>
                  <input
                    id="businessLicense"
                    v-model="form.businessLicense"
                    type="text"
                    placeholder="请输入营业执照编号"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="legalPerson">法人姓名 *</label>
                  <input
                    id="legalPerson"
                    v-model="form.legalPerson"
                    type="text"
                    placeholder="请输入法人姓名"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="idCard">身份证号 *</label>
                  <input
                    id="idCard"
                    v-model="form.idCard"
                    type="text"
                    placeholder="请输入身份证号"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="idCardFront">身份证正面照片URL *</label>
                  <input
                    id="idCardFront"
                    v-model="form.idCardFront"
                    type="text"
                    placeholder="请输入身份证正面照片URL"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="idCardBack">身份证背面照片URL *</label>
                  <input
                    id="idCardBack"
                    v-model="form.idCardBack"
                    type="text"
                    placeholder="请输入身份证背面照片URL"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="contactPhone">联系电话 *</label>
                  <input
                    id="contactPhone"
                    v-model="form.contactPhone"
                    type="tel"
                    placeholder="请输入联系电话"
                    required
                  />
                </div>

                <div class="form-group">
                  <label for="contactEmail">联系邮箱</label>
                  <input
                    id="contactEmail"
                    v-model="form.contactEmail"
                    type="email"
                    placeholder="请输入联系邮箱（可选）"
                  />
                </div>

                <div class="form-group">
                  <label for="businessType">经营类型 *</label>
                  <select id="businessType" v-model="form.businessType" required>
                    <option value="">请选择经营类型</option>
                    <option value="餐饮">餐饮</option>
                    <option value="零售">零售</option>
                    <option value="服务">服务</option>
                    <option value="娱乐">娱乐</option>
                    <option value="其他">其他</option>
                  </select>
                </div>

                <div class="form-group">
                  <label for="businessDescription">经营描述</label>
                  <textarea
                    id="businessDescription"
                    v-model="form.businessDescription"
                    placeholder="请输入经营描述（可选）"
                    rows="3"
                  ></textarea>
                </div>

                <div v-if="error" class="error mb-10">{{ error }}</div>

                <div class="form-group text-center">
                  <button type="submit" class="btn" :disabled="loading">
                    {{ loading ? '提交中...' : '提交申请' }}
                  </button>
                </div>
              </form>
            </template>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import * as merchantApi from '@/api/merchant'

const router = useRouter()
const userStore = useUserStore()

const showForm = ref(true)
const applicationStatus = ref(null)

const form = ref({
  businessName: '',
  businessLicense: '',
  legalPerson: '',
  idCard: '',
  idCardFront: '',
  idCardBack: '',
  contactPhone: '',
  contactEmail: '',
  businessType: '',
  businessDescription: ''
})

const error = ref('')
const loading = ref(false)

const statusText = computed(() => {
  if (!applicationStatus.value) return ''
  switch (applicationStatus.value.status) {
    case 'pending':
      return '待审核'
    case 'approved':
      return '已通过'
    case 'rejected':
      return '已拒绝'
    default:
      return applicationStatus.value.status
  }
})

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const fetchApplicationStatus = async () => {
  try {
    const result = await merchantApi.getApplicationStatus()
    if (result.data.hasApplication) {
      applicationStatus.value = result.data.application
      showForm.value = applicationStatus.value.status === 'rejected'
    }
  } catch (error) {
    console.error('Failed to fetch application status:', error)
  }
}

const handleSubmitApplication = async () => {
  error.value = ''
  loading.value = true

  try {
    await merchantApi.submitApplication(form.value)
    alert('申请提交成功，请等待审核！')
    fetchApplicationStatus()
  } catch (e) {
    error.value = e.message || '提交失败'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchApplicationStatus()
})
</script>

<style scoped>
.navbar {
  margin-bottom: 50px;
}

.mt-20 {
  margin-top: 20px;
}

.text-warning {
  color: #f39c12;
}

.text-success {
  color: #27ae60;
}

.text-danger {
  color: #e74c3c;
}
</style>
