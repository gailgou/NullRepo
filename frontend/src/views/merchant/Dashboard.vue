<template>
  <div class="merchant-dashboard">
    <nav class="navbar">
      <div class="container d-flex justify-content-between align-items-center">
        <router-link to="/" class="navbar-brand">本地商户引流平台 - 商户中心</router-link>
        <div class="d-flex align-items-center">
          <router-link to="/merchant" class="btn mr-10">仪表盘</router-link>
          <router-link to="/merchant/shop" class="btn btn-secondary mr-10">店铺管理</router-link>
          <router-link to="/merchant/coupons" class="btn btn-secondary mr-10">优惠券</router-link>
          <router-link to="/merchant/reservations" class="btn btn-secondary mr-10">预约管理</router-link>
          <router-link to="/merchant/reviews" class="btn btn-secondary mr-10">评价管理</router-link>
          <router-link to="/profile" class="btn btn-secondary mr-10">个人中心</router-link>
          <button @click="handleLogout" class="btn btn-danger">退出</button>
        </div>
      </div>
    </nav>

    <div class="container">
      <div class="card">
        <h2 class="text-center mb-20">商户仪表盘</h2>
        
        <div class="row">
          <div class="col col-6">
            <div class="card text-center">
              <h3>店铺信息</h3>
              <div v-if="shop">
                <p><strong>店铺名称：</strong>{{ shop.shop_name }}</p>
                <p><strong>店铺类型：</strong>{{ shop.shop_type }}</p>
                <p><strong>评分：</strong>{{ shop.average_rating }} ({{ shop.rating_count }} 条评价)</p>
                <p><strong>状态：</strong>{{ shop.status === 'active' ? '营业中' : shop.status === 'inactive' ? '暂停营业' : '已关闭' }}</p>
              </div>
              <div v-else class="empty-state">
                <p>您还没有创建店铺</p>
                <router-link to="/merchant/shop" class="btn">创建店铺</router-link>
              </div>
            </div>
          </div>

          <div class="col col-6">
            <div class="card text-center">
              <h3>今日数据</h3>
              <p><strong>今日预约：</strong>{{ todayReservations }} 个</p>
              <p><strong>今日优惠券领取：</strong>{{ todayCouponsClaimed }} 张</p>
              <p><strong>今日优惠券使用：</strong>{{ todayCouponsUsed }} 张</p>
              <p><strong>今日新评价：</strong>{{ todayNewReviews }} 条</p>
            </div>
          </div>
        </div>

        <div class="row mt-20">
          <div class="col col-6">
            <div class="card">
              <h3>待处理预约</h3>
              <div v-if="pendingReservations.length > 0">
                <div v-for="reservation in pendingReservations.slice(0, 5)" :key="reservation.id" class="mb-10">
                  <p><strong>预约日期：</strong>{{ reservation.reservation_date }} {{ reservation.reservation_time }}</p>
                  <p><strong>联系人：</strong>{{ reservation.contact_name }} ({{ reservation.contact_phone }})</p>
                  <p><strong>人数：</strong>{{ reservation.people_count }} 人</p>
                  <hr />
                </div>
                <router-link to="/merchant/reservations" class="btn btn-secondary">查看全部预约</router-link>
              </div>
              <div v-else class="empty-state">
                暂无待处理预约
              </div>
            </div>
          </div>

          <div class="col col-6">
            <div class="card">
              <h3>最新评价</h3>
              <div v-if="latestReviews.length > 0">
                <div v-for="review in latestReviews.slice(0, 5)" :key="review.id" class="mb-10">
                  <p><strong>用户：</strong>{{ review.is_anonymous ? '匿名用户' : review.username }}</p>
                  <div class="rating">
                    <span class="star">{{ '★'.repeat(review.rating) }}</span>
                    <span>{{ review.rating }} 分</span>
                  </div>
                  <p v-if="review.content">{{ review.content }}</p>
                  <p class="text-muted">{{ review.created_at }}</p>
                  <hr />
                </div>
                <router-link to="/merchant/reviews" class="btn btn-secondary">查看全部评价</router-link>
              </div>
              <div v-else class="empty-state">
                暂无评价
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import * as shopApi from '@/api/shop'
import * as reservationApi from '@/api/reservation'
import * as reviewApi from '@/api/review'
import * as couponApi from '@/api/coupon'

const router = useRouter()
const userStore = useUserStore()

const shop = ref(null)
const pendingReservations = ref([])
const latestReviews = ref([])
const todayReservations = ref(0)
const todayCouponsClaimed = ref(0)
const todayCouponsUsed = ref(0)
const todayNewReviews = ref(0)

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const fetchShop = async () => {
  try {
    const result = await shopApi.getMyShop()
    shop.value = result.data.shop
  } catch (error) {
    console.error('Failed to fetch shop:', error)
  }
}

const fetchPendingReservations = async () => {
  try {
    const result = await reservationApi.getShopReservations({ status: 'pending', limit: 10 })
    pendingReservations.value = result.data.reservations
  } catch (error) {
    console.error('Failed to fetch pending reservations:', error)
  }
}

const fetchLatestReviews = async () => {
  try {
    const result = await reviewApi.getShopReviews({ limit: 10 })
    latestReviews.value = result.data.reviews
  } catch (error) {
    console.error('Failed to fetch latest reviews:', error)
  }
}

const fetchTodayData = async () => {
  try {
    const today = new Date().toISOString().split('T')[0]
    
    const reservationResult = await reservationApi.getShopReservations({ date: today })
    todayReservations.value = reservationResult.data.total

    const couponResult = await couponApi.getMerchantCoupons({ limit: 100 })
    todayCouponsClaimed.value = couponResult.data.coupons.reduce((sum, coupon) => sum + coupon.claimed_quantity, 0)
    todayCouponsUsed.value = couponResult.data.coupons.reduce((sum, coupon) => sum + coupon.used_quantity, 0)

    const reviewResult = await reviewApi.getShopReviews({ limit: 100 })
    todayNewReviews.value = reviewResult.data.reviews.filter(review => {
      const reviewDate = new Date(review.created_at).toISOString().split('T')[0]
      return reviewDate === today
    }).length
  } catch (error) {
    console.error('Failed to fetch today data:', error)
  }
}

onMounted(() => {
  fetchShop()
  fetchPendingReservations()
  fetchLatestReviews()
  fetchTodayData()
})
</script>

<style scoped>
.navbar {
  margin-bottom: 30px;
}

.mt-20 {
  margin-top: 20px;
}

.text-muted {
  color: #7f8c8d;
  font-size: 12px;
}
</style>
