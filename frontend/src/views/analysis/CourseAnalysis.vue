<!--
  课程统计分析
  学生成绩分析系统 - 按学期、课程筛选，展示课程统计表格与跨学期趋势折线图
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="page-card">
    <!-- 筛选栏 -->
    <div class="search-bar">
      <el-select v-model="filters.semester" placeholder="学期" clearable style="width: 180px">
        <el-option v-for="s in semesterOptions" :key="s" :label="s" :value="s" />
      </el-select>
      <el-select v-model="filters.course" placeholder="课程" clearable style="width: 180px">
        <el-option v-for="c in courseOptions" :key="c" :label="c" :value="c" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="course" label="课程" min-width="120" />
      <el-table-column prop="semester" label="学期" min-width="100" />
      <el-table-column prop="avgScore" label="平均分" min-width="90">
        <template #default="{ row }">{{ formatNum(row.avgScore) }}</template>
      </el-table-column>
      <el-table-column prop="totalCount" label="总人数" min-width="90" />
      <el-table-column prop="passRate" label="及格率(%)" min-width="100">
        <template #default="{ row }">{{ formatNum(row.passRate) }}</template>
      </el-table-column>
      <el-table-column prop="excellentRate" label="优秀率(%)" min-width="100">
        <template #default="{ row }">{{ formatNum(row.excellentRate) }}</template>
      </el-table-column>
    </el-table>

    <!-- 折线图：课程平均分跨学期趋势 -->
    <el-card class="chart-card" shadow="hover">
      <template #header><span>课程平均分跨学期趋势</span></template>
      <v-chart class="chart" :option="chartOption" autoresize />
    </el-card>
  </div>
</template>

<script setup>
/**
 * 课程统计分析
 * 筛选：学期、课程；表格展示课程统计；折线图展示各课程跨学期平均分趋势
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { getCourseStats } from '@/api/analysis'
import { getSemesters, getCourses } from '@/api/score'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart, PieChart, RadarChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  RadarComponent,
} from 'echarts/components'

use([
  CanvasRenderer,
  BarChart,
  LineChart,
  PieChart,
  RadarChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  RadarComponent,
])

// 主色及辅助色（蓝、绿、红、黄、灰、深蓝）
const CHART_COLORS = ['#1a73e8', '#34a853', '#ea4335', '#fbbc04', '#5f6368', '#185abc']

const loading = ref(false)
const tableData = ref([])
const semesterOptions = ref([])
const courseOptions = ref([])

const filters = reactive({
  semester: '',
  course: '',
})

/** 格式化数字 */
function formatNum(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

/** 折线图配置：各课程跨学期平均分趋势 */
const chartOption = computed(() => {
  // 从表格数据构建：按课程分组，x轴为学期
  const semesters = [...new Set(tableData.value.map((r) => r.semester).filter(Boolean))]
  const courseMap = {}
  tableData.value.forEach((r) => {
    const name = r.course || '-'
    if (!courseMap[name]) courseMap[name] = {}
    courseMap[name][r.semester] = Number(r.avgScore) || 0
  })
  const series = Object.entries(courseMap).map(([name, dataBySem], idx) => ({
    name,
    type: 'line',
    data: semesters.map((s) => dataBySem[s] ?? null),
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
    itemStyle: { color: CHART_COLORS[idx % CHART_COLORS.length] },
  }))
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'axis' },
    legend: { data: Object.keys(courseMap), bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: semesters },
    yAxis: { type: 'value', name: '平均分' },
    series,
  }
})

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getCourseStats({
      semester: filters.semester || undefined,
      course: filters.course || undefined,
    })
    const data = res?.data ?? res
    tableData.value = Array.isArray(data) ? data : data?.list ?? []
  } catch (e) {
    tableData.value = []
  } finally {
    loading.value = false
  }
}

/** 重置筛选 */
function handleReset() {
  filters.semester = ''
  filters.course = ''
  loadData()
}

/** 加载下拉选项 */
async function fetchOptions() {
  try {
    const [semRes, courseRes] = await Promise.all([getSemesters(), getCourses()])
    semesterOptions.value = semRes?.data ?? semRes ?? []
    courseOptions.value = courseRes?.data ?? courseRes ?? []
  } catch (_) {
    semesterOptions.value = []
    courseOptions.value = []
  }
}

onMounted(() => {
  fetchOptions()
  loadData()
})
</script>

<style scoped>
.chart-card {
  margin-top: 20px;
}
.chart {
  width: 100%;
  height: 320px;
}
</style>
