<!--
  成绩排名分析
  学生成绩分析系统 - 按学期、班级、排名类型(总分/单科)、课程筛选，分页展示排名表
  API 返回：{ list, total, page, pageSize }
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="page-card">
    <!-- 筛选栏 -->
    <div class="search-bar">
      <el-select v-model="filters.semester" placeholder="学期" clearable style="width: 180px">
        <el-option v-for="s in semesterOptions" :key="s" :label="s" :value="s" />
      </el-select>
      <el-select v-model="filters.className" placeholder="班级" clearable style="width: 180px">
        <el-option v-for="c in classOptions" :key="c" :label="c" :value="c" />
      </el-select>
      <el-select v-model="filters.rankType" placeholder="排名类型" style="width: 180px">
        <el-option label="总分排名" value="total" />
        <el-option label="单科排名" value="course" />
      </el-select>
      <el-select
        v-if="filters.rankType === 'course'"
        v-model="filters.course"
        placeholder="课程"
        clearable
        style="width: 180px"
      >
        <el-option v-for="c in courseOptions" :key="c" :label="c" :value="c" />
      </el-select>
      <el-button type="primary" @click="handleSearch">查询</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 表格：总分排名 / 单科排名 列不同 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="rank" label="排名" min-width="80" />
      <el-table-column prop="studentNo" label="学号" min-width="110" />
      <el-table-column prop="name" label="姓名" min-width="90" />
      <el-table-column prop="className" label="班级" min-width="100" />
      <el-table-column prop="major" label="专业" min-width="120" />
      <el-table-column
        v-if="filters.rankType === 'total'"
        prop="totalScore"
        label="总分"
        min-width="90"
      />
      <el-table-column
        v-if="filters.rankType === 'total'"
        prop="avgScore"
        label="平均分"
        min-width="90"
      >
        <template #default="{ row }">{{ formatNum(row.avgScore) }}</template>
      </el-table-column>
      <el-table-column
        v-if="filters.rankType === 'course'"
        prop="score"
        label="成绩"
        min-width="90"
      />
    </el-table>

    <!-- 分页 -->
    <div class="pagination-box">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </div>
  </div>
</template>

<script setup>
/**
 * 成绩排名分析
 * 筛选：学期、班级、排名类型(总分/单科)、课程(仅单科时显示)
 * 总分排名列：排名、学号、姓名、班级、专业、总分、平均分
 * 单科排名列：排名、学号、姓名、班级、专业、成绩
 */
import { ref, reactive, watch, onMounted } from 'vue'
import { getScoreRanking } from '@/api/analysis'
import { getSemesters, getCourses } from '@/api/score'
import { getClasses } from '@/api/student'

const loading = ref(false)
const tableData = ref([])
const semesterOptions = ref([])
const classOptions = ref([])
const courseOptions = ref([])

const filters = reactive({
  semester: '',
  className: '',
  rankType: 'total',
  course: '',
})

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0,
})

/** 格式化数字 */
function formatNum(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const params = {
      semester: filters.semester || undefined,
      className: filters.className || undefined,
      rankType: filters.rankType,
      page: pagination.page,
      pageSize: pagination.pageSize,
    }
    if (filters.rankType === 'course') {
      params.course = filters.course || undefined
    }
    const res = await getScoreRanking(params)
    const data = res?.data ?? res
    tableData.value = data?.list ?? []
    pagination.total = data?.total ?? 0
  } catch (e) {
    tableData.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

/** 搜索：重置到第一页 */
function handleSearch() {
  pagination.page = 1
  loadData()
}

/** 重置筛选 */
function handleReset() {
  filters.semester = ''
  filters.className = ''
  filters.rankType = 'total'
  filters.course = ''
  pagination.page = 1
  loadData()
}

/** 排名类型切换时重置课程并查询 */
watch(
  () => filters.rankType,
  () => {
    filters.course = ''
    pagination.page = 1
    loadData()
  }
)

/** 加载下拉选项 */
async function fetchOptions() {
  try {
    const [semRes, courseRes, classRes] = await Promise.all([
      getSemesters(),
      getCourses(),
      getClasses(),
    ])
    semesterOptions.value = semRes?.data ?? semRes ?? []
    courseOptions.value = courseRes?.data ?? courseRes ?? []
    classOptions.value = classRes?.data ?? classRes ?? []
  } catch (_) {
    semesterOptions.value = []
    courseOptions.value = []
    classOptions.value = []
  }
}

onMounted(() => {
  fetchOptions()
  loadData()
})
</script>
