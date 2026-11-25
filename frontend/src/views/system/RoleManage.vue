<!--
  角色管理页面
  学生成绩分析系统 - 角色增删改查、菜单分配
  采用深蓝主色 #1a73e8，专业商务风格
-->
<template>
  <div class="page-card">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchForm.name"
        placeholder="角色名称"
        clearable
        style="width: 200px"
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 操作按钮 -->
    <div class="table-actions">
      <el-button type="primary" @click="handleAdd">新增</el-button>
    </div>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="name" label="角色名称" min-width="120" />
      <el-table-column prop="code" label="角色编码" min-width="120" />
      <el-table-column prop="description" label="描述" min-width="180" show-overflow-tooltip />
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
      <el-table-column label="操作" min-width="180" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleEdit(row)">
            编辑
          </el-button>
          <el-button type="primary" link size="small" @click="handleAssignMenu(row)">
            分配菜单
          </el-button>
          <el-button
            type="danger"
            link
            size="small"
            :disabled="isBuiltinRole(row.code)"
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
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item label="角色编码" prop="code">
          <el-input
            v-model="form.code"
            placeholder="请输入角色编码"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入描述"
          />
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

    <!-- 分配菜单弹窗 -->
    <el-dialog
      v-model="menuDialogVisible"
      title="分配菜单"
      width="400px"
      destroy-on-close
      @close="handleMenuDialogClose"
    >
      <el-tree
        ref="menuTreeRef"
        :data="menuTreeData"
        :props="{ label: 'name', children: 'children' }"
        node-key="id"
        show-checkbox
        default-expand-all
      />
      <template #footer>
        <el-button @click="menuDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="menuSubmitLoading" @click="handleMenuSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 角色管理页逻辑
 * 分页查询、搜索筛选、增删改查、菜单分配
 */
import { ref, reactive, onMounted, computed, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getRoleList,
  addRole,
  updateRole,
  deleteRole,
  getRoleMenus,
  assignMenus,
} from '@/api/role'
import { getAllMenus } from '@/api/menu'
import { formatTime } from '@/utils/time'

// 内置角色编码（不可删除）
const BUILTIN_ROLES = ['admin', 'teacher', 'student']
// 菜单管理名称（分配树中隐藏）
const MENU_MANAGE_NAME = '菜单管理'

// 状态映射：0-禁用, 1-正常
const statusMap = { 0: '禁用', 1: '正常' }
const statusTagMap = { 0: 'danger', 1: 'success' }

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)
const menuSubmitLoading = ref(false)

// 搜索表单
const searchForm = reactive({
  name: '',
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 表格数据
const tableData = ref([])

// 弹窗
const dialogVisible = ref(false)
const dialogTitle = computed(() => (isEdit.value ? '编辑角色' : '新增角色'))
const isEdit = ref(false)
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: null,
  name: '',
  code: '',
  description: '',
  status: 1,
})

// 表单校验规则
const formRules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入角色编码', trigger: 'blur' }],
}

/** 是否为内置角色（不可删除） */
function isBuiltinRole(code) {
  return BUILTIN_ROLES.includes(code?.toLowerCase?.() ?? '')
}

/** 将扁平菜单列表转为树形 */
function menusToTree(items, pid = null) {
  const isRoot = pid === null || pid === undefined
  const list = Array.isArray(items) ? items : []
  return list
    .filter((m) => (isRoot ? !(m.parentId ?? 0) : (m.parentId ?? 0) === pid))
    .map((m) => ({
      ...m,
      children: menusToTree(list, m.id),
    }))
    .map((m) => (m.children?.length ? m : { ...m, children: undefined }))
}

/** 递归过滤掉菜单管理节点（仅从分配树显示中隐藏） */
function filterMenuTree(nodes) {
  if (!nodes || !nodes.length) return []
  return nodes
    .filter((n) => n.name !== MENU_MANAGE_NAME)
    .map((n) => ({
      ...n,
      children: n.children?.length ? filterMenuTree(n.children) : undefined,
    }))
}

// 分配菜单弹窗
const menuDialogVisible = ref(false)
const menuTreeRef = ref(null)
const menuTreeData = ref([])
const currentAssignRoleId = ref(null)

/** 获取角色列表 */
async function fetchList() {
  loading.value = true
  try {
    const res = await getRoleList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      name: searchForm.name || undefined,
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

/** 搜索 */
function handleSearch() {
  pagination.page = 1
  fetchList()
}

/** 重置搜索 */
function handleReset() {
  searchForm.name = ''
  pagination.page = 1
  fetchList()
}

/** 新增 */
function handleAdd() {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    name: '',
    code: '',
    description: '',
    status: 1,
  })
  dialogVisible.value = true
}

/** 编辑 */
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    name: row.name,
    code: row.code,
    description: row.description || '',
    status: row.status ?? 1,
  })
  dialogVisible.value = true
}

/** 删除 */
async function handleDelete(row) {
  if (isBuiltinRole(row.code)) {
    ElMessage.warning('内置角色（admin/teacher/student）不可删除')
    return
  }
  await ElMessageBox.confirm(
    `确定要删除角色「${row.name}」吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
  try {
    await deleteRole(row.id)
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
        await updateRole({
          id: form.id,
          name: form.name,
          description: form.description,
          status: form.status,
        })
        ElMessage.success('修改成功')
      } else {
        await addRole({
          name: form.name,
          code: form.code,
          description: form.description,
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

/** 打开分配菜单弹窗 */
async function handleAssignMenu(row) {
  currentAssignRoleId.value = row.id
  menuDialogVisible.value = true
  try {
    const [menusRes, roleMenusRes] = await Promise.all([
      getAllMenus(),
      getRoleMenus(row.id),
    ])
    const allMenus = menusRes.data || []
    const roleMenuIds = roleMenusRes.data || []
    // 若接口返回树形则直接用，否则从扁平构建；再过滤掉菜单管理
    const rawTree = Array.isArray(allMenus) && allMenus.some((m) => m.children?.length)
      ? allMenus
      : menusToTree(allMenus)
    menuTreeData.value = filterMenuTree(rawTree)
    await nextTick()
    menuTreeRef.value?.setCheckedKeys(roleMenuIds)
  } catch (_) {
    menuTreeData.value = []
  }
}

/** 分配菜单弹窗关闭 */
function handleMenuDialogClose() {
  currentAssignRoleId.value = null
  menuTreeData.value = []
}

/** 提交菜单分配 */
async function handleMenuSubmit() {
  if (!menuTreeRef.value || !currentAssignRoleId.value) return
  const checked = menuTreeRef.value.getCheckedKeys()
  const halfChecked = menuTreeRef.value.getHalfCheckedKeys()
  const menuIds = [...checked, ...halfChecked]
  menuSubmitLoading.value = true
  try {
    await assignMenus({ roleId: currentAssignRoleId.value, menuIds })
    ElMessage.success('分配成功')
    menuDialogVisible.value = false
  } catch (_) {
    // 错误已在 request 拦截器中提示
  } finally {
    menuSubmitLoading.value = false
  }
}

onMounted(() => {
  fetchList()
})
</script>
