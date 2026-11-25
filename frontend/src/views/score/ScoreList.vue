<!--
  成绩列表页面
  学生成绩分析系统 - 成绩的增删改查、分页与搜索
  采用深蓝主色 #1a73e8，成绩着色：<60红色，>=90绿色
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
      <el-select
        v-model="searchForm.semester"
        placeholder="学期"
        clearable
      >
        <el-option
          v-for="item in semesterOptions"
          :key="item"
          :label="item"
          :value="item"
        />
      </el-select>
      <el-select
        v-model="searchForm.course"
        placeholder="课程"
        clearable
      >
        <el-option
          v-for="item in courseOptions"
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
      <el-table-column prop="className" label="班级" min-width="100" />
      <el-table-column prop="major" label="专业" min-width="120" />
      <el-table-column prop="semester" label="学期" min-width="100" />
      <el-table-column prop="course" label="课程" min-width="120" />
      <el-table-column prop="score" label="成绩" min-width="80">
        <template #default="{ row }">
          <span :class="getScoreClass(row.score)">{{ row.score }}</span>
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
        <el-form-item label="学期" prop="semester">
          <el-input v-model="form.semester" placeholder="请输入学期，如：2024-2025-1" />
        </el-form-item>
        <el-form-item label="课程" prop="course">
          <el-input v-model="form.course" placeholder="请输入课程名称" />
        </el-form-item>
        <el-form-item label="成绩" prop="score">
          <el-input-number
            v-model="form.score"
            :min="0"
            :max="100"
            :precision="1"
            placeholder="请输入成绩"
            style="width: 100%"
          />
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
 * 成绩列表页逻辑
 * 分页查询、搜索筛选、增删改查
 * 成绩着色：<60红色，>=90绿色
 */
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { formatTime } from '@/utils/time'
import {
  getScoreList,
  addScore,
  updateScore,
  deleteScore,
  getSemesters,
  getCourses,
} from '@/api/score'
import { getClasses, getMajors } from '@/api/student'

// 加载状态
const loading = ref(false)
const submitLoading = ref(false)

// 搜索表单
const searchForm = reactive({
  studentNo: '',
  name: '',
  className: '',
  major: '',
  semester: '',
  course: '',
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

// 表格数据
const tableData = ref([])

// 下拉选项
const classOptions = ref([])
const majorOptions = ref([])
const semesterOptions = ref([])
const courseOptions = ref([])

// 弹窗
const dialogVisible = ref(false)
const dialogTitle = computed(() => (isEdit.value ? '编辑成绩' : '新增成绩'))
const isEdit = ref(false)
const formRef = ref(null)

// 表单数据
const form = reactive({
  id: null,
  studentNo: '',
  semester: '',
  course: '',
  score: 0,
})

// 表单校验规则
const formRules = {
  studentNo: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  semester: [{ required: true, message: '请输入学期', trigger: 'blur' }],
  course: [{ required: true, message: '请输入课程', trigger: 'blur' }],
}

/** 根据成绩返回样式类：<60红色，>=90绿色 */
function getScoreClass(score) {
  if (score == null || score === '') return ''
  const num = Number(score)
  if (num < 60) return 'score-low'
  if (num >= 90) return 'score-high'
  return ''
}

/** 获取成绩列表 */
async function fetchList() {
  loading.value = true
  try {
    const res = await getScoreList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      studentNo: searchForm.studentNo || undefined,
      name: searchForm.name || undefined,
      className: searchForm.className || undefined,
      major: searchForm.major || undefined,
      semester: searchForm.semester || undefined,
      course: searchForm.course || undefined,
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

/** 获取下拉选项 */
async function fetchOptions() {
  try {
    const [classRes, majorRes, semesterRes, courseRes] = await Promise.all([
      getClasses(),
      getMajors(),
      getSemesters(),
      getCourses(),
    ])
    classOptions.value = classRes.data || []
    majorOptions.value = majorRes.data || []
    semesterOptions.value = semesterRes.data || []
    courseOptions.value = courseRes.data || []
  } catch (_) {
    classOptions.value = []
    majorOptions.value = []
    semesterOptions.value = []
    courseOptions.value = []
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
  searchForm.semester = ''
  searchForm.course = ''
  pagination.page = 1
  fetchList()
}

/** 新增 */
function handleAdd() {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    studentNo: '',
    semester: '',
    course: '',
    score: 0,
  })
  dialogVisible.value = true
}

/** 编辑 */
function handleEdit(row) {
  isEdit.value = true
  Object.assign(form, {
    id: row.id,
    studentNo: row.studentNo,
    semester: row.semester,
    course: row.course,
    score: row.score ?? 0,
  })
  dialogVisible.value = true
}

/** 删除 */
async function handleDelete(row) {
  await ElMessageBox.confirm(
    `确定要删除「${row.name}」的《${row.course}》成绩吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
  try {
    await deleteScore(row.id)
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
        await updateScore({
          id: form.id,
          score: form.score,
          semester: form.semester,
          course: form.course,
        })
        ElMessage.success('修改成功')
      } else {
        await addScore({
          studentNo: form.studentNo,
          semester: form.semester,
          course: form.course,
          score: form.score,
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

<style scoped>
/* 成绩着色：<60红色，>=90绿色 */
.score-low {
  color: var(--el-color-danger);
  font-weight: 500;
}
.score-high {
  color: var(--el-color-success);
  font-weight: 500;
}
</style>
