<template>
  <div class="home">
    <nav class="navbar">
      <div class="container d-flex justify-content-between align-items-center">
        <router-link to="/" class="navbar-brand">本地商户引流平台</router-link>
        <div class="d-flex align-items-center">
          <router-link to="/" class="btn btn-secondary mr-10">首页</router-link>
          <router-link to="/shops" class="btn btn-secondary mr-10">店铺</router-link>
          <router-link to="/coupons" class="btn btn-secondary mr-10">优惠券</router-link>
          <template v-if="userStore.isLoggedIn">
            <router-link to="/profile" class="btn btn-secondary mr-10">个人中心</router-link>
            <router-link to="/favorites" class="btn btn-secondary mr-10">收藏</router-link>
            <template v-if="userStore.user.role === 'merchant'">
              <router-link to="/merchant" class="btn mr-10">商户中心</router-link>
            </template>
            <template v-if="userStore.user.role === 'admin'">
              <router-link to="/admin" class="btn mr-10">管理后台</router-link>
            </template>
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
      <div class="card">
        <h1 class="text-center mb-20">欢迎来到本地商户引流平台</h1>
        <p class="text-center mb-20">发现周边优质小众商户，享受专属优惠</p>
      </div>

      <div class="row">
        <div class="col col-6">
          <div class="card">
            <h3 class="card-header">热门店铺</h3>
            <div v-if="shops.length > 0">
              <div v-for="shop in shops" :key="shop.id" class="mb-10">
                <router-link :to="`/shops/${shop.id}`">
                  <div class="d-flex justify-content-between align-items-center">
                    <div>
                      <strong>{{ shop.shop_name }}</strong>
                      <div class="text-right">{{ shop.shop_type }}</div>
                    </div>
                    <div class="rating">
                      <span class="star">{{ '★'.repeat(Math.floor(shop.average_rating)) }}</span>
                      <span>{{ shop.average_rating }} ({{ shop.rating_count }}条评价)</span>
                    </div>
                  </div>
                </router-link>
                <hr v-if="shop !== shops[shops.length - 1]" />
              </div>
            </div>
            <div v-else class="empty-state">
              暂无店铺数据
            </div>
          </div>
        </div>

        <div class="col col-6">
          <div class="card">
            <h3 class="card-header">热门优惠券</h3>
            <div v-if="coupons.length > 0">
              <div v-for="coupon in coupons" :key="coupon.id" class="mb-10">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <strong>{{ coupon.coupon_name }}</strong>
                    <div>{{ coupon.shop_name }}</div>
                  </div>
                  <div>
                    <strong class="text-danger">
                      {{ coupon.coupon_type === 'fixed' ? '¥' + coupon.discount_value : coupon.discount_value + '折' }}
                    </strong>
                    <div class="text-center">剩余 {{ coupon.total_quantity - coupon.claimed_quantity }} 张</div>
                  </div>
                </div>
                <hr v-if="coupon !== coupons[coupons.length - 1]" />
              </div>
            </div>
            <div v-else class="empty-state">
              暂无优惠券数据
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import * as shopApi from '@/api/shop'
import * as couponApi from '@/api/coupon'

const router = useRouter()
const userStore = useUserStore()

const shops = ref([])
const coupons = ref([])

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

onMounted(async () => {
  try {
    const shopResult = await shopApi.getAllShops({ limit: 5 })
    shops.value = shopResult.data.shops

    const couponResult = await couponApi.getAvailableCoupons({ limit: 5 })
    coupons.value = couponResult.data.coupons
  } catch (error) {
    console.error('Failed to load data:', error)
  }
})
</script>

<style scoped>
.navbar {
  margin-bottom: 30px;
}

.card {
  margin-bottom: 20px;
}

hr {
  margin: 15px 0;
  border: none;
  border-top: 1px solid #eee;
}

.text-danger {
  color: #e74c3c;
}
</style>
