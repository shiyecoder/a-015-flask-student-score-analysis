<!--
  个人中心页面
  学生成绩分析系统 - 个人信息、修改密码、头像设置
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="page-card profile-page">
    <el-tabs v-model="activeTab" class="profile-tabs">
      <!-- Tab1：个人信息 -->
      <el-tab-pane label="个人信息" name="info">
        <el-form
          ref="profileFormRef"
          :model="profileForm"
          :rules="profileRules"
          label-width="100px"
          class="profile-form"
        >
          <el-form-item label="昵称" prop="nickname">
            <el-input v-model="profileForm.nickname" placeholder="请输入昵称" />
          </el-form-item>
          <el-form-item label="邮箱" prop="email">
            <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="手机号" prop="phone">
            <el-input v-model="profileForm.phone" placeholder="请输入手机号" />
          </el-form-item>
          <el-form-item label="性别" prop="gender">
            <el-select v-model="profileForm.gender" placeholder="请选择性别" style="width: 100%">
              <el-option label="未知" :value="0" />
              <el-option label="男" :value="1" />
              <el-option label="女" :value="2" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="profileLoading" @click="handleSaveProfile">
              保存
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- Tab2：修改密码 -->
      <el-tab-pane label="修改密码" name="password">
        <el-form
          ref="passwordFormRef"
          :model="passwordForm"
          :rules="passwordRules"
          label-width="100px"
          class="profile-form"
        >
          <el-form-item label="原密码" prop="oldPassword">
            <el-input
              v-model="passwordForm.oldPassword"
              type="password"
              placeholder="请输入原密码"
              show-password
              autocomplete="off"
            />
          </el-form-item>
          <el-form-item label="新密码" prop="newPassword">
            <el-input
              v-model="passwordForm.newPassword"
              type="password"
              placeholder="请输入新密码"
              show-password
              autocomplete="off"
            />
          </el-form-item>
          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input
              v-model="passwordForm.confirmPassword"
              type="password"
              placeholder="请再次输入新密码"
              show-password
              autocomplete="off"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">
              保存
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- Tab3：头像设置 -->
      <el-tab-pane label="头像设置" name="avatar">
        <div class="avatar-section">
          <div class="avatar-preview">
            <el-avatar :size="120" :src="userStore.userInfo.avatar || ''">
              <el-icon :size="48"><UserFilled /></el-icon>
            </el-avatar>
            <p class="avatar-tip">当前头像</p>
          </div>
          <el-upload
            class="avatar-uploader"
            accept="image/*"
            :show-file-list="false"
            :http-request="handleAvatarUpload"
          >
            <el-button type="primary">选择图片上传</el-button>
          </el-upload>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
/**
 * 个人中心页逻辑
 * 三个 Tab：个人信息、修改密码、头像设置
 * 头像使用自定义 http-request，上传成功后更新 userStore.userInfo.avatar
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UserFilled } from '@element-plus/icons-vue'
import { updateProfile, changePassword, uploadAvatar } from '@/api/user'
import { useUserStore } from '@/store'

const userStore = useUserStore()

// 当前 Tab
const activeTab = ref('info')

// 个人信息表单
const profileFormRef = ref(null)
const profileLoading = ref(false)
const profileForm = reactive({
  nickname: '',
  email: '',
  phone: '',
  gender: 0,
})

// 个人信息校验规则
const profileRules = {
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
}

// 密码表单
const passwordFormRef = ref(null)
const passwordLoading = ref(false)
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

// 密码校验规则：确认密码需与新密码一致
const validateConfirm = (rule, value, callback) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
}

/** 初始化个人信息表单 */
function initProfileForm() {
  const info = userStore.userInfo
  profileForm.nickname = info.nickname || info.username || ''
  profileForm.email = info.email || ''
  profileForm.phone = info.phone || ''
  profileForm.gender = info.gender ?? 0
}

/** 保存个人信息 */
async function handleSaveProfile() {
  if (!profileFormRef.value) return
  await profileFormRef.value.validate(async (valid) => {
    if (!valid) return
    profileLoading.value = true
    try {
      await updateProfile({
        nickname: profileForm.nickname,
        email: profileForm.email,
        phone: profileForm.phone,
        gender: profileForm.gender,
      })
      userStore.setUserInfo({
        ...userStore.userInfo,
        nickname: profileForm.nickname,
        email: profileForm.email,
        phone: profileForm.phone,
        gender: profileForm.gender,
      })
      ElMessage.success('保存成功')
    } catch (_) {
      // 错误已在 request 拦截器中提示
    } finally {
      profileLoading.value = false
    }
  })
}

/** 修改密码 */
async function handleChangePassword() {
  if (!passwordFormRef.value) return
  await passwordFormRef.value.validate(async (valid) => {
    if (!valid) return
    passwordLoading.value = true
    try {
      await changePassword({
        oldPassword: passwordForm.oldPassword,
        newPassword: passwordForm.newPassword,
      })
      ElMessage.success('密码修改成功，请重新登录')
      passwordForm.oldPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
      passwordFormRef.value?.resetFields()
    } catch (_) {
      // 错误已在 request 拦截器中提示
    } finally {
      passwordLoading.value = false
    }
  })
}

/** 自定义头像上传：使用 FormData，key 为 file */
async function handleAvatarUpload({ file }) {
  const formData = new FormData()
  formData.append('file', file)
  try {
    const res = await uploadAvatar(formData)
    const data = res.data || res
    const avatarUrl = data.avatar || data.url || data
    if (avatarUrl) {
      userStore.setUserInfo({
        ...userStore.userInfo,
        avatar: avatarUrl,
      })
      ElMessage.success('头像上传成功')
    } else {
      ElMessage.error('头像地址获取失败')
    }
  } catch (_) {
    // 错误已在 request 拦截器中提示
  }
}

onMounted(() => {
  initProfileForm()
})
</script>

<style scoped>
.profile-page {
  max-width: 560px;
}

.profile-tabs :deep(.el-tabs__header) {
  margin-bottom: 24px;
}

.profile-form {
  padding-top: 8px;
}

.avatar-section {
  padding: 24px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
}

.avatar-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.avatar-preview .el-avatar {
  border: 4px solid var(--border-light);
  background: var(--primary-bg);
}

.avatar-tip {
  font-size: 14px;
  color: var(--text-regular);
  margin: 0;
}

.avatar-uploader :deep(.el-upload) {
  display: inline-block;
}
</style>
