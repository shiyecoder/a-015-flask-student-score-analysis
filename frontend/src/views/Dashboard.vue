<template>
  <!-- 仪表盘主容器：单屏展示，无滚动 -->
  <div class="dashboard">
    <!-- 顶部：4个统计卡片 -->
    <div class="stat-cards">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" style="background: #e8f0fe; color: #1a73e8">
            <el-icon :size="24"><User /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ cards.studentCount ?? '-' }}</span>
            <span class="stat-label">学生总数</span>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" style="background: #e6f4ea; color: #34a853">
            <el-icon :size="24"><Document /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ cards.scoreCount ?? '-' }}</span>
            <span class="stat-label">成绩记录</span>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" style="background: #fce8e6; color: #ea4335">
            <el-icon :size="24"><School /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ cards.majorCount ?? '-' }}</span>
            <span class="stat-label">专业数</span>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon" style="background: #fef7e0; color: #fbbc04">
            <el-icon :size="24"><TrendCharts /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ formatAvg(cards.overallAvg) }}</span>
            <span class="stat-label">全校平均分</span>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 中间行：3个图表 -->
    <div class="chart-row chart-row-3">
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>各专业平均分对比</span>
        </template>
        <v-chart class="chart" :option="chartMajorAvgOption" autoresize />
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>各学期平均分趋势</span>
        </template>
        <v-chart class="chart" :option="chartSemesterTrendOption" autoresize />
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>全校分数段分布</span>
        </template>
        <v-chart class="chart" :option="chartScoreDistOption" autoresize />
      </el-card>
    </div>

    <!-- 底部行：4个图表 -->
    <div class="chart-row chart-row-4">
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>各班级及格率</span>
        </template>
        <v-chart class="chart" :option="chartClassPassRateOption" autoresize />
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>各课程平均分</span>
        </template>
        <v-chart class="chart" :option="chartCourseAvgOption" autoresize />
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>班级学生分布</span>
        </template>
        <v-chart class="chart" :option="chartClassStudentsOption" autoresize />
      </el-card>
      <el-card class="chart-card" shadow="hover">
        <template #header>
          <span>各专业优秀率趋势</span>
        </template>
        <v-chart class="chart" :option="chartExcellentTrendOption" autoresize />
      </el-card>
    </div>
  </div>
</template>

<script setup>
/**
 * 仪表盘首页组件
 * 学生成绩分析系统 - 单屏展示概览数据与图表
 */
import { ref, computed, onMounted } from 'vue'
import { getDashboardOverview } from '@/api/dashboard'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
} from 'echarts/components'
import { User, Document, School, TrendCharts } from '@element-plus/icons-vue'

// 注册 ECharts 组件
use([
  CanvasRenderer,
  BarChart,
  LineChart,
  PieChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
])

// 图表配色（蓝、绿、红、黄、灰、深蓝）
const CHART_COLORS = ['#1a73e8', '#34a853', '#ea4335', '#fbbc04', '#5f6368', '#185abc']

// 原始数据
const cards = ref({})
const chartMajorAvg = ref({ categories: [], values: [] })
const chartSemesterTrend = ref({ categories: [], values: [] })
const chartScoreDist = ref([])
const chartClassPassRate = ref({ categories: [], values: [] })
const chartCourseAvg = ref({ categories: [], values: [] })
const chartClassStudents = ref([])
const chartExcellentTrend = ref({ semesters: [], series: [] })

/** 格式化平均分显示 */
function formatAvg(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

/** 各专业平均分对比 - 柱状图 */
const chartMajorAvgOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
  xAxis: { type: 'category', data: chartMajorAvg.value.categories || [], axisLabel: { rotate: 30 } },
  yAxis: { type: 'value', name: '平均分' },
  series: [{ type: 'bar', data: chartMajorAvg.value.values || [], barWidth: '50%' }],
}))

/** 各学期平均分趋势 - 折线图 */
const chartSemesterTrendOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
  xAxis: { type: 'category', data: chartSemesterTrend.value.categories || [] },
  yAxis: { type: 'value', name: '平均分' },
  series: [{ type: 'line', data: chartSemesterTrend.value.values || [], smooth: true, symbol: 'circle', symbolSize: 6 }],
}))

/** 全校分数段分布 - 饼图 */
const chartScoreDistOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'item' },
  legend: { orient: 'vertical', right: 10, top: 'center' },
  series: [{
    type: 'pie',
    radius: ['40%', '65%'],
    center: ['40%', '50%'],
    data: chartScoreDist.value,
    label: { show: true, formatter: '{b}: {d}%' },
  }],
}))

/** 各班级及格率 - 柱状图 */
const chartClassPassRateOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
  xAxis: { type: 'category', data: chartClassPassRate.value.categories || [], axisLabel: { rotate: 30 } },
  yAxis: { type: 'value', name: '及格率(%)', max: 100 },
  series: [{ type: 'bar', data: chartClassPassRate.value.values || [], barWidth: '50%' }],
}))

/** 各课程平均分 - 横向柱状图 */
const chartCourseAvgOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '20%', bottom: '3%', top: '10%', containLabel: true },
  xAxis: { type: 'value', name: '平均分' },
  yAxis: { type: 'category', data: (chartCourseAvg.value.categories || []).slice().reverse() },
  series: [{ type: 'bar', data: (chartCourseAvg.value.values || []).slice().reverse(), barWidth: '50%' }],
}))

/** 班级学生分布 - 饼图 */
const chartClassStudentsOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'item' },
  legend: { orient: 'vertical', right: 10, top: 'center' },
  series: [{
    type: 'pie',
    radius: ['40%', '65%'],
    center: ['40%', '50%'],
    data: chartClassStudents.value,
    label: { show: true, formatter: '{b}: {d}%' },
  }],
}))

/** 各专业优秀率趋势 - 多折线图 */
const chartExcellentTrendOption = computed(() => {
  const { semesters = [], series: s = [] } = chartExcellentTrend.value
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'axis' },
    legend: { data: s.map((x) => x.name), bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: semesters },
    yAxis: { type: 'value', name: '优秀率(%)', max: 100 },
    series: s.map((item) => ({
      type: 'line',
      name: item.name,
      data: item.data || [],
      smooth: true,
      symbol: 'circle',
      symbolSize: 5,
    })),
  }
})

/** 加载仪表盘数据 */
async function loadData() {
  try {
    const res = await getDashboardOverview()
    const data = res?.data ?? res
    cards.value = data.cards ?? {}
    chartMajorAvg.value = data.chartMajorAvg ?? { categories: [], values: [] }
    chartSemesterTrend.value = data.chartSemesterTrend ?? { categories: [], values: [] }
    chartScoreDist.value = data.chartScoreDist ?? []
    chartClassPassRate.value = data.chartClassPassRate ?? { categories: [], values: [] }
    chartCourseAvg.value = data.chartCourseAvg ?? { categories: [], values: [] }
    chartClassStudents.value = data.chartClassStudents ?? []
    chartExcellentTrend.value = data.chartExcellentTrend ?? { semesters: [], series: [] }
  } catch (e) {
    console.error('加载仪表盘数据失败', e)
  }
}

onMounted(loadData)
</script>

<style scoped>
.dashboard {
  /* 单屏高度：减去布局头部(56px)、内容区上下padding(40px) */
  height: calc(100vh - 56px - 40px);
  min-height: 560px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: #f0f2f5;
  padding: 16px;
  overflow: hidden;
}

/* 统计卡片行 */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  flex-shrink: 0;
}

.stat-card {
  height: 72px;
  padding: 0 !important;
}

.stat-card :deep(.el-card__body) {
  padding: 12px 16px;
  height: 100%;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 12px;
  height: 100%;
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

.stat-label {
  font-size: 13px;
  color: var(--text-regular);
}

/* 图表行 - 通用 */
.chart-row {
  display: grid;
  gap: 12px;
  flex: 1;
  min-height: 0;
}

.chart-row-3 {
  grid-template-columns: repeat(3, 1fr);
}

.chart-row-4 {
  grid-template-columns: repeat(4, 1fr);
}

.chart-card {
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.chart-card :deep(.el-card__header) {
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
}

.chart-card :deep(.el-card__body) {
  flex: 1;
  padding: 8px;
  min-height: 0;
  overflow: hidden;
}

.chart {
  width: 100%;
  height: 100%;
}
</style>
