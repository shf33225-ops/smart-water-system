<template>
  <div class="chat-container">
    <el-card class="chat-card" shadow="never">
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="empty-state">
          <el-icon :size="80" color="#909399"><ChatDotRound /></el-icon>
          <h3>开始您的智慧水利咨询</h3>
          <p>我可以帮您设计水利工程方案、解读规范标准、提供技术咨询</p>

          <div class="quick-questions">
            <el-tag
              v-for="(q, index) in quickQuestions"
              :key="index"
              size="large"
              class="quick-tag"
              @click="sendQuickQuestion(q)"
            >
              {{ q }}
            </el-tag>
          </div>
        </div>

        <div v-else class="messages-list">
          <div
            v-for="(msg, index) in messages"
            :key="index"
            :class="['message-item', msg.role]"
          >
            <div class="message-avatar">
              <el-avatar v-if="msg.role === 'user'" :icon="UserFilled" />
              <el-avatar v-else style="background: #667eea">🤖</el-avatar>
            </div>

            <div class="message-content">
              <div class="message-text" v-html="formatMessage(msg.content)"></div>
              <div v-if="msg.sources && msg.sources.length > 0" class="message-sources">
                <el-divider />
                <div class="sources-title">
                  <el-icon><Document /></el-icon>
                  参考来源
                </div>
                <div class="sources-list">
                  <el-tag
                    v-for="(source, idx) in msg.sources"
                    :key="idx"
                    size="small"
                    type="info"
                  >
                    {{ source }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>

          <div v-if="loading" class="message-item assistant">
            <div class="message-avatar">
              <el-avatar style="background: #667eea">🤖</el-avatar>
            </div>
            <div class="message-content">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          placeholder="请输入您的问题..."
          @keydown.enter.prevent="handleSend"
        />
        <div class="input-actions">
          <el-button @click="clearChat" :disabled="messages.length === 0">
            <el-icon><Delete /></el-icon>
            清空对话
          </el-button>
          <el-button type="primary" @click="handleSend" :loading="loading">
            <el-icon><Promotion /></el-icon>
            发送
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, UserFilled, Document, Delete, Promotion } from '@element-plus/icons-vue'
import api from '@/api'

const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const messagesContainer = ref(null)
const currentDialogId = ref(null)

const quickQuestions = [
  '设计一个小型农田灌溉方案',
  '供水工程的水质标准是什么',
  '小型水库设计要点',
  '如何选择灌溉方式'
]

const sendQuickQuestion = (question) => {
  inputMessage.value = question
  handleSend()
}

const handleSend = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userMessage = inputMessage.value.trim()
  messages.value.push({
    role: 'user',
    content: userMessage
  })

  inputMessage.value = ''
  loading.value = true

  await nextTick()
  scrollToBottom()

  try {
    console.log('[Chat] 发送请求:', { message: userMessage, dialog_id: currentDialogId.value })
    console.log('[Chat] Token:', localStorage.getItem('token')?.substring(0, 20) + '...')

    const response = await api.post('/chat/chat', {
      message: userMessage,
      dialog_id: currentDialogId.value
    })

    console.log('[Chat] 收到响应:', response.status, response.data)

    currentDialogId.value = response.data.dialog_id

    messages.value.push({
      role: 'assistant',
      content: response.data.response,
      sources: response.data.sources
    })

    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('[Chat] 请求失败:', error)
    console.error('[Chat] error.config:', error.config)
    console.error('[Chat] error.request:', error.request)
    console.error('[Chat] error.response:', error.response)

    let errorMsg = '发送失败'
    if (error.response) {
      errorMsg = error.response.data?.detail || error.response.data?.message || `请求失败 (${error.response.status})`
    } else if (error.request) {
      errorMsg = '网络错误，请检查后端服务是否正常运行'
    } else {
      errorMsg = error.message || '未知错误'
    }
    ElMessage.error(errorMsg)
    // 移除失败的用户消息
    messages.value.pop()
  } finally {
    loading.value = false
  }
}

const clearChat = () => {
  messages.value = []
  currentDialogId.value = null
  ElMessage.success('对话已清空')
}

const formatMessage = (text) => {
  return text.replace(/\n/g, '<br>')
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}
</script>

<style scoped lang="scss">
.chat-container {
  height: calc(100vh - 120px);
}

.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;

  :deep(.el-card__body) {
    flex: 1;
    display: flex;
    flex-direction: column;
    padding: 0;
    overflow: hidden;
  }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.empty-state {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;

  h3 {
    margin: 20px 0 10px;
    font-size: 20px;
  }

  p {
    font-size: 14px;
    margin-bottom: 30px;
  }

  .quick-questions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    max-width: 600px;

    .quick-tag {
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
      }
    }
  }
}

.messages-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  display: flex;
  gap: 12px;
  animation: fadeIn 0.3s ease-out;

  &.user {
    flex-direction: row-reverse;

    .message-content {
      background: #667eea;
      color: white;
    }
  }

  &.assistant {
    .message-content {
      background: white;
      border: 1px solid #e8e8e8;
    }
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-avatar {
  flex-shrink: 0;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  word-wrap: break-word;

  .message-text {
    line-height: 1.6;
    white-space: pre-wrap;
  }

  .message-sources {
    margin-top: 12px;

    .sources-title {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      color: #666;
      margin-bottom: 8px;
    }

    .sources-list {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
  }
}

.typing-indicator {
  display: flex;
  gap: 4px;

  span {
    width: 8px;
    height: 8px;
    background: #667eea;
    border-radius: 50%;
    animation: typing 1.4s infinite;

    &:nth-child(2) {
      animation-delay: 0.2s;
    }

    &:nth-child(3) {
      animation-delay: 0.4s;
    }
  }
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-10px);
  }
}

.chat-input {
  border-top: 1px solid #e8e8e8;
  padding: 20px;
  background: white;

  .input-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 12px;
  }
}
</style>
