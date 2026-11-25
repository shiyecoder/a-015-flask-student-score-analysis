<template>
  <div class="login-page">
    <div class="login-left">
      <div class="left-overlay"></div>
      <div class="left-content">
        <div class="brand-icon">
          <svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="6" y="10" width="36" height="28" rx="3" stroke="#fff" stroke-width="2.5" fill="none"/>
            <line x1="6" y1="18" x2="42" y2="18" stroke="#fff" stroke-width="2"/>
            <circle cx="12" cy="14" r="1.5" fill="#fff"/>
            <circle cx="17" cy="14" r="1.5" fill="#fff"/>
            <circle cx="22" cy="14" r="1.5" fill="#fff"/>
            <polyline points="14,30 20,24 26,28 32,22 36,26" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <h1 class="brand-title">学生成绩分析系统</h1>
        <p class="brand-desc">多维度数据统计 · 智能预警分析 · 可视化数据大屏</p>
      </div>
    </div>

    <div class="login-right">
      <div class="form-container">
        <h2 class="form-title">欢迎登录</h2>
        <p class="form-tip">请输入您的账号信息</p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="login-form"
          size="large"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="用户名"
              :prefix-icon="User"
              clearable
              autocomplete="username"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码"
              :prefix-icon="Lock"
              show-password
              autocomplete="current-password"
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="form.remember">记住我</el-checkbox>
          </div>

          <el-button
            type="primary"
            class="submit-btn"
            :loading="loading"
            @click="handleLogin"
          >
            登 录
          </el-button>

          <div class="form-footer">
            还没有账号？<router-link to="/register" class="link">立即注册</router-link>
          </div>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { login } from '@/api/auth'
import { useUserStore } from '@/store'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
  remember: false,
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' },
  ],
}

async function handleLogin() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      const res = await login({
        username: form.username.trim(),
        password: form.password,
      })
      const { token, userInfo } = res.data || {}
      if (token) {
        userStore.setToken(token)
      }
      if (userInfo) {
        userStore.setUserInfo(userInfo)
      }
      if (form.remember) {
        localStorage.setItem('login_remember', JSON.stringify({ username: form.username.trim() }))
      } else {
        localStorage.removeItem('login_remember')
      }
      ElMessage.success(res.message || '登录成功')
      router.push('/dashboard')
    } catch (err) {
      loading.value = false
    } finally {
      loading.value = false
    }
  })
}

onMounted(() => {
  const saved = localStorage.getItem('login_remember')
  if (saved) {
    try {
      const { username } = JSON.parse(saved)
      if (username) {
        form.username = username
        form.remember = true
      }
    } catch (_) {}
  }
})
</script>

<style scoped>
.login-page {
  position: fixed;
  inset: 0;
  display: flex;
  background: #f5f7fa;
}

.login-left {
  position: relative;
  flex: 1;
  background: url('@/assets/login-bg.jpg') center/cover no-repeat;
  display: flex;
  align-items: center;
  justify-content: center;
}

.left-overlay {
  position: absolute;
  inset: 0;
  background: rgba(10, 36, 99, 0.55);
}

.left-content {
  position: relative;
  z-index: 1;
  text-align: center;
  padding: 0 48px;
}

.brand-icon {
  width: 72px;
  height: 72px;
  margin: 0 auto 28px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 14px;
}

.brand-icon svg {
  width: 100%;
  height: 100%;
}

.brand-title {
  margin: 0 0 16px;
  font-size: 34px;
  font-weight: 700;
  color: #fff;
  letter-spacing: 3px;
}

.brand-desc {
  margin: 0;
  font-size: 15px;
  color: rgba(255, 255, 255, 0.8);
  letter-spacing: 1px;
  line-height: 1.8;
}

.login-right {
  width: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
}

.form-container {
  width: 100%;
  max-width: 340px;
  padding: 0 20px;
}

.form-title {
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 700;
  color: #1d2129;
}

.form-tip {
  margin: 0 0 32px;
  font-size: 14px;
  color: #86909c;
}

.login-form :deep(.el-input__wrapper) {
  border-radius: 8px;
  padding: 4px 12px;
  box-shadow: 0 0 0 1px #dcdfe6;
}

.login-form :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #b4b8bf;
}

.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px var(--el-color-primary);
}

.login-form :deep(.el-form-item) {
  margin-bottom: 22px;
}

.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.submit-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 8px;
  letter-spacing: 4px;
}

.form-footer {
  text-align: center;
  margin-top: 24px;
  font-size: 14px;
  color: #86909c;
}

.form-footer .link {
  color: var(--el-color-primary);
  text-decoration: none;
  font-weight: 500;
  margin-left: 2px;
}

.form-footer .link:hover {
  text-decoration: underline;
}

@media (max-width: 900px) {
  .login-left {
    display: none;
  }
  .login-right {
    width: 100%;
  }
}
</style>
