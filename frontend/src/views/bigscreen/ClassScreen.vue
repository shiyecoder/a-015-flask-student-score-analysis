<template>
  <div class="bigscreen-class">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-mask">
      <div class="loading-spinner"></div>
      <span>数据加载中...</span>
    </div>

    <!-- 标题栏 -->
    <header class="screen-header">
      <div class="header-line left"></div>
      <h1 class="header-title">班级成绩对比大屏</h1>
      <div class="header-line right"></div>
    </header>

    <!-- 主内容区 -->
    <main class="screen-main">
      <!-- 顶部：班级统计卡片行 -->
      <section class="stats-row">
        <div
          v-for="(cls, i) in classStats"
          :key="i"
          class="class-stat-card"
        >
          <div class="stat-card-title">{{ cls.className }}</div>
          <div class="stat-card-meta">{{ cls.major }} · {{ cls.studentCount }}人</div>
          <div class="stat-card-grid">
            <div class="stat-item">
              <span class="stat-val">{{ formatNum(cls.avgScore) }}</span>
              <span class="stat-tag">平均分</span>
            </div>
            <div class="stat-item">
              <span class="stat-val">{{ cls.maxScore }}</span>
              <span class="stat-tag">最高分</span>
            </div>
            <div class="stat-item">
              <span class="stat-val">{{ cls.minScore }}</span>
              <span class="stat-tag">最低分</span>
            </div>
            <div class="stat-item">
              <span class="stat-val">{{ formatNum(cls.passRate) }}%</span>
              <span class="stat-tag">及格率</span>
            </div>
            <div class="stat-item">
              <span class="stat-val">{{ formatNum(cls.excellentRate) }}%</span>
              <span class="stat-tag">优秀率</span>
            </div>
          </div>
        </div>
      </section>

      <!-- 底部：图表区 -->
      <section class="charts-row">
        <!-- 左：各班级各学期平均分趋势 multi-line -->
        <div class="panel chart-panel">
          <div class="panel-title">各班级各学期平均分趋势</div>
          <v-chart class="chart" :option="semesterTrendOption" autoresize />
        </div>
        <!-- 右：各班级各课程对比 grouped bar -->
        <div class="panel chart-panel">
          <div class="panel-title">各班级各课程对比</div>
          <v-chart class="chart" :option="courseCompareOption" autoresize />
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
/**
 * 大屏2 - 班级成绩对比大屏
 * 展示各班级统计卡片、各班级各学期趋势、各班级各课程对比
 */
import { ref, computed, onMounted } from 'vue'
import { getScreenClassCompare } from '@/api/bigscreen'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart, PieChart, GaugeChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components'

use([CanvasRenderer, BarChart, LineChart, PieChart, GaugeChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent])

// 配色方案
const CHART_COLORS = ['#1a73e8', '#34a853', '#ea4335', '#fbbc04', '#00bcd4', '#4fc3f7']

// 加载状态
const loading = ref(true)

// 班级统计（data.classStats）
const classStats = ref([])

// 各班级各学期趋势（data.semesterTrend: { semesters, series: [{ name, data }] }）
const semesterTrend = ref({ semesters: [], series: [] })

// 各班级各课程对比（data.courseCompare: { courses, series: [{ name, data }] }）
const courseCompare = ref({ courses: [], series: [] })

/** 格式化数字 */
function formatNum(val) {
  if (val == null || val === undefined) return '-'
  const n = Number(val)
  return Number.isNaN(n) ? '-' : n.toFixed(1)
}

// 各班级各学期平均分趋势 - 多折线图
const semesterTrendOption = computed(() => {
  const { semesters = [], series: s = [] } = semesterTrend.value
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'axis' },
    legend: {
      data: s.map((x) => x.name),
      bottom: 0,
      textStyle: { color: '#4fc3f7' },
    },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '8%', containLabel: true },
    xAxis: {
      type: 'category',
      data: semesters,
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

// 各班级各课程对比 - 分组柱状图
const courseCompareOption = computed(() => {
  const { courses = [], series: s = [] } = courseCompare.value
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'axis' },
    legend: {
      data: s.map((x) => x.name),
      bottom: 0,
      textStyle: { color: '#4fc3f7' },
    },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '8%', containLabel: true },
    xAxis: {
      type: 'category',
      data: courses,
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
    series: s.map((item) => ({
      type: 'bar',
      name: item.name,
      data: item.data || [],
      barWidth: '60%',
    })),
  }
})

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getScreenClassCompare()
    const data = res?.data ?? res
    classStats.value = data.classStats ?? []
    semesterTrend.value = data.semesterTrend ?? { semesters: [], series: [] }
    courseCompare.value = data.coursCompare ?? data.courseCompare ?? { courses: [], series: [] }
  } catch (e) {
    console.error('加载班级对比数据失败', e)
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.bigscreen-class {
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

/* 主内容区 */
.screen-main {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0 16px 16px;
  height: calc(100vh - 80px);
  min-height: 0;
}

/* 班级统计卡片行 */
.stats-row {
  display: flex;
  gap: 12px;
  flex-shrink: 0;
  overflow-x: auto;
  padding-bottom: 8px;
}

.class-stat-card {
  flex: 0 0 220px;
  background: rgba(19, 40, 69, 0.6);
  border: 1px solid rgba(26, 115, 232, 0.3);
  border-radius: 8px;
  padding: 12px;
}

.stat-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  margin-bottom: 4px;
}

.stat-card-meta {
  font-size: 12px;
  color: #4fc3f7;
  margin-bottom: 8px;
}

.stat-card-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
}

.stat-item {
  text-align: center;
  background: rgba(26, 115, 232, 0.15);
  border-radius: 4px;
  padding: 6px 4px;
}

.stat-val {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.stat-tag {
  font-size: 10px;
  color: #4fc3f7;
}

/* 图表行 */
.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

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

.chart-panel {
  flex: 1;
  min-height: 200px;
}

.chart {
  width: 100%;
  flex: 1;
  min-height: 180px;
}
</style>
