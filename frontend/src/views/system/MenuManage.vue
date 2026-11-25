<!--
  菜单管理页面（此页面在菜单中隐藏，但可通过路由访问）
  学生成绩分析系统 - 菜单树形结构增删改查
  采用深蓝主色 #1a73e8，专业商务风格
-->
<template>
  <div class="page-card">
    <!-- 操作按钮 -->
    <div class="table-actions">
      <el-button type="primary" @click="handleAdd(null)">新增根菜单</el-button>
    </div>

    <!-- 树形表格 -->
    <el-table
      v-loading="loading"
      :data="tableData"
      row-key="id"
      border
      stripe
      default-expand-all
      :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
    >
      <el-table-column prop="name" label="菜单名称" min-width="140" />
      <el-table-column prop="path" label="路径" min-width="160" show-overflow-tooltip />
      <el-table-column prop="component" label="组件" min-width="160" show-overflow-tooltip />
      <el-table-column prop="icon" label="图标" min-width="100">
        <template #default="{ row }">
          {{ row.icon || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="sortOrder" label="排序" min-width="80" align="center" />
      <el-table-column prop="menuType" label="类型" min-width="100">
        <template #default="{ row }">
          {{ menuTypeMap[row.menuType] ?? '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="visible" label="可见" min-width="80">
        <template #default="{ row }">
          {{ visibleMap[row.visible] ?? '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" min-width="80">
        <template #default="{ row }">
          <el-tag :type="statusTagMap[row.status]">{{ statusMap[row.status] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleAdd(row)">
            新增子菜单
          </el-button>
          <el-button type="primary" link size="small" @click="handleEdit(row)">
            编辑
          </el-button>
          <el-button
            type="danger"
            link
            size="small"
            :disabled="hasChildren(row)"
            @click="handleDelete(row)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="520px"
      destroy-on-close
      @close="handleDialogClose"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-width="90px"
      >
        <el-form-item label="上级菜单" prop="parentId">
          <el-tree-select
            v-model="form.parentId"
            :data="menuTreeOptions"
            :props="{ label: 'name', value: 'id' }"
            placeholder="请选择上级菜单（不选则为根菜单）"
            check-strictly
            clearable
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="菜单名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入菜单名称" />
        </el-form-item>
        <el-form-item label="路径" prop="path">
          <el-input v-model="form.path" placeholder="如 /system/user" />
        </el-form-item>
        <el-form-item label="组件" prop="component">
          <el-input v-model="form.component" placeholder="如 views/system/UserManage.vue" />
        </el-form-item>
        <el-form-item label="图标" prop="icon">
          <el-input v-model="form.icon" placeholder="如 Menu" />
        </el-form-item>
        <el-form-item label="排序" prop="sortOrder">
          <el-input-number v-model="form.sortOrder" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="类型" prop="menuType">
          <el-select v-model="form.menuType" placeholder="请选择类型" style="width: 100%">
            <el-option label="目录" :value="1" />
            <el-option label="菜单" :value="2" />
            <el-option label="按钮" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="可见" prop="visible">
          <el-select v-model="form.visible" placeholder="请选择" style="width: 100%">
            <el-option label="隐藏" :value="0" />
            <el-option label="显示" :value="1" />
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
 * 菜单管理页逻辑
 * 树形结构、增删改查、父子级关系
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMenuList, addMenu, updateMenu, deleteMenu } from '@/api/menu'
import { formatTime } from '@/utils/time'

// 菜单类型：1-目录 2-菜单 3-按钮
const menuTypeMap = { 1: '目录', 2: '菜单', 3: '按钮' }
// 可见：0-隐藏 1-显示
const visibleMap = { 0: '隐藏', 1: '显示' }
// 状态：0-禁用 1-正常
const statusMap = { 0: '禁用', 1: '正常' }
const statusTagMap = { 0: 'danger', 1: 'success' }

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)

// 表格数据（树形）
const tableData = ref([])
// 用于 el-tree-select 的扁平树选项（含根节点）
const menuTreeOptions = ref([])

// 弹窗
const dialogVisible = ref(false)
const dialogTitle = computed(() => (isEdit.value ? '编辑菜单' : '新增菜单'))
const isEdit = ref(false)
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: null,
  parentId: null,
  name: '',
  path: '',
  component: '',
  icon: '',
  sortOrder: 0,
  menuType: 1,
  visible: 1,
  status: 1,
})

// 表单校验规则
const formRules = {
  name: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }],
}

/** 是否有子节点（有子节点不可删除） */
function hasChildren(row) {
  return row.children && row.children.length > 0
}

/** 构建树形选择器数据（根节点 + 树结构） */
function buildTreeSelectOptions(list, parentId) {
  const isRoot = parentId === null || parentId === undefined
  const roots = (list || []).filter((m) =>
    isRoot ? !(m.parentId ?? 0) : (m.parentId ?? 0) === parentId
  )
  return roots.map((m) => ({
    id: m.id,
    name: m.name,
    children: buildTreeSelectOptions(list, m.id),
  }))
}

/** 将扁平列表转为树形 */
function toTree(items, pid) {
  const isRoot = pid === null || pid === undefined
  return (items || [])
    .filter((i) => (isRoot ? !(i.parentId ?? 0) : (i.parentId ?? 0) === pid))
    .map((i) => ({
      ...i,
      children: toTree(items, i.id),
    }))
    .map((i) => (i.children?.length ? i : { ...i, children: undefined }))
}

/** 获取菜单列表（树形） */
async function fetchList() {
  loading.value = true
  try {
    const res = await getMenuList()
    const list = res.data || []
    const arr = Array.isArray(list) ? list : []
    // 若接口返回已是树形，取第一层；否则从扁平构建
    const isTree = arr.some((m) => m.children && Array.isArray(m.children))
    if (isTree) {
      tableData.value = arr
    } else {
      tableData.value = toTree(arr, null)
    }
    // 构建树选择器选项（根 + 子级）
    const rootOpt = { id: null, name: '根菜单', children: buildTreeSelectOptions(arr, null) }
    menuTreeOptions.value = [rootOpt]
  } catch (_) {
    tableData.value = []
    menuTreeOptions.value = []
  } finally {
    loading.value = false
  }
}

/** 新增（parent 为 null 表示根，否则为父节点） */
function handleAdd(parent) {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    parentId: parent?.id ?? null,
    name: '',
    path: '',
    component: '',
    icon: '',
    sortOrder: 0,
    menuType: parent ? 2 : 1,
    visible: 1,
    status: 1,
  })
  dialogVisible.value = true
}

/** 编辑 */
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    parentId: row.parentId ?? null,
    name: row.name || '',
    path: row.path || '',
    component: row.component || '',
    icon: row.icon || '',
    sortOrder: row.sortOrder ?? 0,
    menuType: row.menuType ?? 1,
    visible: row.visible ?? 1,
    status: row.status ?? 1,
  })
  dialogVisible.value = true
}

/** 删除 */
async function handleDelete(row) {
  if (hasChildren(row)) {
    ElMessage.warning('存在子菜单，无法删除')
    return
  }
  await ElMessageBox.confirm(
    `确定要删除菜单「${row.name}」吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
  try {
    await deleteMenu(row.id)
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
        await updateMenu({
          id: form.id,
          parentId: form.parentId,
          name: form.name,
          path: form.path,
          component: form.component,
          icon: form.icon,
          sortOrder: form.sortOrder,
          menuType: form.menuType,
          visible: form.visible,
          status: form.status,
        })
        ElMessage.success('修改成功')
      } else {
        await addMenu({
          parentId: form.parentId,
          name: form.name,
          path: form.path,
          component: form.component,
          icon: form.icon,
          sortOrder: form.sortOrder,
          menuType: form.menuType,
          visible: form.visible,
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
  fetchList()
})
</script>
