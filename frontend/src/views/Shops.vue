<template>
  <div class="shops">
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
      <div class="card">
        <h2 class="text-center mb-20">店铺列表</h2>
        
        <div class="form-group">
          <input
            v-model="searchKeyword"
            type="text"
            placeholder="搜索店铺名称或类型..."
            class="form-control"
            @keyup.enter="handleSearch"
          />
          <button @click="handleSearch" class="btn mt-10">搜索</button>
        </div>

        <div class="form-group">
          <label>店铺类型：</label>
          <select v-model="shopType" @change="fetchShops">
            <option value="">全部类型</option>
            <option value="餐饮">餐饮</option>
            <option value="零售">零售</option>
            <option value="服务">服务</option>
            <option value="娱乐">娱乐</option>
            <option value="其他">其他</option>
          </select>
        </div>
      </div>

      <div v-if="shops.length > 0">
        <div v-for="shop in shops" :key="shop.id" class="card">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <h3>
                <router-link :to="`/shops/${shop.id}`">{{ shop.shop_name }}</router-link>
              </h3>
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
              <router-link :to="`/shops/${shop.id}`" class="btn">查看详情</router-link>
            </div>
          </div>
        </div>

        <div class="card text-center">
          <button 
            v-if="page < totalPages" 
            @click="handleLoadMore" 
            class="btn"
          >
            加载更多
          </button>
          <span v-else>没有更多数据了</span>
        </div>
      </div>

      <div v-else class="card empty-state">
        暂无店铺数据
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import * as shopApi from '@/api/shop'

const router = useRouter()
const userStore = useUserStore()

const shops = ref([])
const searchKeyword = ref('')
const shopType = ref('')
const page = ref(1)
const limit = ref(10)
const total = ref(0)

const totalPages = computed(() => Math.ceil(total.value / limit.value))

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const fetchShops = async () => {
  try {
    const params = {
      page: page.value,
      limit: limit.value
    }

    if (shopType.value) {
      params.shopType = shopType.value
    }

    const result = await shopApi.getAllShops(params)
    shops.value = result.data.shops
    total.value = result.data.total
  } catch (error) {
    console.error('Failed to fetch shops:', error)
  }
}

const handleSearch = async () => {
  if (!searchKeyword.value.trim()) {
    page.value = 1
    fetchShops()
    return
  }

  try {
    const result = await shopApi.searchShops({
      keyword: searchKeyword.value,
      shopType: shopType.value || undefined,
      page: 1,
      limit: limit.value
    })
    shops.value = result.data.shops
    total.value = result.data.total
    page.value = 1
  } catch (error) {
    console.error('Failed to search shops:', error)
  }
}

const handleLoadMore = async () => {
  page.value++
  try {
    const params = {
      page: page.value,
      limit: limit.value
    }

    if (shopType.value) {
      params.shopType = shopType.value
    }

    const result = await shopApi.getAllShops(params)
    shops.value = [...shops.value, ...result.data.shops]
  } catch (error) {
    console.error('Failed to load more shops:', error)
  }
}

onMounted(() => {
  fetchShops()
})
</script>

<style scoped>
.navbar {
  margin-bottom: 30px;
}

.form-control {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.mt-10 {
  margin-top: 10px;
}
</style>
