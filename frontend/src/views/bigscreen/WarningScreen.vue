<template>
  <div class="bigscreen-warning">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-mask">
      <div class="loading-spinner"></div>
      <span>数据加载中...</span>
    </div>

    <!-- 标题栏 -->
    <header class="screen-header">
      <div class="header-line left"></div>
      <h1 class="header-title">成绩预警分析大屏</h1>
      <div class="header-line right"></div>
    </header>

    <!-- 主内容区 -->
    <main class="screen-main">
      <!-- 顶部：指标行 -->
      <section class="indicator-row">
        <div class="indicator-card total">
          <span class="indicator-value">{{ totalWarningCount }}</span>
          <span class="indicator-label">预警总数</span>
        </div>
        <div class="indicator-card decline">
          <span class="indicator-value">{{ summary.declineCount ?? 0 }}</span>
          <span class="indicator-label">下滑预警数</span>
        </div>
        <div class="indicator-card low">
          <span class="indicator-value">{{ summary.lowCount ?? 0 }}</span>
          <span class="indicator-label">低迷预警数</span>
        </div>
        <div class="indicator-card students">
          <span class="indicator-value">{{ summary.totalStudents ?? 0 }}</span>
          <span class="indicator-label">总学生数</span>
        </div>
      </section>

      <!-- 2x3 图表网格 -->
      <section class="charts-grid">
        <!-- 各班级下滑预警数 -->
        <div class="panel chart-panel">
          <div class="panel-title">各班级下滑预警数</div>
          <v-chart class="chart" :option="declineByClassOption" autoresize />
        </div>
        <!-- 各专业下滑预警数 -->
        <div class="panel chart-panel">
          <div class="panel-title">各专业下滑预警数</div>
          <v-chart class="chart" :option="declineByMajorOption" autoresize />
        </div>
        <!-- 各班级低迷预警数 -->
        <div class="panel chart-panel">
          <div class="panel-title">各班级低迷预警数</div>
          <v-chart class="chart" :option="lowByClassOption" autoresize />
        </div>
        <!-- 各学期不及格人数趋势 -->
        <div class="panel chart-panel">
          <div class="panel-title">各学期不及格人数趋势</div>
          <v-chart class="chart" :option="failTrendOption" autoresize />
        </div>
        <!-- 下滑预警TOP10 滚动列表 -->
        <div class="panel list-panel">
          <div class="panel-title">下滑预警 TOP10</div>
          <div class="scroll-list-wrap">
            <div
              v-for="(item, i) in topDecline"
              :key="i"
              class="scroll-list-item"
            >
              <span class="rank">{{ i + 1 }}</span>
              <span class="name">{{ item.name }}</span>
              <span class="class">{{ item.className }}</span>
              <span class="val decline-val">下滑 {{ item.decline }} 分</span>
            </div>
          </div>
        </div>
        <!-- 低迷预警TOP10 滚动列表 -->
        <div class="panel list-panel">
          <div class="panel-title">低迷预警 TOP10</div>
          <div class="scroll-list-wrap">
            <div
              v-for="(item, i) in topLow"
              :key="i"
              class="scroll-list-item"
            >
              <span class="rank">{{ i + 1 }}</span>
              <span class="name">{{ item.name }}</span>
              <span class="class">{{ item.className }}</span>
              <span class="val low-val">均分 {{ item.avgScore }}</span>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
/**
 * 大屏3 - 成绩预警分析大屏
 * 展示预警总数、下滑/低迷预警分布、不及格趋势、TOP10 预警学生
 */
import { ref, computed, onMounted } from 'vue'
import { getScreenWarning } from '@/api/bigscreen'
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

// 汇总数据（data.summary: { declineCount, lowCount, totalStudents }）
const summary = ref({
  declineCount: 0,
  lowCount: 0,
  totalStudents: 0,
})

// 预警总数 = 下滑 + 低迷
const totalWarningCount = computed(() => {
  const d = summary.value.declineCount ?? 0
  const l = summary.value.lowCount ?? 0
  return d + l
})

// 图表数据
const declineByClass = ref({ classes: [], values: [] })
const declineByMajor = ref({ majors: [], values: [] })
const lowByClass = ref({ classes: [], values: [] })
const failTrend = ref({ semesters: [], values: [] })
const topDecline = ref([])
const topLow = ref([])

// 各班级下滑预警数柱状图
const declineByClassOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: declineByClass.value.classes || [],
    axisLabel: { color: '#4fc3f7', rotate: 30 },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '人数',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{ type: 'bar', data: declineByClass.value.values || [], barWidth: '50%' }],
}))

// 各专业下滑预警数柱状图
const declineByMajorOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: declineByMajor.value.majors || [],
    axisLabel: { color: '#4fc3f7', rotate: 30 },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '人数',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{ type: 'bar', data: declineByMajor.value.values || [], barWidth: '50%' }],
}))

// 各班级低迷预警数柱状图
const lowByClassOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: lowByClass.value.classes || [],
    axisLabel: { color: '#4fc3f7', rotate: 30 },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '人数',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{ type: 'bar', data: lowByClass.value.values || [], barWidth: '50%' }],
}))

// 各学期不及格人数趋势折线图
const failTrendOption = computed(() => ({
  color: CHART_COLORS,
  tooltip: { trigger: 'axis' },
  grid: { left: '3%', right: '4%', bottom: '3%', top: '8%', containLabel: true },
  xAxis: {
    type: 'category',
    data: failTrend.value.semesters || [],
    axisLabel: { color: '#4fc3f7' },
    axisLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.3)' } },
  },
  yAxis: {
    type: 'value',
    name: '不及格人数',
    nameTextStyle: { color: '#4fc3f7' },
    axisLabel: { color: '#4fc3f7' },
    axisLine: { show: false },
    splitLine: { lineStyle: { color: 'rgba(26, 115, 232, 0.2)' } },
  },
  series: [{
    type: 'line',
    data: failTrend.value.values || [],
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
  }],
}))

/** 加载数据 */
async function loadData() {
  loading.value = true
  try {
    const res = await getScreenWarning()
    const data = res?.data ?? res
    summary.value = data.summary ?? {}
    declineByClass.value = data.declineByClass ?? { classes: [], values: [] }
    declineByMajor.value = data.declineByMajor ?? { majors: [], values: [] }
    lowByClass.value = data.lowByClass ?? { classes: [], values: [] }
    failTrend.value = data.failTrend ?? { semesters: [], values: [] }
    topDecline.value = data.topDecline ?? []
    topLow.value = data.topLow ?? []
  } catch (e) {
    console.error('加载预警分析数据失败', e)
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.bigscreen-warning {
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

/* 顶部指标行 */
.indicator-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  flex-shrink: 0;
}

.indicator-card {
  background: rgba(19, 40, 69, 0.6);
  border: 1px solid rgba(26, 115, 232, 0.3);
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.indicator-card.total {
  border-color: rgba(234, 67, 53, 0.5);
  background: rgba(234, 67, 53, 0.15);
}

.indicator-card.decline {
  border-color: rgba(251, 188, 4, 0.5);
  background: rgba(251, 188, 4, 0.15);
}

.indicator-card.low {
  border-color: rgba(0, 188, 212, 0.5);
  background: rgba(0, 188, 212, 0.15);
}

.indicator-card.students {
  border-color: rgba(52, 168, 83, 0.5);
  background: rgba(52, 168, 83, 0.15);
}

.indicator-value {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: #fff;
}

.indicator-label {
  font-size: 14px;
  color: #4fc3f7;
}

/* 2x3 图表网格 */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(2, 1fr);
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
  min-height: 160px;
}

.chart {
  width: 100%;
  flex: 1;
  min-height: 140px;
}

/* 滚动列表 */
.list-panel {
  flex: 1;
  min-height: 160px;
}

.scroll-list-wrap {
  flex: 1;
  overflow: auto;
  min-height: 0;
}

.scroll-list-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 12px;
  border-bottom: 1px solid rgba(26, 115, 232, 0.2);
  font-size: 13px;
}

.scroll-list-item .rank {
  width: 24px;
  color: #4fc3f7;
  font-weight: 600;
}

.scroll-list-item .name {
  flex: 0 0 80px;
  color: #fff;
}

.scroll-list-item .class {
  flex: 1;
  color: #4fc3f7;
}

.scroll-list-item .val {
  font-weight: 600;
}

.decline-val {
  color: #fbbc04;
}

.low-val {
  color: #ea4335;
}
</style>
