<template>
  <div class="shop-detail">
    <nav class="navbar">
      <div class="container d-flex justify-content-between align-items-center">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
        <div class="d-flex align-items-center">
          <router-link to="/" class="btn btn-secondary mr-10">首页</router-link>
          <router-link to="/shops" class="btn btn-secondary mr-10">店铺</router-link>
          <router-link to="/coupons" class="btn btn-secondary mr-10">优惠券</router-link>
          <template v-if="userStore.isLoggedIn">
            <router-link to="/profile" class="btn btn-secondary mr-10">个人中心</router-link>
            <button @click="handleLogout" class="btn btn-danger">退出</button>
          </template>
          <template v-else>
            <router-link to="/login" class="btn btn-secondary mr-10">登录</router-link>
            <router-link to="/register" class="btn">注册</router-link>
          </template>
        </div>
      </div>
    </nav>

    <div class="container">
      <div v-if="shop" class="card">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <h2>{{ shop.shop_name }}</h2>
            <p><strong>类型：</strong>{{ shop.shop_type }}</p>
            <p><strong>地址：</strong>{{ shop.address }}</p>
            <p><strong>营业时间：</strong>{{ shop.business_hours || '暂无' }}</p>
            <p><strong>联系电话：</strong>{{ shop.contact_phone || '暂无' }}</p>
          </div>
          <div class="text-center">
            <div class="rating">
              <span class="star">{{ '★'.repeat(Math.floor(shop.average_rating)) }}</span>
              <span>{{ shop.average_rating }}</span>
            </div>
            <p>共 {{ shop.rating_count }} 条评价</p>
            <button 
              v-if="userStore.isLoggedIn" 
              @click="handleToggleFavorite" 
              class="btn"
              :class="isFavorited ? 'btn-danger' : ''"
            >
              {{ isFavorited ? '取消收藏' : '收藏店铺' }}
            </button>
          </div>
        </div>

        <div class="card mt-20">
          <h3>店铺介绍</h3>
          <p>{{ shop.description || '暂无店铺介绍' }}</p>
        </div>
      </div>

      <div v-else class="card empty-state">
        店铺不存在或已关闭
      </div>

      <div class="card mt-20">
        <h3>店铺优惠券</h3>
        <div v-if="shopCoupons.length > 0">
          <div v-for="coupon in shopCoupons" :key="coupon.id" class="card">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h4>{{ coupon.coupon_name }}</h4>
                <p>
                  <strong class="text-danger">
                    {{ coupon.coupon_type === 'fixed' ? '¥' + coupon.discount_value : coupon.discount_value + '折' }}
                  </strong>
                </p>
                <p>使用条件：{{ coupon.min_spend > 0 ? '满' + coupon.min_spend + '元可用' : '无门槛' }}</p>
                <p>有效期：{{ coupon.start_date }} 至 {{ coupon.end_date }}</p>
                <p>剩余：{{ coupon.total_quantity - coupon.claimed_quantity }} 张</p>
              </div>
              <div>
                <button 
                  v-if="userStore.isLoggedIn" 
                  @click="handleClaimCoupon(coupon.id)" 
                  class="btn"
                >
                  立即领取
                </button>
                <template v-else>
                  <router-link to="/login" class="btn">登录后领取</router-link>
                </template>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          该店铺暂无可用优惠券
        </div>
      </div>

      <div class="card mt-20">
        <h3>店铺评价</h3>
        <div v-if="shopReviews.length > 0">
          <div v-for="review in shopReviews" :key="review.id" class="card">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <p><strong>{{ review.is_anonymous ? '匿名用户' : review.username }}</strong></p>
                <div class="rating">
                  <span class="star">{{ '★'.repeat(review.rating) }}</span>
                  <span>{{ review.rating }} 分</span>
                </div>
                <p v-if="review.content">{{ review.content }}</p>
                <p class="text-muted">发布时间：{{ review.created_at }}</p>
              </div>
            </div>
            <div v-if="review.reply" class="card mt-10" style="background-color: #f8f9fa;">
              <p><strong>商家回复：</strong></p>
              <p>{{ review.reply }}</p>
              <p class="text-muted">回复时间：{{ review.reply_at }}</p>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          暂无评价
        </div>
      </div>

      <div class="card mt-20 text-center" v-if="userStore.isLoggedIn">
        <h3>快捷操作</h3>
        <div class="d-flex justify-content-center">
          <button @click="showReservationModal = true" class="btn mr-10">预约到店</button>
          <router-link :to="`/reservations`" class="btn btn-secondary mr-10">我的预约</router-link>
          <button @click="showReviewModal = true" class="btn btn-secondary">发布评价</button>
        </div>
      </div>
    </div>

    <!-- 预约弹窗 -->
    <div v-if="showReservationModal" class="modal-overlay" @click.self="showReservationModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">预约到店</h3>
          <button @click="showReservationModal = false" class="modal-close">&times;</button>
        </div>
        <form @submit.prevent="handleCreateReservation">
          <div class="form-group">
            <label>预约日期</label>
            <input
              v-model="reservationForm.reservationDate"
              type="date"
              required
            />
          </div>
          <div class="form-group">
            <label>预约时间</label>
            <input
              v-model="reservationForm.reservationTime"
              type="time"
              required
            />
          </div>
          <div class="form-group">
            <label>人数</label>
            <input
              v-model="reservationForm.peopleCount"
              type="number"
              min="1"
              value="1"
            />
          </div>
          <div class="form-group">
            <label>联系人姓名</label>
            <input
              v-model="reservationForm.contactName"
              type="text"
              required
            />
          </div>
          <div class="form-group">
            <label>联系电话</label>
            <input
              v-model="reservationForm.contactPhone"
              type="tel"
              required
            />
          </div>
          <div class="form-group">
            <label>特殊要求（可选）</label>
            <textarea
              v-model="reservationForm.specialRequests"
              placeholder="请输入特殊要求..."
            ></textarea>
          </div>
          <div v-if="reservationError" class="error mb-10">{{ reservationError }}</div>
          <div class="form-group text-center">
            <button type="submit" class="btn" :disabled="reservationLoading">
              {{ reservationLoading ? '提交中...' : '确认预约' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 评价弹窗 -->
    <div v-if="showReviewModal" class="modal-overlay" @click.self="showReviewModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">发布评价</h3>
          <button @click="showReviewModal = false" class="modal-close">&times;</button>
        </div>
        <form @submit.prevent="handleCreateReview">
          <div class="form-group">
            <label>评分</label>
            <select v-model="reviewForm.rating" required>
              <option value="1">1 分</option>
              <option value="2">2 分</option>
              <option value="3">3 分</option>
              <option value="4">4 分</option>
              <option value="5">5 分</option>
            </select>
          </div>
          <div class="form-group">
            <label>评价内容</label>
            <textarea
              v-model="reviewForm.content"
              placeholder="请输入您的评价..."
              rows="4"
            ></textarea>
          </div>
          <div class="form-group">
            <label>
              <input type="checkbox" v-model="reviewForm.isAnonymous" />
              匿名评价
            </label>
          </div>
          <div v-if="reviewError" class="error mb-10">{{ reviewError }}</div>
          <div class="form-group text-center">
            <button type="submit" class="btn" :disabled="reviewLoading">
              {{ reviewLoading ? '提交中...' : '发布评价' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import * as shopApi from '@/api/shop'
import * as couponApi from '@/api/coupon'
import * as favoriteApi from '@/api/favorite'
import * as reservationApi from '@/api/reservation'
import * as reviewApi from '@/api/review'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const shopId = computed(() => route.params.id)

const shop = ref(null)
const shopCoupons = ref([])
const shopReviews = ref([])
const isFavorited = ref(false)

const showReservationModal = ref(false)
const showReviewModal = ref(false)

const reservationForm = ref({
  reservationDate: '',
  reservationTime: '',
  peopleCount: 1,
  contactName: '',
  contactPhone: '',
  specialRequests: ''
})
const reservationError = ref('')
const reservationLoading = ref(false)

const reviewForm = ref({
  rating: 5,
  content: '',
  isAnonymous: false
})
const reviewError = ref('')
const reviewLoading = ref(false)

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const fetchShopDetail = async () => {
  try {
    const result = await shopApi.getShopById(shopId.value)
    shop.value = result.data.shop
  } catch (error) {
    console.error('Failed to fetch shop detail:', error)
  }
}

const fetchShopCoupons = async () => {
  try {
    const result = await shopApi.getShopCoupons(shopId.value)
    shopCoupons.value = result.data.coupons
  } catch (error) {
    console.error('Failed to fetch shop coupons:', error)
  }
}

const fetchShopReviews = async () => {
  try {
    const result = await shopApi.getShopReviews(shopId.value, { limit: 10 })
    shopReviews.value = result.data.reviews
  } catch (error) {
    console.error('Failed to fetch shop reviews:', error)
  }
}

const checkFavorite = async () => {
  if (!userStore.isLoggedIn) return
  
  try {
    const result = await favoriteApi.checkFavorite(shopId.value)
    isFavorited.value = result.data.isFavorited
  } catch (error) {
    console.error('Failed to check favorite:', error)
  }
}

const handleToggleFavorite = async () => {
  try {
    if (isFavorited.value) {
      await favoriteApi.removeFavorite(shopId.value)
      isFavorited.value = false
    } else {
      await favoriteApi.addFavorite(shopId.value)
      isFavorited.value = true
    }
  } catch (error) {
    console.error('Failed to toggle favorite:', error)
    alert(error.message || '操作失败')
  }
}

const handleClaimCoupon = async (couponId) => {
  try {
    await couponApi.claimCoupon(couponId)
    alert('优惠券领取成功！')
    fetchShopCoupons()
  } catch (error) {
    console.error('Failed to claim coupon:', error)
    alert(error.message || '领取失败')
  }
}

const handleCreateReservation = async () => {
  reservationError.value = ''
  reservationLoading.value = true

  try {
    await reservationApi.createReservation({
      shopId: shopId.value,
      ...reservationForm.value
    })
    alert('预约成功！')
    showReservationModal.value = false
    reservationForm.value = {
      reservationDate: '',
      reservationTime: '',
      peopleCount: 1,
      contactName: '',
      contactPhone: '',
      specialRequests: ''
    }
  } catch (error) {
    reservationError.value = error.message || '预约失败'
  } finally {
    reservationLoading.value = false
  }
}

const handleCreateReview = async () => {
  reviewError.value = ''
  reviewLoading.value = true

  try {
    await reviewApi.createReview({
      shopId: shopId.value,
      ...reviewForm.value
    })
    alert('评价发布成功！')
    showReviewModal.value = false
    reviewForm.value = {
      rating: 5,
      content: '',
      isAnonymous: false
    }
    fetchShopReviews()
    fetchShopDetail()
  } catch (error) {
    reviewError.value = error.message || '发布失败'
  } finally {
    reviewLoading.value = false
  }
}

onMounted(() => {
  fetchShopDetail()
  fetchShopCoupons()
  fetchShopReviews()
  checkFavorite()
})
</script>

<style scoped>
.navbar {
  margin-bottom: 30px;
}

.mt-10 {
  margin-top: 10px;
}

.mt-20 {
  margin-top: 20px;
}

.text-muted {
  color: #7f8c8d;
  font-size: 12px;
}

.text-danger {
  color: #e74c3c;
}
</style>
