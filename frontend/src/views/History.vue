<template>
  <div class="history-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>对话历史</span>
          <el-button type="danger" :icon="Delete" @click="clearAll" :disabled="dialogList.length === 0">
            清空全部
          </el-button>
        </div>
      </template>

      <div v-loading="loading" class="history-list">
        <el-empty v-if="dialogList.length === 0" description="暂无历史记录" />

        <el-timeline v-else>
          <el-timeline-item
            v-for="dialog in dialogList"
            :key="dialog.dialog_id"
            :timestamp="formatTime(dialog.create_time)"
            placement="top"
          >
            <el-card class="dialog-card" shadow="hover">
              <div class="dialog-header">
                <span class="dialog-id">对话 #{{ dialog.dialog_id }}</span>
                <el-button
                  type="danger"
                  size="small"
                  :icon="Delete"
                  circle
                  @click="deleteDialog(dialog.dialog_id)"
                />
              </div>

              <div class="dialog-preview">
                <div
                  v-for="(msg, index) in parseMessages(dialog.content).slice(0, 4)"
                  :key="index"
                  class="message-preview"
                >
                  <el-tag :type="msg.role === 'user' ? 'primary' : 'success'" size="small">
                    {{ msg.role === 'user' ? '用户' : '助手' }}
                  </el-tag>
                  <span class="message-text">{{ msg.content.substring(0, 50) }}...</span>
                </div>
              </div>

              <el-button type="primary" text @click="viewDialog(dialog)">
                查看完整对话
              </el-button>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      title="对话详情"
      width="800px"
    >
      <div class="dialog-detail">
        <div
          v-for="(msg, index) in currentMessages"
          :key="index"
          :class="['message-item', msg.role]"
        >
          <div class="message-role">
            <el-tag :type="msg.role === 'user' ? 'primary' : 'success'">
              {{ msg.role === 'user' ? '用户' : '助手' }}
            </el-tag>
          </div>
          <div class="message-content">{{ msg.content }}</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import api from '@/api'

const loading = ref(false)
const dialogList = ref([])
const dialogVisible = ref(false)
const currentMessages = ref([])

const loadDialogs = async () => {
  loading.value = true
  try {
    const response = await api.get('/chat/dialogs')
    dialogList.value = response.data
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const parseMessages = (content) => {
  try {
    return JSON.parse(content)
  } catch {
    return []
  }
}

const viewDialog = (dialog) => {
  currentMessages.value = parseMessages(dialog.content)
  dialogVisible.value = true
}

const deleteDialog = async (dialogId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条对话记录吗？', '提示', {
      type: 'warning'
    })

    await api.delete(`/chat/dialogs/${dialogId}`)
    ElMessage.success('删除成功')
    loadDialogs()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const clearAll = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有对话记录吗？', '提示', {
      type: 'warning'
    })

    for (const dialog of dialogList.value) {
      await api.delete(`/chat/dialogs/${dialog.dialog_id}`)
    }

    ElMessage.success('清空成功')
    loadDialogs()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('清空失败')
    }
  }
}

const formatTime = (time) => {
  if (!time) return ''
  return new Date(time).toLocaleString('zh-CN')
}

onMounted(() => {
  loadDialogs()
})
</script>

<style scoped lang="scss">
.history-container {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.history-list {
  min-height: 400px;
}

.dialog-card {
  .dialog-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    .dialog-id {
      font-weight: 500;
      color: #333;
    }
  }

  .dialog-preview {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-bottom: 16px;

    .message-preview {
      display: flex;
      align-items: center;
      gap: 12px;

      .message-text {
        font-size: 14px;
        color: #666;
      }
    }
  }
}

.dialog-detail {
  max-height: 600px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;

  .message-item {
    display: flex;
    flex-direction: column;
    gap: 8px;

    .message-content {
      padding: 12px;
      border-radius: 8px;
      background: #f5f7fa;
      line-height: 1.6;
      white-space: pre-wrap;
    }

    &.user {
      .message-content {
        background: #ecf5ff;
      }
    }

    &.assistant {
      .message-content {
        background: #f0f9ff;
      }
    }
  }
}
</style>
