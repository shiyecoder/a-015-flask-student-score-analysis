<!--
  个人成绩分析
  学生成绩分析系统 - 按学号搜索，展示学生信息卡、各课程成绩趋势折线图、学科优劣势雷达图
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="page-card">
    <!-- 学号搜索 -->
    <div class="search-bar">
      <el-input
        v-model="studentNo"
        placeholder="请输入学号"
        clearable
        style="width: 200px"
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" :loading="searchLoading" @click="handleSearch">查询</el-button>
    </div>

    <!-- 未搜索时提示 -->
    <div v-if="!hasSearched" class="empty-tip">请输入学号并点击查询，查看个人成绩分析</div>

    <!-- 已搜索：展示学生信息、趋势图、雷达图 -->
    <template v-else>
      <!-- 学生信息卡 -->
      <el-card v-if="studentInfo" class="info-card" shadow="hover">
        <template #header><span>学生信息</span></template>
        <div class="info-grid">
          <div class="info-item"><span class="label">学号：</span>{{ studentInfo.studentNo ?? '-' }}</div>
          <div class="info-item"><span class="label">姓名：</span>{{ studentInfo.name ?? '-' }}</div>
          <div class="info-item"><span class="label">班级：</span>{{ studentInfo.className ?? '-' }}</div>
          <div class="info-item"><span class="label">专业：</span>{{ studentInfo.major ?? '-' }}</div>
        </div>
      </el-card>

      <!-- 各课程成绩趋势 - 多折线图 -->
      <el-card class="chart-card" shadow="hover">
        <template #header><span>各课程成绩趋势</span></template>
        <v-chart class="chart" :option="trendChartOption" autoresize />
      </el-card>

      <!-- 学科优劣势雷达图 -->
      <el-card class="chart-card" shadow="hover">
        <template #header><span>学科优劣势（学生 vs 班级平均）</span></template>
        <v-chart class="chart" :option="radarChartOption" autoresize />
      </el-card>
    </template>
  </div>
</template>

<script setup>
/**
 * 个人成绩分析
 * 输入学号搜索；展示：学生信息卡、各课程成绩趋势折线图、学科优劣势雷达图
 * 趋势 API: { studentInfo, semesters, series: [{ name, data }] }
 * 雷达 API: { studentInfo, indicators, studentValues, classValues }
 */
import { ref, computed } from 'vue'
import { getStudentTrend, getStudentRadar } from '@/api/analysis'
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

// 主色及辅助色
const CHART_COLORS = ['#1a73e8', '#34a853', '#ea4335', '#fbbc04', '#5f6368', '#185abc']

const studentNo = ref('')
const hasSearched = ref(false)
const searchLoading = ref(false)

// 趋势数据
const studentInfo = ref(null)
const trendData = ref({ semesters: [], series: [] })

// 雷达数据
const radarData = ref({
  indicators: [],
  studentValues: [],
  classValues: [],
})

/** 趋势折线图配置 */
const trendChartOption = computed(() => {
  const { semesters = [], series: s = [] } = trendData.value
  return {
    color: CHART_COLORS,
    tooltip: { trigger: 'axis' },
    legend: { data: s.map((x) => x.name), bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: semesters },
    yAxis: { type: 'value', name: '成绩', max: 100 },
    series: s.map((item) => ({
      type: 'line',
      name: item.name,
      data: item.data || [],
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
    })),
  }
})

/** 雷达图配置 */
const radarChartOption = computed(() => {
  const { indicators = [], studentValues = [], classValues = [] } = radarData.value
  const indicator = indicators.map((name) => ({
    name,
    max: 100,
  }))
  return {
    color: [CHART_COLORS[0], '#34a853'],
    tooltip: { trigger: 'item' },
    legend: { data: ['本人成绩', '班级平均'], bottom: 0 },
    radar: {
      indicator,
      center: ['50%', '45%'],
      radius: '60%',
    },
    series: [
      {
        type: 'radar',
        data: [
          { name: '本人成绩', value: studentValues, itemStyle: { color: CHART_COLORS[0] } },
          { name: '班级平均', value: classValues, itemStyle: { color: '#34a853' } },
        ],
      },
    ],
  }
})

/** 搜索 */
async function handleSearch() {
  const no = (studentNo.value || '').trim()
  if (!no) return
  hasSearched.value = true
  searchLoading.value = true
  studentInfo.value = null
  trendData.value = { semesters: [], series: [] }
  radarData.value = { indicators: [], studentValues: [], classValues: [] }

  try {
    const [trendRes, radarRes] = await Promise.all([
      getStudentTrend(no),
      getStudentRadar(no, {}),
    ])
    const trend = trendRes?.data ?? trendRes ?? {}
    const radar = radarRes?.data ?? radarRes ?? {}

    studentInfo.value = trend.studentInfo ?? radar.studentInfo ?? {}
    trendData.value = {
      semesters: trend.semesters ?? [],
      series: trend.series ?? [],
    }
    radarData.value = {
      indicators: radar.indicators ?? [],
      studentValues: radar.studentValues ?? [],
      classValues: radar.classValues ?? [],
    }
  } catch (e) {
    studentInfo.value = null
    trendData.value = { semesters: [], series: [] }
    radarData.value = { indicators: [], studentValues: [], classValues: [] }
  } finally {
    searchLoading.value = false
  }
}
</script>

<style scoped>
.empty-tip {
  padding: 60px 20px;
  text-align: center;
  color: var(--text-regular);
  font-size: 14px;
}

.info-card {
  margin-bottom: 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px 24px;
}

.info-item {
  font-size: 14px;
}

.info-item .label {
  color: var(--text-regular);
  margin-right: 4px;
}

.chart-card {
  margin-bottom: 20px;
}

.chart {
  width: 100%;
  height: 320px;
}
</style>
