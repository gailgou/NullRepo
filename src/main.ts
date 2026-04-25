import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import App from './App.vue'
import MainView from './views/MainView.vue'
import PickerOverlay from './views/PickerOverlay.vue'
import './styles/main.css'

const routes = [
  { path: '/', component: MainView },
  { path: '/picker-overlay', component: PickerOverlay }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

const app = createApp(App)
app.use(router)
app.mount('#app')
