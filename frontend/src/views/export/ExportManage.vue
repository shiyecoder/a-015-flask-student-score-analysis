<!--
  导出管理页面
  学生成绩分析系统 - 成绩Excel、分析报告Excel、分析报告PDF导出
  主色 #1a73e8，专业卡片布局
-->
<template>
  <div class="export-page">
    <div class="export-cards">
      <!-- 卡片1：导出成绩数据(Excel) -->
      <el-card class="export-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#1a73e8"><Document /></el-icon>
            <span>导出成绩数据(Excel)</span>
          </div>
        </template>
        <div class="card-body">
          <el-form label-position="top">
            <el-form-item label="学期">
              <el-select
                v-model="form1.semester"
                placeholder="请选择学期"
                style="width: 100%"
              >
                <el-option
                  v-for="item in semesterOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="班级">
              <el-select
                v-model="form1.className"
                placeholder="请选择班级（可选）"
                clearable
                style="width: 100%"
              >
                <el-option
                  v-for="item in classOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="专业">
              <el-select
                v-model="form1.major"
                placeholder="请选择专业（可选）"
                clearable
                style="width: 100%"
              >
                <el-option
                  v-for="item in majorOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
            <el-button
              type="primary"
              :loading="loading1"
              style="width: 100%"
              @click="handleExportExcel"
            >
              下载 Excel
            </el-button>
          </el-form>
        </div>
      </el-card>

      <!-- 卡片2：导出分析报告(Excel) -->
      <el-card class="export-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#1a73e8"><TrendCharts /></el-icon>
            <span>导出分析报告(Excel)</span>
          </div>
        </template>
        <div class="card-body">
          <el-form label-position="top">
            <el-form-item label="学期">
              <el-select
                v-model="form2.semester"
                placeholder="请选择学期"
                style="width: 100%"
              >
                <el-option
                  v-for="item in semesterOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
            <el-button
              type="primary"
              :loading="loading2"
              style="width: 100%"
              @click="handleExportAnalysisExcel"
            >
              下载分析报告 Excel
            </el-button>
          </el-form>
        </div>
      </el-card>

      <!-- 卡片3：导出分析报告(PDF) -->
      <el-card class="export-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#1a73e8"><DocumentCopy /></el-icon>
            <span>导出分析报告(PDF)</span>
          </div>
        </template>
        <div class="card-body">
          <el-form label-position="top">
            <el-form-item label="学期">
              <el-select
                v-model="form3.semester"
                placeholder="请选择学期"
                style="width: 100%"
              >
                <el-option
                  v-for="item in semesterOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
            <el-button
              type="primary"
              :loading="loading3"
              style="width: 100%"
              @click="handleExportPdf"
            >
              下载分析报告 PDF
            </el-button>
          </el-form>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
/**
 * 导出管理页逻辑
 * 三种导出：成绩Excel、分析报告Excel、分析报告PDF
 * 使用 blob 响应，创建临时 URL 触发下载
 */
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, TrendCharts, DocumentCopy } from '@element-plus/icons-vue'
import { exportExcel, exportAnalysisExcel, exportPdf } from '@/api/export'
import { getSemesters } from '@/api/score'
import { getClasses, getMajors } from '@/api/student'

// 加载状态
const loading1 = ref(false)
const loading2 = ref(false)
const loading3 = ref(false)

// 下拉选项
const semesterOptions = ref([])
const classOptions = ref([])
const majorOptions = ref([])

// 表单数据
const form1 = reactive({
  semester: '',
  className: '',
  major: '',
})
const form2 = reactive({ semester: '' })
const form3 = reactive({ semester: '' })

/** 根据 blob 响应触发下载 */
function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

/** 导出成绩 Excel */
async function handleExportExcel() {
  if (!form1.semester) {
    ElMessage.warning('请选择学期')
    return
  }
  loading1.value = true
  try {
    const res = await exportExcel({
      semester: form1.semester,
      className: form1.className || undefined,
      major: form1.major || undefined,
    })
    const blob = res.data
    downloadBlob(blob, `成绩数据_${form1.semester}.xlsx`)
    ElMessage.success('导出成功')
  } catch (_) {
    // 错误已在 request 拦截器中提示
  } finally {
    loading1.value = false
  }
}

/** 导出分析报告 Excel */
async function handleExportAnalysisExcel() {
  if (!form2.semester) {
    ElMessage.warning('请选择学期')
    return
  }
  loading2.value = true
  try {
    const res = await exportAnalysisExcel({ semester: form2.semester })
    const blob = res.data
    downloadBlob(blob, `分析报告_${form2.semester}.xlsx`)
    ElMessage.success('导出成功')
  } catch (_) {
    // 错误已在 request 拦截器中提示
  } finally {
    loading2.value = false
  }
}

/** 导出分析报告 PDF */
async function handleExportPdf() {
  if (!form3.semester) {
    ElMessage.warning('请选择学期')
    return
  }
  loading3.value = true
  try {
    const res = await exportPdf({ semester: form3.semester })
    const blob = res.data
    downloadBlob(blob, `分析报告_${form3.semester}.pdf`)
    ElMessage.success('导出成功')
  } catch (_) {
    // 错误已在 request 拦截器中提示
  } finally {
    loading3.value = false
  }
}

/** 获取学期、班级、专业选项 */
async function fetchOptions() {
  try {
    const [semRes, classRes, majorRes] = await Promise.all([
      getSemesters(),
      getClasses(),
      getMajors(),
    ])
    semesterOptions.value = semRes.data || []
    classOptions.value = classRes.data || []
    majorOptions.value = majorRes.data || []
  } catch (_) {
    semesterOptions.value = []
    classOptions.value = []
    majorOptions.value = []
  }
}

onMounted(fetchOptions)
</script>

<style scoped>
.export-page {
  padding: 0;
}

.export-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 24px;
}

.export-card {
  border-radius: 8px;
  overflow: hidden;
}

.export-card :deep(.el-card__header) {
  padding: 16px 20px;
  background: linear-gradient(135deg, #e8f0fe 0%, #f0f7ff 100%);
  border-bottom: 1px solid var(--border-light);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.card-body {
  padding: 20px;
}

.card-body .el-form-item {
  margin-bottom: 16px;
}

.card-body .el-form-item:last-of-type {
  margin-bottom: 0;
}

.card-body .el-button {
  margin-top: 8px;
}
</style>
