<!--
  大屏入口页面
  学生成绩分析系统 - 根据当前路由展示对应大屏卡片，点击在新窗口打开
  主色 #1a73e8，无紫色/橙色
-->
<template>
  <div class="bigscreen-entry">
    <el-card class="entry-card" shadow="hover">
      <div class="card-content">
        <div class="card-icon">
          <el-icon :size="48" color="#1a73e8">
            <component :is="currentScreen.icon" />
          </el-icon>
        </div>
        <h3 class="card-title">{{ currentScreen.title }}</h3>
        <p class="card-desc">{{ currentScreen.description }}</p>
        <el-button type="primary" size="large" @click="handleOpenScreen">
          打开大屏
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
/**
 * 大屏入口页逻辑
 * 根据当前路由 path 映射到对应大屏页面
 * 点击按钮使用 window.open 在新窗口打开
 */
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { DataAnalysis, TrendCharts, Warning } from '@element-plus/icons-vue'

// 路由到大屏的映射
const ROUTE_MAP = {
  '/bigscreen/overview': {
    targetPath: '/screen/overview',
    title: '成绩总览大屏',
    description: '展示全校成绩整体概况，包括各专业平均分、学期趋势、分数段分布、及格率等核心指标的可视化大屏。',
    icon: DataAnalysis,
  },
  '/bigscreen/class': {
    targetPath: '/screen/class',
    title: '班级对比大屏',
    description: '展示各班级成绩对比分析，包括班级平均分、及格率、优秀率等维度的横向对比，便于发现班级差异。',
    icon: TrendCharts,
  },
  '/bigscreen/warning': {
    targetPath: '/screen/warning',
    title: '预警分析大屏',
    description: '展示成绩下滑、持续低迷等预警数据的可视化大屏，帮助快速定位需要关注的学生群体。',
    icon: Warning,
  },
}

const route = useRoute()

// 当前路由对应的大屏配置，默认使用总览
const currentScreen = computed(() => {
  const path = route.path
  return ROUTE_MAP[path] || ROUTE_MAP['/bigscreen/overview']
})

/** 在新窗口打开大屏 */
function handleOpenScreen() {
  const base = window.location.origin
  const url = `${base}${currentScreen.value.targetPath}`
  window.open(url, '_blank', 'noopener,noreferrer')
}
</script>

<style scoped>
.bigscreen-entry {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.entry-card {
  width: 100%;
  max-width: 480px;
  border-radius: 12px;
  overflow: hidden;
}

.entry-card :deep(.el-card__body) {
  padding: 40px 32px;
}

.card-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 20px;
}

.card-icon {
  width: 88px;
  height: 88px;
  border-radius: 16px;
  background: #e8f0fe;
  display: flex;
  align-items: center;
  justify-content: center;
}

.card-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.card-desc {
  font-size: 14px;
  color: var(--text-regular);
  line-height: 1.6;
  margin: 0;
}

.card-content .el-button {
  margin-top: 8px;
}
</style>
