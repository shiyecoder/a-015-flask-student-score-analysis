<!--
  用户管理页面
  学生成绩分析系统 - 用户增删改查、角色分配、状态管理
  采用深蓝主色 #1a73e8，专业商务风格
-->
<template>
  <div class="page-card">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchForm.username"
        placeholder="用户名"
        clearable
        style="width: 200px"
        @keyup.enter="handleSearch"
      />
      <el-select
        v-model="searchForm.status"
        placeholder="状态"
        clearable
        style="width: 180px"
      >
        <el-option label="禁用" :value="0" />
        <el-option label="正常" :value="1" />
      </el-select>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 操作按钮 -->
    <div class="table-actions">
      <el-button type="primary" @click="handleAdd">新增</el-button>
    </div>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="username" label="用户名" min-width="100" />
      <el-table-column prop="nickname" label="昵称" min-width="100" />
      <el-table-column prop="email" label="邮箱" min-width="150" />
      <el-table-column prop="phone" label="手机号" min-width="120" />
      <el-table-column prop="gender" label="性别" min-width="80">
        <template #default="{ row }">
          {{ genderMap[row.gender] ?? '未知' }}
        </template>
      </el-table-column>
      <el-table-column prop="roleId" label="角色" min-width="100">
        <template #default="{ row }">
          {{ getRoleName(row.roleId) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" min-width="80">
        <template #default="{ row }">
          <el-tag :type="statusTagMap[row.status]">{{ statusMap[row.status] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="createTime" label="创建时间" min-width="160">
        <template #default="{ row }">
          {{ formatTime(row.createTime) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="140" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">
            编辑
          </el-button>
          <el-button
            type="danger"
            link
            size="small"
            :disabled="row.username === 'admin'"
            @click="handleDelete(row)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-box">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchList"
        @current-change="fetchList"
      />
    </div>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      destroy-on-close
      @close="handleDialogClose"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-width="80px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password">
          <el-input
            v-model="form.password"
            placeholder="默认123456"
            type="password"
            show-password
          />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="form.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-select v-model="form.gender" placeholder="请选择性别" style="width: 100%">
            <el-option label="未知" :value="0" />
            <el-option label="男" :value="1" />
            <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="角色" prop="roleId">
          <el-select v-model="form.roleId" placeholder="请选择角色" style="width: 100%">
            <el-option
              v-for="r in roleOptions"
              :key="r.id"
              :label="r.name"
              :value="r.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="禁用" :value="0" />
            <el-option label="正常" :value="1" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 用户管理页逻辑
 * 分页查询、搜索筛选、增删改查、角色关联
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserList, addUser, updateUser, deleteUser } from '@/api/user'
import { getAllRoles } from '@/api/role'
import { formatTime } from '@/utils/time'

// 性别映射：0-未知, 1-男, 2-女
const genderMap = { 0: '未知', 1: '男', 2: '女' }
// 状态映射：0-禁用, 1-正常
const statusMap = { 0: '禁用', 1: '正常' }
// 状态标签类型
const statusTagMap = { 0: 'danger', 1: 'success' }

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)

// 搜索表单
const searchForm = reactive({
  username: '',
  status: null,
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 表格数据
const tableData = ref([])
// 角色下拉选项（用于表格展示和表单选择）
const roleOptions = ref([])

// 弹窗
const dialogVisible = ref(false)
const dialogTitle = computed(() => (isEdit.value ? '编辑用户' : '新增用户'))
const isEdit = ref(false)
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: null,
  username: '',
  password: '123456',
  nickname: '',
  email: '',
  phone: '',
  gender: 0,
  roleId: null,
  status: 1,
})

// 表单校验规则（新增时校验密码，编辑时不校验）
const formRules = computed(() => ({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  ...(isEdit.value
    ? {}
    : {
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, message: '密码至少6位', trigger: 'blur' },
        ],
      }),
}))

/** 根据角色ID获取角色名称 */
function getRoleName(roleId) {
  const role = roleOptions.value.find((r) => r.id === roleId)
  return role?.name ?? '-'
}

/** 获取用户列表 */
async function fetchList() {
  loading.value = true
  try {
    const res = await getUserList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      username: searchForm.username || undefined,
      status: searchForm.status != null ? searchForm.status : undefined,
    })
    const data = res.data || {}
    tableData.value = data.list || []
    pagination.total = data.total || 0
  } catch (_) {
    tableData.value = []
  } finally {
    loading.value = false
  }
}

/** 获取角色选项 */
async function fetchRoles() {
  try {
    const res = await getAllRoles()
    roleOptions.value = res.data || []
  } catch (_) {
    roleOptions.value = []
  }
}

/** 搜索 */
function handleSearch() {
  pagination.page = 1
  fetchList()
}

/** 重置搜索 */
function handleReset() {
  searchForm.username = ''
  searchForm.status = null
  pagination.page = 1
  fetchList()
}

/** 新增 */
function handleAdd() {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    username: '',
    password: '123456',
    nickname: '',
    email: '',
    phone: '',
    gender: 0,
    roleId: roleOptions.value[0]?.id ?? null,
    status: 1,
  })
  dialogVisible.value = true
}

/** 编辑 */
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    username: row.username,
    password: '',
    nickname: row.nickname || '',
    email: row.email || '',
    phone: row.phone || '',
    gender: row.gender ?? 0,
    roleId: row.roleId ?? null,
    status: row.status ?? 1,
  })
  dialogVisible.value = true
}

/** 删除 */
async function handleDelete(row) {
  if (row.username === 'admin') {
    ElMessage.warning('不能删除管理员账号')
    return
  }
  await ElMessageBox.confirm(
    `确定要删除用户「${row.username}」吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
  try {
    await deleteUser(row.id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (_) {
    // 错误已在 request 拦截器中提示
  }
}

/** 弹窗关闭 */
function handleDialogClose() {
  formRef.value?.resetFields()
}

/** 提交表单 */
async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitLoading.value = true
    try {
      if (isEdit.value) {
        const payload = {
          id: form.id,
          nickname: form.nickname,
          email: form.email,
          phone: form.phone,
          gender: form.gender,
          roleId: form.roleId,
          status: form.status,
        }
        await updateUser(payload)
        ElMessage.success('修改成功')
      } else {
        await addUser({
          username: form.username,
          password: form.password || '123456',
          nickname: form.nickname,
          email: form.email,
          phone: form.phone,
          gender: form.gender,
          roleId: form.roleId,
          status: form.status,
        })
        ElMessage.success('添加成功')
      }
      dialogVisible.value = false
      fetchList()
    } catch (_) {
      // 错误已在 request 拦截器中提示
    } finally {
      submitLoading.value = false
    }
  })
}

onMounted(() => {
  fetchRoles()
  fetchList()
})
</script>
