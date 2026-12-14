<template>
  <el-container>
    <el-header>
      <!-- 桌面端水平菜单 -->
      <div class="desktop-menu">
        <el-menu mode="horizontal" :ellipsis="false" router>
          <el-menu-item index="/books">图书管理</el-menu-item>
          <el-menu-item index="/records">借阅记录</el-menu-item>
          <el-menu-item index="/users" v-if="isAdmin">用户管理</el-menu-item>
          <el-menu-item index="/overdue" v-if="isAdmin">逾期管理</el-menu-item>
          <el-menu-item index="/charts" v-if="isAdmin">数据统计</el-menu-item>
          <div style="flex:1" />
          <el-button @click="logout">退出</el-button>
        </el-menu>
      </div>

      <!-- 移动端汉堡菜单 -->
      <div class="mobile-menu">
        <el-button @click="drawerVisible = true" :icon="Operation" circle />
        <span style="margin-left: 10px; font-weight: bold;">图书管理系统</span>
        <div style="flex:1" />
        <el-button @click="logout">退出</el-button>
      </div>
    </el-header>

    <!-- 移动端侧边抽屉菜单 -->
    <el-drawer v-model="drawerVisible" direction="ltr" size="60%">
      <el-menu router @select="drawerVisible = false">
        <el-menu-item index="/books">图书管理</el-menu-item>
        <el-menu-item index="/records">借阅记录</el-menu-item>
        <el-menu-item index="/users" v-if="isAdmin">用户管理</el-menu-item>
        <el-menu-item index="/overdue" v-if="isAdmin">逾期管理</el-menu-item>
        <el-menu-item index="/charts" v-if="isAdmin">数据统计</el-menu-item>
      </el-menu>
    </el-drawer>

    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { Operation } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const isAdmin = computed(() => userStore.user?.role === 'admin')
const drawerVisible = ref(false)

const logout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
/* 桌面端菜单默认显示，移动端隐藏 */
.desktop-menu {
  display: block;
}
.mobile-menu {
  display: none;
  align-items: center;
  height: 60px;
}

/* 当屏幕宽度小于 768px 时，切换为移动端菜单 */
@media screen and (max-width: 768px) {
  .desktop-menu {
    display: none;
  }
  .mobile-menu {
    display: flex;
  }
  .el-header {
    padding: 0 10px;
  }
}
</style>