<!--
  持续低迷预警页面
  学生成绩分析系统 - 筛选成绩持续低迷学生，展示低迷学期与整体均分
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="page-card">
    <!-- 搜索栏：阈值、班级、专业 -->
    <div class="search-bar">
      <el-input-number
        v-model="searchForm.threshold"
        :min="0"
        :max="100"
        placeholder="分数阈值"
        controls-position="right"
        style="width: 180px"
      />
      <el-select
        v-model="searchForm.className"
        placeholder="班级"
        clearable
        style="width: 180px"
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
        style="width: 180px"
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

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="studentNo" label="学号" />
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="className" label="班级" />
      <el-table-column prop="major" label="专业" />
      <el-table-column label="低迷学期" min-width="180">
        <template #default="{ row }">
          <template v-if="row.lowSemesters && row.lowSemesters.length">
            <el-tag
              v-for="(sem, idx) in row.lowSemesters"
              :key="idx"
              size="small"
              class="semester-tag"
            >
              {{ sem }}
            </el-tag>
          </template>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="lowCount" label="低迷学期数" />
      <el-table-column prop="overallAvg" label="整体均分">
        <template #default="{ row }">
          {{ row.overallAvg != null ? row.overallAvg.toFixed(1) : '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="level" label="预警等级">
        <template #default="{ row }">
          <el-tag v-if="row.level === '严重'" type="danger">严重</el-tag>
          <el-tag v-else-if="row.level === '警告'" type="warning">警告</el-tag>
          <span v-else>{{ row.level || '-' }}</span>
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
  </div>
</template>

<script setup>
/**
 * 持续低迷预警页逻辑
 * 筛选条件：分数阈值(默认60)、班级、专业
 * API 返回：list, total, page, pageSize
 */
import { ref, reactive, onMounted } from 'vue'
import { getLowWarning } from '@/api/warning'
import { getClasses, getMajors } from '@/api/student'

// 加载状态
const loading = ref(false)

// 搜索表单：阈值默认 60
const searchForm = reactive({
  threshold: 60,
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

/** 获取低迷预警列表 */
async function fetchList() {
  loading.value = true
  try {
    const res = await getLowWarning({
      page: pagination.page,
      pageSize: pagination.pageSize,
      threshold: searchForm.threshold,
      className: searchForm.className || undefined,
      major: searchForm.major || undefined,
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

/** 重置 */
function handleReset() {
  searchForm.threshold = 60
  searchForm.className = ''
  searchForm.major = ''
  pagination.page = 1
  fetchList()
}

onMounted(() => {
  fetchOptions()
  fetchList()
})
</script>

<style scoped>
.semester-tag {
  margin-right: 4px;
  margin-bottom: 4px;
}
</style>
