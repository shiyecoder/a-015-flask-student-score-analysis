<!--
  学生列表页面
  学生成绩分析系统 - 学生信息的增删改查、分页与搜索
  采用深蓝主色 #1a73e8，专业商务风格
-->
<template>
  <div class="page-card">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchForm.studentNo"
        placeholder="学号"
        clearable
        @keyup.enter="handleSearch"
      />
      <el-input
        v-model="searchForm.name"
        placeholder="姓名"
        clearable
        @keyup.enter="handleSearch"
      />
      <el-select
        v-model="searchForm.className"
        placeholder="班级"
        clearable
      >
        <el-option
          v-for="item in classOptions"
          :key="item"
          :label="item"
          :value="item"
        />
      </el-select>
      <el-select
        v-model="searchForm.major"
        placeholder="专业"
        clearable
      >
        <el-option
          v-for="item in majorOptions"
          :key="item"
          :label="item"
          :value="item"
        />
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
      <el-table-column prop="studentNo" label="学号" min-width="100" />
      <el-table-column prop="name" label="姓名" min-width="90" />
      <el-table-column prop="gender" label="性别" min-width="70">
        <template #default="{ row }">
          {{ genderMap[row.gender] ?? '未知' }}
        </template>
      </el-table-column>
      <el-table-column prop="className" label="班级" min-width="100" />
      <el-table-column prop="major" label="专业" min-width="120" />
      <el-table-column prop="phone" label="电话" min-width="120" />
      <el-table-column prop="email" label="邮箱" min-width="150" />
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
          <el-button type="danger" link size="small" @click="handleDelete(row)">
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
        <el-form-item label="学号" prop="studentNo">
          <el-input
            v-model="form.studentNo"
            placeholder="请输入学号"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-select v-model="form.gender" placeholder="请选择性别" style="width: 100%">
            <el-option label="未知" :value="0" />
            <el-option label="男" :value="1" />
            <el-option label="女" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级" prop="className">
          <el-input v-model="form.className" placeholder="请输入班级" />
        </el-form-item>
        <el-form-item label="专业" prop="major">
          <el-input v-model="form.major" placeholder="请输入专业" />
        </el-form-item>
        <el-form-item label="电话" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入电话" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="休学" :value="0" />
            <el-option label="在读" :value="1" />
            <el-option label="毕业" :value="2" />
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
 * 学生列表页逻辑
 * 分页查询、搜索筛选、增删改查
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { formatTime } from '@/utils/time'
import {
  getStudentList,
  addStudent,
  updateStudent,
  deleteStudent,
} from '@/api/student'
import { getClasses, getMajors } from '@/api/student'

// 性别映射：0-未知, 1-男, 2-女
const genderMap = { 0: '未知', 1: '男', 2: '女' }
// 状态映射：0-休学, 1-在读, 2-毕业
const statusMap = { 0: '休学', 1: '在读', 2: '毕业' }
// 状态标签类型：danger/success/info
const statusTagMap = { 0: 'danger', 1: 'success', 2: 'info' }

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)

// 搜索表单
const searchForm = reactive({
  studentNo: '',
  name: '',
  className: '',
  major: '',
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 表格数据
const tableData = ref([])

// 班级、专业下拉选项
const classOptions = ref([])
const majorOptions = ref([])

// 弹窗
const dialogVisible = ref(false)
const dialogTitle = computed(() => (isEdit.value ? '编辑学生' : '新增学生'))
const isEdit = ref(false)
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: null,
  studentNo: '',
  name: '',
  gender: 0,
  className: '',
  major: '',
  phone: '',
  email: '',
  status: 1,
})

// 表单校验规则
const formRules = {
  studentNo: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
}

/** 获取学生列表 */
async function fetchList() {
  loading.value = true
  try {
    const res = await getStudentList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      studentNo: searchForm.studentNo || undefined,
      name: searchForm.name || undefined,
      className: searchForm.className || undefined,
      major: searchForm.major || undefined,
    })
    const data = res.data || {}
    tableData.value = data.list || []
    pagination.total = data.total || 0
  } catch (err) {
    tableData.value = []
  } finally {
    loading.value = false
  }
}

/** 获取班级、专业选项 */
async function fetchOptions() {
  try {
    const [classRes, majorRes] = await Promise.all([
      getClasses(),
      getMajors(),
    ])
    classOptions.value = classRes.data || []
    majorOptions.value = majorRes.data || []
  } catch (_) {
    classOptions.value = []
    majorOptions.value = []
  }
}

/** 搜索 */
function handleSearch() {
  pagination.page = 1
  fetchList()
}

/** 重置搜索 */
function handleReset() {
  searchForm.studentNo = ''
  searchForm.name = ''
  searchForm.className = ''
  searchForm.major = ''
  pagination.page = 1
  fetchList()
}

/** 新增 */
function handleAdd() {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    studentNo: '',
    name: '',
    gender: 0,
    className: '',
    major: '',
    phone: '',
    email: '',
    status: 1,
  })
  dialogVisible.value = true
}

/** 编辑 */
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    studentNo: row.studentNo,
    name: row.name,
    gender: row.gender ?? 0,
    className: row.className || '',
    major: row.major || '',
    phone: row.phone || '',
    email: row.email || '',
    status: row.status ?? 1,
  })
  dialogVisible.value = true
}

/** 删除 */
async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确定要删除学生「${row.name}」吗？此操作将同时删除其所有成绩记录。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
  try {
    await deleteStudent(row.id)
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
        await updateStudent({
          id: form.id,
          name: form.name,
          gender: form.gender,
          className: form.className,
          major: form.major,
          phone: form.phone,
          email: form.email,
          status: form.status,
        })
        ElMessage.success('修改成功')
      } else {
        await addStudent({
          studentNo: form.studentNo,
          name: form.name,
          gender: form.gender,
          className: form.className,
          major: form.major,
          phone: form.phone,
          email: form.email,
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
  fetchOptions()
  fetchList()
})
</script>

