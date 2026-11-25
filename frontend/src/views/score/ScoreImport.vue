<!--
  成绩导入页面
  学生成绩分析系统 - 通过Excel/CSV文件批量导入成绩
  采用深蓝主色 #1a73e8，el-upload 组件上传
-->
<template>
  <div class="page-card">
    <!-- 上传区域 -->
    <el-card class="upload-card" shadow="hover">
      <template #header>
        <span>成绩文件上传</span>
      </template>
      <el-upload
        ref="uploadRef"
        :action="uploadAction"
        :headers="uploadHeaders"
        :accept="acceptTypes"
        :limit="1"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :before-upload="beforeUpload"
        :on-exceed="handleExceed"
        :file-list="fileList"
        :auto-upload="true"
      >
        <template #trigger>
          <el-button type="primary" :icon="Upload">选择文件上传</el-button>
        </template>
        <el-button class="ml-12" :icon="Download" @click.stop="downloadTemplate">下载导入模板</el-button>
        <template #tip>
          <div class="el-upload__tip">
            支持 .xlsx、.xls、.csv 格式，单个文件不超过 10MB
          </div>
        </template>
      </el-upload>
    </el-card>

    <!-- 导入结果展示 -->
    <el-card v-if="importResult" class="result-card" shadow="hover">
      <template #header>
        <span>导入结果</span>
      </template>
      <div class="result-summary">
        <el-statistic title="成功导入" :value="importResult.importedCount">
          <template #suffix>
            <span class="unit">条</span>
          </template>
        </el-statistic>
        <el-statistic title="失败数量" :value="importResult.errorCount">
          <template #suffix>
            <span class="unit">条</span>
          </template>
        </el-statistic>
      </div>
      <div v-if="importResult.errors && importResult.errors.length > 0" class="error-details">
        <div class="error-title">错误详情：</div>
        <ul class="error-list">
          <li v-for="(err, idx) in importResult.errors" :key="idx">{{ err }}</li>
        </ul>
      </div>
    </el-card>

    <!-- 格式说明卡片 -->
    <el-card class="instruction-card" shadow="hover">
      <template #header>
        <span>支持格式说明</span>
      </template>
      <div class="instruction-content">
        <p><strong>长格式（每行一门课程）：</strong></p>
        <p>表头需包含：学号、学期、课程、成绩</p>
        <p>每行一条成绩记录，同一学生多门课程需多行</p>
        <br />
        <p><strong>宽格式（每列一门课程）：</strong></p>
        <p>表头需包含：学号、姓名、班级、专业、学期，以及各课程名称列</p>
        <p>每列对应一门课程的成绩</p>
        <br />
        <p class="tip">提示：学号必须在系统中已存在，请先添加学生后再导入成绩。</p>
      </div>
    </el-card>
  </div>
</template>

<script setup>
/**
 * 成绩导入页逻辑
 * 使用 el-upload 上传 Excel/CSV 文件，展示导入结果
 */
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

// 上传接口地址（相对路径，由 vite 代理到后端）
const uploadAction = '/api/score/import'

// 上传请求头：携带 Authorization Bearer token
const uploadHeaders = computed(() => {
  const token = localStorage.getItem('token')
  return {
    Authorization: token ? `Bearer ${token}` : '',
  }
})

// 支持的文件类型
const acceptTypes = '.xlsx,.xls,.csv'

// 文件列表（用于限制单文件）
const fileList = ref([])

// 导入结果
const importResult = ref(null)

const uploadRef = ref(null)

/** 上传前校验：文件类型和大小 */
function beforeUpload(file) {
  const isExcel =
    file.name.endsWith('.xlsx') ||
    file.name.endsWith('.xls') ||
    file.name.endsWith('.csv')
  if (!isExcel) {
    ElMessage.error('仅支持 .xlsx、.xls、.csv 格式文件')
    return false
  }
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过 10MB')
    return false
  }
  // 清空之前的导入结果
  importResult.value = null
  return true
}

/** 上传成功（HTTP 200，需根据 code 判断业务是否成功） */
function handleUploadSuccess(response) {
  // 后端返回格式：{ code: 200, message, data: { importedCount, errorCount, errors } }
  if (response && response.code === 200 && response.data) {
    importResult.value = {
      importedCount: response.data.importedCount ?? 0,
      errorCount: response.data.errorCount ?? 0,
      errors: response.data.errors || [],
    }
    ElMessage.success(response.message || '导入完成')
  } else {
    importResult.value = {
      importedCount: 0,
      errorCount: 0,
      errors: [response?.message || '导入失败'],
    }
    ElMessage.error(response?.message || '导入失败')
  }
  // 清空文件列表，允许再次上传
  fileList.value = []
}

/** 上传失败 */
function handleUploadError(err) {
  importResult.value = {
    importedCount: 0,
    errorCount: 0,
    errors: [err?.message || '上传失败，请检查网络或文件格式'],
  }
  fileList.value = []
}

/** 超出文件数量限制 */
function handleExceed() {
  ElMessage.warning('每次仅支持上传一个文件，请先移除已选文件')
}

/** 下载导入模板 */
async function downloadTemplate() {
  try {
    const res = await request.get('/score/template', { responseType: 'blob' })
    const blob = new Blob([res.data], { type: res.headers['content-type'] })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = '成绩导入模板.xlsx'
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error('模板下载失败')
  }
}
</script>

<style scoped>
.upload-card {
  margin-bottom: 20px;
}

.ml-12 {
  margin-left: 12px;
}

.result-card {
  margin-bottom: 20px;
}

.result-summary {
  display: flex;
  gap: 48px;
  margin-bottom: 16px;
}

.unit {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  margin-left: 4px;
}

.error-details {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--el-border-color-lighter);
}

.error-title {
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--el-color-danger);
}

.error-list {
  margin: 0;
  padding-left: 20px;
  color: var(--el-text-color-regular);
  max-height: 200px;
  overflow-y: auto;
}

.instruction-card {
  margin-bottom: 0;
}

.instruction-content {
  color: var(--el-text-color-regular);
  line-height: 1.8;
  font-size: 14px;
}

.instruction-content p {
  margin: 0 0 4px;
}

.instruction-content .tip {
  margin-top: 12px;
  color: var(--el-color-warning);
}
</style>
