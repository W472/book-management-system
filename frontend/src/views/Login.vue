<template>
  <div class="login-container">
    <!-- 新增 Logo 区域 -->
    <div class="login-header">
      <img src="../assets/logo.jpg" alt="Logo" class="logo" />
      <h2>图书管理系统</h2>
    </div>

    <el-form :model="form" label-width="80px">
      <el-form-item label="用户名">
        <el-input v-model="form.username" />
      </el-form-item>
      <el-form-item label="密码">
        <el-input v-model="form.password" type="password" show-password />
      </el-form-item>
      <el-button type="primary" @click="handleLogin">登录</el-button>
      <div style="margin-top: 10px; text-align: center;">
        没有账号？<el-link type="primary" @click="router.push('/register')">立即注册</el-link>
      </div>
    </el-form>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const form = reactive({ username: 'admin', password: '123456' })
const router = useRouter()
const userStore = useUserStore()

const handleLogin = async () => {
  const success = await userStore.login(form.username, form.password)
  if (success) {
    ElMessage.success('登录成功')
    router.push('/books')
  } else {
    ElMessage.error('登录失败')
  }
}
</script>

<style scoped>
.login-container {
  max-width: 400px;
  margin: 100px auto;
}

/* 新增 Logo 样式 */
.login-header {
  text-align: center;
  margin-bottom: 30px;
}
.logo {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  margin-bottom: 10px;
}
</style>