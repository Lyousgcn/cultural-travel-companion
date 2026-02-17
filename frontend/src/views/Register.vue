<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-50 to-blue-100 p-4">
    <div class="max-w-md w-full bg-white rounded-2xl shadow-xl p-8 space-y-6">
      <div class="text-center">
        <h2 class="text-3xl font-bold text-gray-900">账号注册</h2>
        <p class="mt-2 text-gray-600">加入文旅智能问答系统</p>
      </div>
      
      <el-form :model="form" @submit.prevent="handleRegister" label-position="top">
        <el-form-item label="账号名称">
          <el-input v-model="form.username" placeholder="请输入账号" :prefix-icon="User" />
        </el-form-item>
        
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" :prefix-icon="Lock" show-password />
        </el-form-item>

        <el-form-item label="确认密码">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" :prefix-icon="Lock" show-password />
        </el-form-item>
        
        <el-form-item label="验证码">
          <div class="flex space-x-2 w-full">
            <el-input v-model="form.captcha" placeholder="请输入验证码" class="flex-1" />
            <div @click="refreshCaptcha" class="cursor-pointer bg-gray-100 px-4 py-2 rounded border hover:bg-gray-200 transition">
              <span class="text-indigo-600 font-bold tracking-widest">{{ captchaText }}</span>
            </div>
          </div>
        </el-form-item>
        
        <el-button type="primary" native-type="submit" class="w-full !h-11 !rounded-lg text-lg" :loading="loading">
          立即注册
        </el-button>
      </el-form>
      
      <div class="text-center text-sm text-gray-600">
        已有账号？
        <router-link to="/login" class="text-indigo-600 hover:text-indigo-500 font-medium">立即登录</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const loading = ref(false)
const captchaText = ref('')

const form = ref({
  username: '',
  password: '',
  confirmPassword: '',
  captcha: ''
})

const refreshCaptcha = () => {
  captchaText.value = Math.random().toString(36).substring(2, 6).toUpperCase()
}

onMounted(() => {
  refreshCaptcha()
})

const handleRegister = async () => {
  if (!form.value.username || !form.value.password || !form.value.confirmPassword || !form.value.captcha) {
    ElMessage.warning('请填写完整信息')
    return
  }
  
  if (form.value.password !== form.value.confirmPassword) {
    ElMessage.error('两次输入的密码不一致')
    return
  }

  if (form.value.captcha.toUpperCase() !== captchaText.value) {
    ElMessage.error('验证码错误')
    refreshCaptcha()
    return
  }
  
  loading.value = true
  try {
    const res = await axios.post('/api/v1/auth/register', {
      username: form.value.username,
      password: form.value.password,
      captcha: form.value.captcha
    })
    localStorage.setItem('token', res.data.access_token)
    localStorage.setItem('username', form.value.username)
    ElMessage.success('注册成功')
    router.push('/')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
    refreshCaptcha()
  } finally {
    loading.value = false
  }
}
</script>
