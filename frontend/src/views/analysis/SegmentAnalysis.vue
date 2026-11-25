<!--
  分数段统计分析
  学生成绩分析系统 - 按学期、课程、班级筛选，展示分数段堆叠柱状图与表格
  API 返回格式：[{ course, segments: { '0-59': n, '60-69': n, ... } }]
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
      <el-select v-model="filters.className" placeholder="班级" clearable style="width: 180px">
        <el-option v-for="c in classOptions" :key="c" :label="c" :value="c" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 堆叠柱状图：各课程分数段分布 -->
    <el-card class="chart-card" shadow="hover">
      <template #header><span>各课程分数段分布</span></template>
      <v-chart class="chart" :option="chartOption" autoresize />
    </el-card>

    <!-- 表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="course" label="课程" min-width="120" />
      <el-table-column prop="seg0" label="0-59" min-width="80" />
      <el-table-column prop="seg60" label="60-69" min-width="80" />
      <el-table-column prop="seg70" label="70-79" min-width="80" />
      <el-table-column prop="seg80" label="80-89" min-width="80" />
      <el-table-column prop="seg90" label="90-100" min-width="90" />
    </el-table>
  </div>
</template>

<script setup>
/**
 * 分数段统计分析
 * 筛选：学期、课程、班级；堆叠柱状图展示各课程分数段；表格展示明细
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { getScoreSegments } from '@/api/analysis'
import { getSemesters, getCourses } from '@/api/score'
import { getClasses } from '@/api/student'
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

// 分数段顺序及颜色（不及格红、及格蓝绿黄等）
const SEGMENT_KEYS = ['0-59', '60-69', '70-79', '80-89', '90-100']
const SEGMENT_COLORS = ['#ea4335', '#fbbc04', '#34a853', '#1a73e8', '#185abc']

const loading = ref(false)
const rawData = ref([]) // [{ course, segments: {...} }]
const tableData = ref([])
const semesterOptions = ref([])
const courseOptions = ref([])
const classOptions = ref([])

const filters = reactive({
  semester: '',
  course: '',
  className: '',
})

/** 将 API 数据转为表格行 */
function toTableRows(list) {
  return list.map((item) => {
    const seg = item.segments || {}
    return {
      course: item.course || '-',
      seg0: seg['0-59'] ?? 0,
      seg60: seg['60-69'] ?? 0,
      seg70: seg['70-79'] ?? 0,
      seg80: seg['80-89'] ?? 0,
      seg90: seg['90-100'] ?? 0,
    }
  })
}

/** 堆叠柱状图配置 */
const chartOption = computed(() => {
  const list = rawData.value
  const categories = list.map((r) => r.course || '-')
  const series = SEGMENT_KEYS.map((key, idx) => ({
    name: key,
    type: 'bar',
    stack: 'total',
    data: list.map((r) => (r.segments || {})[key] ?? 0),
    itemStyle: { color: SEGMENT_COLORS[idx] },
  }))
  return {
    color: SEGMENT_COLORS,
    tooltip: { trigger: 'axis' },
    legend: { data: SEGMENT_KEYS, bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      data: categories,
      axisLabel: { rotate: 30 },
    },
    yAxis: { type: 'value', name: '人数' },
    series,
  }
})

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getScoreSegments({
      semester: filters.semester || undefined,
      course: filters.course || undefined,
      className: filters.className || undefined,
    })
    const data = res?.data ?? res
    const list = Array.isArray(data) ? data : data?.list ?? []
    rawData.value = list
    tableData.value = toTableRows(list)
  } catch (e) {
    rawData.value = []
    tableData.value = []
  } finally {
    loading.value = false
  }
}

/** 重置筛选 */
function handleReset() {
  filters.semester = ''
  filters.course = ''
  filters.className = ''
  loadData()
}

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

<style scoped>
.chart-card {
  margin-bottom: 20px;
}
.chart {
  width: 100%;
  height: 320px;
}
</style>
