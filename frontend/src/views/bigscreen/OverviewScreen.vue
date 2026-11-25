<template>
  <div class="bigscreen-overview">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-mask">
      <div class="loading-spinner"></div>
      <span>数据加载中...</span>
    </div>

    <!-- 标题栏 -->
    <header class="screen-header">
      <div class="header-line left"></div>
      <h1 class="header-title">学生成绩总览大屏</h1>
      <div class="header-time">{{ currentTime }}</div>
      <div class="header-line right"></div>
    </header>

    <!-- 主内容区：三列布局 -->
    <main class="screen-main">
      <!-- 左列 -->
      <section class="column left">
        <!-- 核心指标卡片 -->
        <div class="panel indicator-panel">
          <div class="panel-title">核心指标</div>
          <div class="indicator-grid">
            <div class="indicator-card">
              <span class="indicator-value">{{ animatedStudentCount }}</span>
              <span class="indicator-label">学生总数</span>
            </div>
            <div class="indicator-card">
              <span class="indicator-value">{{ animatedScoreCount }}</span>
              <span class="indicator-label">成绩记录</span>
            </div>
            <div class="indicator-card">
              <span class="indicator-value">{{ formatAvg(indicators.overallAvg) }}</span>
              <span class="indicator-label">全校平均分</span>
            </div>
            <div class="indicator-card">
              <span class="indicator-value">{{ formatPercent(indicators.passRate) }}</span>
              <span class="indicator-label">及格率</span>
            </div>
            <div class="indicator-card">
              <span class="indicator-value">{{ formatPercent(indicators.excellentRate) }}</span>
              <span class="indicator-label">优秀率</span>
            </div>
          </div>
        </div>
        <!-- 各课程平均分柱状图 -->
        <div class="panel chart-panel">
          <div class="panel-title">各课程平均分</div>
          <v-chart class="chart" :option="courseAvgOption" autoresize />
        </div>
      </section>

      <!-- 中列 -->
      <section class="column center">
        <!-- 分数段分布饼图 -->
        <div class="panel chart-panel">
          <div class="panel-title">分数段分布</div>
          <v-chart class="chart" :option="scoreSegmentsOption" autoresize />
        </div>
        <!-- TOP10学生滚动表格 -->
        <div class="panel table-panel">
          <div class="panel-title">TOP10 学生</div>
          <div class="scroll-table-wrap">
            <table class="scroll-table">
              <thead>
                <tr>
                  <th>学号</th>
                  <th>姓名</th>
                  <th>班级</th>
                  <th>平均分</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, i) in topStudents" :key="i">
                  <td>{{ row.studentNo }}</td>
                  <td>{{ row.name }}</td>
                  <td>{{ row.className }}</td>
                  <td>{{ row.avgScore }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- 右列 -->
      <section class="column right">
        <!-- 各学期平均分趋势折线图 -->
        <div class="panel chart-panel">
          <div class="panel-title">各学期平均分趋势</div>
          <v-chart class="chart" :option="semesterTrendOption" autoresize />
        </div>
        <!-- 各专业平均分柱状图 -->
        <div class="panel chart-panel">
          <div class="panel-title">各专业平均分</div>
          <v-chart class="chart" :option="majorAvgOption" autoresize />
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
/**
 * 大屏1 - 成绩总览大屏
 * 展示全校核心指标、分数段分布、各科/各专业平均分、TOP10学生等
 */
import { ref, computed, onMounted } from 'vue'
import { getScreenOverview } from '@/api/bigscreen'
import { formatTime } from '@/utils/time'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart, PieChart, GaugeChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components'

use([CanvasRenderer, BarChart, LineChart, PieChart, GaugeChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent])

// 配色方案（蓝、绿、红、黄、青、浅蓝）
const CHART_COLORS = ['#1a73e8', '#34a853', '#ea4335', '#fbbc04', '#00bcd4', '#4fc3f7']

// 加载状态
const loading = ref(true)

// 当前时间（定时刷新）
const currentTime = ref('')
function updateTime() {
  currentTime.value = formatTime(new Date(), 'YYYY-MM-DD HH:mm:ss')
}

// 核心指标数据（后端返回 indicators）
const indicators = ref({
  studentCount: 0,
  scoreCount: 0,
  overallAvg: 0,
  passRate: 0,
  excellentRate: 0,
})

// 动画数字显示
const animatedStudentCount = ref(0)
const animatedScoreCount = ref(0)

// 图表数据
const courseAvg = ref({ courses: [], values: [] })
const scoreSegments = ref({ labels: [], values: [] })
const semesterTrend = ref({ semesters: [], avgScores: [], counts: [] })
const majorAvg = ref({ majors: [], values: [] })
const topStudents = ref([])

/** 格式化平均分 */
function formatAvg(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

/** 格式化百分比 */
function formatPercent(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1) + '%'
}

/** 数字动画 */
function animateNumber(refVal, target, duration = 800) {
  const start = refVal.value
  const diff = target - start
  const startTime = performance.now()
  function step(now) {
    const elapsed = now - startTime
    const progress = Math.min(elapsed / duration, 1)
    refVal.value = Math.round(start + diff * progress)
    if (progress < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

// 各课程平均分柱状图配置
const courseAvgOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: courseAvg.value.courses || [],
    axisLabel: { color: '#4fc3f7', rotate: 30 },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '平均分',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{ type: 'bar', data: courseAvg.value.values || [], barWidth: '50%' }],
}))

// 分数段分布饼图配置
const scoreSegmentsOption = computed(() => {
  const { labels = [], values = [] } = scoreSegments.value
  const data = labels.map((name, i) => ({ name, value: values[i] || 0 }))
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'horizontal', bottom: 5, textStyle: { color: '#4fc3f7' } },
    series: [{
      type: 'pie',
      radius: ['40%', '65%'],
      center: ['50%', '45%'],
      data,
      label: { color: '#fff', formatter: '{b}: {d}%' },
    }],
  }
})

// 各学期平均分趋势折线图配置
const semesterTrendOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: semesterTrend.value.semesters || [],
    axisLabel: { color: '#4fc3f7' },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '平均分',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{
    type: 'line',
    data: semesterTrend.value.avgScores || [],
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
  }],
}))

// 各专业平均分柱状图配置
const majorAvgOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: majorAvg.value.majors || [],
    axisLabel: { color: '#4fc3f7', rotate: 30 },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '平均分',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{ type: 'bar', data: majorAvg.value.values || [], barWidth: '50%' }],
}))

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getScreenOverview()
    const data = res?.data ?? res
    indicators.value = data.indicators ?? {}
    courseAvg.value = data.courseAvg ?? { courses: [], values: [] }
    scoreSegments.value = data.scoreSegments ?? { labels: [], values: [] }
    semesterTrend.value = data.semesterTrend ?? { semesters: [], avgScores: [], counts: [] }
    majorAvg.value = data.majorAvg ?? { majors: [], values: [] }
    topStudents.value = data.topStudents ?? []
    // 动画更新数字
    animateNumber(animatedStudentCount, indicators.value.studentCount ?? 0)
    animateNumber(animatedScoreCount, indicators.value.scoreCount ?? 0)
  } catch (e) {
    console.error('加载成绩总览数据失败', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  updateTime()
  setInterval(updateTime, 1000)
  loadData()
})
</script>

<style scoped>
.bigscreen-overview {
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background: linear-gradient(180deg, #0a1628 0%, #132845 100%);
  position: relative;
}

.loading-mask {
  position: absolute;
  inset: 0;
  background: rgba(10, 22, 40, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  color: #4fc3f7;
  z-index: 100;
}

.loading-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid rgba(26, 115, 232, 0.3);
  border-top-color: #1a73e8;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 标题栏 */
.screen-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  padding: 16px 24px;
  position: relative;
}

.header-line {
  flex: 1;
  max-width: 200px;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(26, 115, 232, 0.6));
}

.header-line.right {
  background: linear-gradient(90deg, rgba(26, 115, 232, 0.6), transparent);
}

.header-title {
  font-size: 28px;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 0 20px rgba(26, 115, 232, 0.5);
}

.header-time {
  position: absolute;
  right: 32px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 16px;
  color: #4fc3f7;
}

/* 主内容区 */
.screen-main {
  display: grid;
  grid-template-columns: 1fr 1.2fr 1fr;
  gap: 16px;
  padding: 0 16px 16px;
  height: calc(100vh - 80px);
  min-height: 0;
}

.column {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 0;
}

/* 面板通用样式 */
.panel {
  background: rgba(19, 40, 69, 0.6);
  border: 1px solid rgba(26, 115, 232, 0.3);
  border-radius: 8px;
  padding: 12px;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.panel-title {
  font-size: 14px;
  font-weight: 600;
  color: #4fc3f7;
  margin-bottom: 8px;
  flex-shrink: 0;
}

/* 核心指标卡片 */
.indicator-panel {
  flex-shrink: 0;
}

.indicator-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}

.indicator-card {
  background: rgba(26, 115, 232, 0.15);
  border: 1px solid rgba(26, 115, 232, 0.3);
  border-radius: 6px;
  padding: 12px;
  text-align: center;
}

.indicator-value {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: #fff;
}

.indicator-label {
  font-size: 12px;
  color: #4fc3f7;
}

/* 图表面板 */
.chart-panel {
  flex: 1;
  min-height: 180px;
}

.chart {
  width: 100%;
  flex: 1;
  min-height: 160px;
}

/* 滚动表格 */
.table-panel {
  flex: 1;
  min-height: 200px;
}

.scroll-table-wrap {
  flex: 1;
  overflow: auto;
  min-height: 0;
}

.scroll-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.scroll-table th,
.scroll-table td {
  padding: 8px 12px;
  text-align: left;
  border-bottom: 1px solid rgba(26, 115, 232, 0.2);
}

.scroll-table th {
  color: #4fc3f7;
  font-weight: 600;
}

.scroll-table td {
  color: #fff;
}

.scroll-table tbody tr:hover {
  background: rgba(26, 115, 232, 0.15);
}
</style>
