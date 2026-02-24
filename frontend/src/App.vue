<template>
  <div class="app-container">
    <el-container>
      <el-header class="header">
        <div class="header-content">
          <el-icon class="header-icon"><DocumentChecked /></el-icon>
          <h1>合同审查智能体</h1>
          <span class="subtitle">廉政风险排查系统</span>
        </div>
      </el-header>
      <el-main>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-card class="upload-card">
              <template #header>
                <div class="card-header">
                  <span>上传合同文件</span>
                </div>
              </template>
              <el-upload
                class="upload-demo"
                drag
                :auto-upload="false"
                :on-change="handleFileChange"
                :limit="1"
                :disabled="reviewStatus === 'analyzing'"
                accept=".pdf,.docx,.txt"
              >
                <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                <div class="el-upload__text">
                  拖拽文件到此处或<em>点击上传</em>
                </div>
                <template #tip>
                  <div class="el-upload__tip">
                    支持 PDF、Word(.docx)、文本(.txt) 格式，文件大小不超过10MB
                  </div>
                </template>
              </el-upload>
              <div class="upload-actions">
                <el-button 
                  type="primary" 
                  :loading="reviewStatus === 'analyzing'"
                  :disabled="!selectedFile || reviewStatus === 'analyzing'"
                  @click="startReview"
                >
                  {{ getButtonText() }}
                </el-button>
                <el-button @click="clearFile" :disabled="reviewStatus === 'analyzing'">
                  清除文件
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" v-if="reviewStatus !== 'idle'">
          <el-col :span="24">
            <el-card class="status-card">
              <template #header>
                <div class="card-header">
                  <span>审查状态</span>
                  <el-tag :type="statusTagType" size="large">
                    {{ statusText }}
                  </el-tag>
                </div>
              </template>
              
              <div class="status-content">
                <el-progress 
                  v-if="reviewStatus === 'analyzing'"
                  :percentage="50" 
                  :indeterminate="true"
                  :duration="1"
                  status="exception"
                />
                <div v-if="reviewStatus === 'analyzing'" class="status-text">
                  AI正在分析合同，请稍候...
                </div>
                <div v-else-if="reviewStatus === 'completed'" class="status-text success">
                  审查完成！发现 {{ riskCount }} 个风险点
                </div>
                <div v-else-if="reviewStatus === 'error'" class="status-text danger">
                  审查失败，请重试
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20" v-if="reviewResult">
          <el-col :span="24">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>审查结果</span>
                  <div class="result-tags">
                    <el-tag :type="riskLevelType" size="large">
                      总体风险等级: {{ overallRisk }}
                    </el-tag>
                    <el-tag v-if="highRiskCount > 0" type="danger" size="small">
                      高风险: {{ highRiskCount }}
                    </el-tag>
                    <el-tag v-if="mediumRiskCount > 0" type="warning" size="small">
                      中风险: {{ mediumRiskCount }}
                    </el-tag>
                    <el-tag v-if="lowRiskCount > 0" type="info" size="small">
                      低风险: {{ lowRiskCount }}
                    </el-tag>
                  </div>
                </div>
              </template>
              
              <div class="result-content" v-html="renderedContent"></div>
              
              <div class="result-actions">
                <el-dropdown @command="handleExport">
                  <el-button type="success">
                    <el-icon><Download /></el-icon>
                    导出报告
                  </el-button>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item command="md">Markdown (.md)</el-dropdown-item>
                      <el-dropdown-item command="docx">Word (.docx)</el-dropdown-item>
                      <el-dropdown-item command="xlsx">Excel (.xlsx)</el-dropdown-item>
                      <el-dropdown-item command="pdf">PDF (.pdf)</el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="24">
            <el-card class="history-card">
              <template #header>
                <div class="card-header">
                  <span>审查记录</span>
                  <el-button type="danger" size="small" @click="clearHistory" v-if="reviewHistory.length > 0">
                    清空记录
                  </el-button>
                </div>
              </template>
              
              <div v-if="reviewHistory.length === 0" class="empty-history">
                暂无审查记录
              </div>
              
              <el-timeline v-else>
                <el-timeline-item
                  v-for="(item, index) in reviewHistory"
                  :key="index"
                  :timestamp="item.time"
                  placement="top"
                  :type="getTimelineType(item.risk)"
                >
                  <el-card class="history-item">
                    <h4>{{ item.filename }}</h4>
                    <div class="history-info">
                      <el-tag :type="getRiskTagType(item.risk)" size="small">
                        风险等级: {{ item.risk }}
                      </el-tag>
                      <el-tag size="small">风险点: {{ item.count }}</el-tag>
                    </div>
                    <div class="history-actions">
                      <el-button size="small" @click="viewHistoryResult(item)">查看详情</el-button>
                      <el-button size="small" type="primary" @click="downloadHistory(item)">下载报告</el-button>
                    </div>
                  </el-card>
                </el-timeline-item>
              </el-timeline>
            </el-card>
          </el-col>
        </el-row>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { UploadFilled, DocumentChecked, Loading, Download } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import { marked } from 'marked'

const API_URL = '/api'

interface ReviewRecord {
  filename: string
  result: string
  risk: string
  count: number
  time: string
}

const selectedFile = ref<File | null>(null)
const fileName = ref('')
const reviewResult = ref('')
const reviewStatus = ref<'idle' | 'analyzing' | 'completed' | 'error'>('idle')
const reviewHistory = ref<ReviewRecord[]>([])

const statusText = computed(() => {
  switch (reviewStatus.value) {
    case 'idle': return '等待审查'
    case 'analyzing': return '审查中'
    case 'completed': return '审查完成'
    case 'error': return '审查失败'
    default: return ''
  }
})

const statusTagType = computed(() => {
  switch (reviewStatus.value) {
    case 'idle': return 'info'
    case 'analyzing': return 'warning'
    case 'completed': return 'success'
    case 'error': return 'danger'
    default: return 'info'
  }
})

const getButtonText = () => {
  if (reviewStatus.value === 'analyzing') return '审查中...'
  return '开始审查'
}

const overallRisk = computed(() => {
  if (!reviewResult.value) return '未知'
  if (reviewResult.value.includes('"高"') || reviewResult.value.includes('高风险')) return '高'
  if (reviewResult.value.includes('"中"') || reviewResult.value.includes('中风险')) return '中'
  return '低'
})

const riskLevelType = computed(() => {
  const risk = overallRisk.value
  if (risk === '高') return 'danger'
  if (risk === '中') return 'warning'
  return 'success'
})

const highRiskCount = computed(() => {
  if (!reviewResult.value) return 0
  const match = reviewResult.value.match(/"高":\s*(\d+)/)
  return match ? parseInt(match[1]) : 0
})

const mediumRiskCount = computed(() => {
  if (!reviewResult.value) return 0
  const match = reviewResult.value.match(/"中":\s*(\d+)/)
  return match ? parseInt(match[1]) : 0
})

const lowRiskCount = computed(() => {
  if (!reviewResult.value) return 0
  const match = reviewResult.value.match(/"低":\s*(\d+)/)
  return match ? parseInt(match[1]) : 0
})

const riskCount = computed(() => {
  return highRiskCount.value + mediumRiskCount.value + lowRiskCount.value
})

const renderedContent = computed(() => {
  if (!reviewResult.value) return ''
  try {
    return marked(reviewResult.value)
  } catch {
    return reviewResult.value
  }
})

const handleFileChange = (file: any) => {
  selectedFile.value = file.raw
  fileName.value = file.name
  reviewStatus.value = 'idle'
}

const clearFile = () => {
  selectedFile.value = null
  fileName.value = ''
  reviewResult.value = ''
  reviewStatus.value = 'idle'
}

const startReview = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  
  reviewStatus.value = 'analyzing'
  reviewResult.value = ''
  
  const formData = new FormData()
  formData.append('file', selectedFile.value, fileName.value)
  
  try {
    const response = await fetch(`${API_URL}/review-simple`, {
      method: 'POST',
      body: formData
    })
    
    const reader = response.body?.getReader()
    if (!reader) {
      throw new Error('无法读取响应')
    }
    
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      const chunk = new TextDecoder().decode(value)
      const lines = chunk.split('\n')
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            if (data.type === 'chunk') {
              reviewResult.value += data.content
            } else if (data.type === 'done') {
              reviewResult.value = data.content
              reviewStatus.value = 'completed'
              addToHistory()
              ElMessage.success('审查完成')
            } else if (data.type === 'error') {
              reviewStatus.value = 'error'
              ElMessage.error('审查失败: ' + data.content)
            }
          } catch (e) {
          }
        }
      }
    }
  } catch (error: any) {
    reviewStatus.value = 'error'
    console.error(error)
    ElMessage.error(error.response?.data?.detail || '审查失败，请重试')
  }
}

const addToHistory = () => {
  const record: ReviewRecord = {
    filename: fileName.value,
    result: reviewResult.value,
    risk: overallRisk.value,
    count: riskCount.value,
    time: new Date().toLocaleString('zh-CN')
  }
  reviewHistory.value.unshift(record)
  saveHistory()
}

const saveHistory = () => {
  localStorage.setItem('contractReviewHistory', JSON.stringify(reviewHistory.value))
}

const loadHistory = () => {
  const saved = localStorage.getItem('contractReviewHistory')
  if (saved) {
    reviewHistory.value = JSON.parse(saved)
  }
}

const clearHistory = () => {
  ElMessageBox.confirm('确定要清空所有审查记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    reviewHistory.value = []
    localStorage.removeItem('contractReviewHistory')
    ElMessage.success('记录已清空')
  }).catch(() => {})
}

const viewHistoryResult = (item: ReviewRecord) => {
  fileName.value = item.filename
  reviewResult.value = item.result
  reviewStatus.value = 'completed'
}

const downloadHistory = (item: ReviewRecord) => {
  const blob = new Blob([item.result], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `合同审查报告_${item.filename}_${new Date().toISOString().slice(0,10)}.md`
  a.click()
  URL.revokeObjectURL(url)
}

const handleExport = async (format: string) => {
  try {
    ElMessage.info('正在生成报告...')
    const response = await fetch(`${API_URL}/export`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        result: reviewResult.value,
        filename: fileName.value,
        format: format
      })
    })
    
    if (!response.ok) {
      throw new Error('导出失败')
    }
    
    const data = await response.json()
    const binaryString = atob(data.content)
    const bytes = new Uint8Array(binaryString.length)
    for (let i = 0; i < binaryString.length; i++) {
      bytes[i] = binaryString.charCodeAt(i)
    }
    
    const blob = new Blob([bytes], { type: data.media_type })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = data.filename
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('报告已导出')
  } catch (error) {
    console.error(error)
    ElMessage.error('导出失败，请重试')
  }
}

const getTimelineType = (risk: string) => {
  if (risk === '高') return 'danger'
  if (risk === '中') return 'warning'
  return 'success'
}

const getRiskTagType = (risk: string) => {
  if (risk === '高') return 'danger'
  if (risk === '中') return 'warning'
  return 'success'
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.header {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  font-size: 32px;
  color: #409eff;
}

.header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
}

.subtitle {
  font-size: 14px;
  opacity: 0.8;
}

.el-main {
  padding: 20px;
}

.upload-card, .result-card, .status-card, .history-card {
  margin-bottom: 20px;
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.upload-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
  justify-content: center;
}

.status-content {
  padding: 20px;
  text-align: center;
}

.status-text {
  margin-top: 15px;
  font-size: 16px;
}

.status-text.success {
  color: #67c23a;
}

.status-text.danger {
  color: #f56c6c;
}

.result-tags {
  display: flex;
  gap: 8px;
}

.result-content {
  min-height: 200px;
  padding: 20px;
  max-height: 500px;
  overflow-y: auto;
}

.markdown-content {
  line-height: 1.8;
  text-align: left;
}

.markdown-content :deep(h1) {
  font-size: 24px;
  margin-bottom: 16px;
  color: #303133;
}

.markdown-content :deep(h2) {
  font-size: 20px;
  margin-top: 24px;
  margin-bottom: 12px;
  color: #303133;
}

.markdown-content :deep(h3) {
  font-size: 16px;
  margin-top: 16px;
  margin-bottom: 8px;
  color: #606266;
}

.markdown-content :deep(p) {
  margin-bottom: 12px;
}

.markdown-content :deep(ul), .markdown-content :deep(ol) {
  margin-bottom: 12px;
  padding-left: 24px;
}

.markdown-content :deep(li) {
  margin-bottom: 8px;
}

.markdown-content :deep(code) {
  background: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: monospace;
}

.markdown-content :deep(pre) {
  background: #f5f7fa;
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
}

.result-actions {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.empty-history {
  text-align: center;
  color: #909399;
  padding: 40px;
}

.history-item {
  padding: 10px;
}

.history-item h4 {
  margin: 0 0 10px 0;
}

.history-info {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.history-actions {
  display: flex;
  gap: 10px;
}

.el-upload__tip {
  color: #909399;
}
</style>
