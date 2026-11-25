<!--
  班级统计分析
  学生成绩分析系统 - 按班级、学期、课程筛选，展示班级成绩统计表格与柱状图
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
      <el-select v-model="filters.course" placeholder="课程" clearable style="width: 180px">
        <el-option v-for="c in courseOptions" :key="c" :label="c" :value="c" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <el-table v-loading="loading" :data="tableData" border stripe>
      <el-table-column prop="className" label="班级" min-width="100" />
      <el-table-column prop="course" label="课程" min-width="120" />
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
      <el-table-column prop="maxScore" label="最高分" min-width="90" />
      <el-table-column prop="minScore" label="最低分" min-width="90" />
    </el-table>

    <!-- 柱状图：各班级平均分 -->
    <el-card class="chart-card" shadow="hover">
      <template #header><span>各班级平均分对比</span></template>
      <v-chart class="chart" :option="chartOption" autoresize />
    </el-card>
  </div>
</template>

<script setup>
/**
 * 班级统计分析
 * 筛选：学期、班级、课程；表格展示班级成绩统计；柱状图展示各班级平均分
 */
import { ref, reactive, computed, onMounted } from 'vue'
import { getClassStats } from '@/api/analysis'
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

// 主色
const CHART_COLOR = '#1a73e8'

const loading = ref(false)
const tableData = ref([])
const semesterOptions = ref([])
const classOptions = ref([])
const courseOptions = ref([])

const filters = reactive({
  semester: '',
  className: '',
  course: '',
})

/** 格式化数字 */
function formatNum(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

/** 柱状图配置：各班级平均分 */
const chartOption = computed(() => {
  const categories = tableData.value.map((r) => r.className || '-')
  const values = tableData.value.map((r) => Number(r.avgScore) || 0)
  return {
    color: [CHART_COLOR],
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      data: categories,
      axisLabel: { rotate: 30 },
    },
    yAxis: { type: 'value', name: '平均分' },
    series: [{ type: 'bar', data: values, barWidth: '50%' }],
  }
})

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getClassStats({
      semester: filters.semester || undefined,
      className: filters.className || undefined,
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
  filters.className = ''
  filters.course = ''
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
  margin-top: 20px;
}
.chart {
  width: 100%;
  height: 320px;
}
</style>
