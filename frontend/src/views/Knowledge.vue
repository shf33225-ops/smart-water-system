<template>
  <div class="knowledge-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>水利知识库</span>
          <div class="header-actions">
            <el-radio-group v-model="selectedType" @change="loadKnowledge">
              <el-radio-button label="">全部</el-radio-button>
              <el-radio-button label="规范">规范</el-radio-button>
              <el-radio-button label="案例">案例</el-radio-button>
              <el-radio-button label="数据">数据</el-radio-button>
            </el-radio-group>
            <el-button type="primary" @click="showUploadDialog">📤 上传文档</el-button>
          </div>
        </div>
      </template>

      <div v-loading="loading" class="knowledge-list">
        <el-empty v-if="knowledgeList.length === 0" description="暂无知识" />

        <div v-else class="knowledge-grid">
          <el-card
            v-for="item in knowledgeList"
            :key="item.know_id"
            class="knowledge-item"
            shadow="hover"
            @click="showDetail(item)"
          >
            <div class="item-header">
              <el-tag :type="getTypeColor(item.type)" size="small">
                {{ item.type }}
              </el-tag>
              <span class="item-time">{{ formatTime(item.create_time) }}</span>
            </div>

            <h3 class="item-title">{{ item.title }}</h3>

            <p class="item-content">{{ item.content.substring(0, 100) }}...</p>
          </el-card>
        </div>
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="currentItem?.title"
      width="700px"
    >
      <div class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="类型">
            <el-tag :type="getTypeColor(currentItem?.type)">
              {{ currentItem?.type }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatTime(currentItem?.create_time) }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider />

        <div class="content-text">{{ currentItem?.content }}</div>
      </div>
    </el-dialog>

    <!-- 上传文档对话框 -->
    <el-dialog v-model="uploadDialogVisible" title="上传知识文档" width="600px">
      <el-form :model="uploadForm" label-width="80px">
        <el-form-item label="文档类型">
          <el-radio-group v-model="uploadForm.type">
            <el-radio label="规范">规范</el-radio>
            <el-radio label="案例">案例</el-radio>
            <el-radio label="数据">数据</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="上传文件">
          <el-upload
            ref="uploadRef"
            drag
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            accept=".pdf,.docx,.txt,.md"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              拖拽文件到此处或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持格式：PDF、Word、TXT、Markdown
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleUpload" :loading="uploading">
          上传
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import api from '@/api'

const knowledgeList = ref([])
const loading = ref(false)
const selectedType = ref('')
const dialogVisible = ref(false)
const currentItem = ref(null)

// 上传相关
const uploadDialogVisible = ref(false)
const uploadRef = ref(null)
const uploading = ref(false)
const uploadFile = ref(null)
const uploadForm = reactive({
  type: '规范'
})

const loadKnowledge = async () => {
  loading.value = true
  try {
    const params = selectedType.value ? { type: selectedType.value } : {}
    const res = await api.get('/knowledge', { params })
    knowledgeList.value = res.data || []
  } catch (error) {
    ElMessage.error('加载知识失败')
  } finally {
    loading.value = false
  }
}

const showUploadDialog = () => {
  uploadDialogVisible.value = true
  uploadFile.value = null
  uploadForm.type = '规范'
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
}

const handleFileChange = (file) => {
  uploadFile.value = file.raw
}

const handleUpload = async () => {
  if (!uploadFile.value) {
    ElMessage.warning('请选择文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', uploadFile.value)
  formData.append('knowledge_type', uploadForm.type)

  try {
    const res = await api.post('/upload/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    ElMessage.success(`上传成功：${res.data.title}`)
    uploadDialogVisible.value = false
    loadKnowledge()
  } catch (error) {
    ElMessage.error('上传失败：' + (error.response?.data?.detail || error.message))
  } finally {
    uploading.value = false
  }
}

const showDetail = (item) => {
  currentItem.value = item
  dialogVisible.value = true
}

const getTypeColor = (type) => {
  const colors = {
    '规范': 'primary',
    '案例': 'success',
    '数据': 'warning'
  }
  return colors[type] || 'info'
}

const formatTime = (time) => {
  if (!time) return ''
  return new Date(time).toLocaleDateString('zh-CN')
}

onMounted(() => {
  loadKnowledge()
})
</script>

<style scoped lang="scss">
.knowledge-container {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .header-actions {
      display: flex;
      align-items: center;
      gap: 16px;
    }
  }
}

.knowledge-list {
  min-height: 400px;
}

.knowledge-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.knowledge-item {
  cursor: pointer;
  transition: all 0.3s;

  &:hover {
    transform: translateY(-4px);
  }

  .item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;

    .item-time {
      font-size: 12px;
      color: #999;
    }
  }

  .item-title {
    font-size: 16px;
    font-weight: bold;
    margin-bottom: 8px;
    color: #303133;
  }

  .item-content {
    font-size: 14px;
    color: #606266;
    line-height: 1.6;
  }
}

.detail-content {
  max-height: 500px;
  overflow-y: auto;

  .content-text {
    font-size: 14px;
    line-height: 1.8;
    white-space: pre-wrap;
  }
}
</style>
