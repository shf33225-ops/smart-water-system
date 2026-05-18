<template>
  <div class="scheme-generator">
    <!-- 顶部导航 -->
    <div class="header">
      <h1>💧 智慧水利 - 方案生成</h1>
      <div class="actions">
        <el-button @click="showSchemeList">📋 方案列表</el-button>
        <el-button type="primary" @click="createNewSession">➕ 新建方案</el-button>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧对话区 -->
      <div class="chat-area">
        <!-- 进度指示器 -->
        <div class="progress-indicator" v-if="currentSession">
          <el-steps :active="currentStage" align-center>
            <el-step title="类型识别" description="识别方案类型" />
            <el-step title="参数收集" description="收集关键参数" />
            <el-step title="大纲确认" description="确认方案大纲" />
            <el-step title="内容生成" description="生成详细内容" />
            <el-step title="评审修改" description="评审与修改" />
            <el-step title="定稿导出" description="定稿与导出" />
          </el-steps>
        </div>

        <!-- 消息列表 -->
        <div class="message-list" ref="messageList">
          <div v-for="(msg, index) in messages" :key="index" 
               :class="['message', msg.role]">
            <div class="message-content">
              <div class="message-role">
                {{ msg.role === 'user' ? '👤 您' : '🤖 AI' }}
              </div>
              <div class="message-text" v-html="formatMessage(msg.content)"></div>
            </div>
          </div>
          
          <!-- 加载中 -->
          <div v-if="loading" class="message ai">
            <div class="message-content">
              <div class="message-role">🤖 AI</div>
              <div class="message-text">
                <el-skeleton :rows="3" animated />
              </div>
            </div>
          </div>
        </div>

        <!-- 输入区 -->
        <div class="input-area">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="请输入您的需求或回答问题...（Ctrl+Enter 发送）"
            @keydown.ctrl.enter="sendMessage"
          />
          <div class="input-actions">
            <el-button @click="clearMessages">🗑️ 清空</el-button>
            <el-button type="primary" @click="sendMessage" :loading="loading">
              📤 发送
            </el-button>
          </div>
        </div>
      </div>

      <!-- 右侧参数面板 -->
      <div class="side-panel" v-if="currentSession">
        <el-card class="params-card">
          <template #header>
            <span>📝 已收集参数</span>
          </template>
          <el-descriptions :column="1" size="small">
            <el-descriptions-item 
              v-for="(param, index) in collectedParams" 
              :key="index"
              :label="param.param_name"
            >
              {{ param.param_value }}{{ param.param_unit || '' }}
            </el-descriptions-item>
          </el-descriptions>
          <el-empty v-if="collectedParams.length === 0" description="暂无参数" :image-size="60" />
        </el-card>

        <el-card class="info-card" style="margin-top: 16px;">
          <template #header>
            <span>📊 会话信息</span>
          </template>
          <el-descriptions :column="1" size="small">
            <el-descriptions-item label="方案类型">
              {{ currentSession.scheme_type || '未确定' }}
            </el-descriptions-item>
            <el-descriptions-item label="当前阶段">
              {{ stageNames[currentStage - 1] || '未知' }}
            </el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="getStatusType(currentSession.status)" size="small">
                {{ currentSession.status }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </div>
    </div>

    <!-- 方案列表对话框 -->
    <el-dialog v-model="schemeListVisible" title="方案列表" width="800px">
      <el-table :data="schemeList" style="width: 100%">
        <el-table-column prop="scheme_id" label="ID" width="60" />
        <el-table-column prop="title" label="方案标题" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '已完成' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="viewScheme(row.scheme_id)">👁️ 查看</el-button>
            <el-button size="small" type="primary" @click="exportScheme(row.scheme_id)">📥 导出</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 方案详情对话框 -->
    <el-dialog v-model="schemeDetailVisible" :title="currentScheme?.title || '方案详情'" width="900px">
      <div class="scheme-content" v-html="formatMarkdown(currentScheme?.content || '')"></div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import {
  createSchemeSession,
  getSchemeSessions,
  getSchemeSession,
  chatWithSession,
  getSessionParameters,
  getSchemes,
  getScheme
} from '@/api/scheme'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// 阶段名称
const stageNames = ['类型识别', '参数收集', '大纲确认', '内容生成', '评审修改', '定稿导出']

// 响应式数据
const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const currentSession = ref(null)
const currentStage = ref(1)
const collectedParams = ref([])
const schemeListVisible = ref(false)
const schemeList = ref([])
const schemeDetailVisible = ref(false)
const currentScheme = ref(null)
const messageList = ref(null)

// 格式化消息（支持简单 Markdown）
const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br/>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
}

// 格式化 Markdown
const formatMarkdown = (text) => {
  if (!text) return ''
  return text
    .replace(/# (.*?)/g, '<h1>$1</h1>')
    .replace(/## (.*?)/g, '<h2>$1</h2>')
    .replace(/### (.*?)/g, '<h3>$1</h3>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br/>')
}

// 获取状态标签类型
const getStatusType = (status) => {
  const types = {
    'collecting': 'warning',
    'outline_confirming': 'primary',
    'generating': 'success',
    'completed': 'success'
  }
  return types[status] || 'info'
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messageList.value) {
      messageList.value.scrollTop = messageList.value.scrollHeight
    }
  })
}

// 创建新会话
const createNewSession = async () => {
  try {
    loading.value = true
    const res = await createSchemeSession({})
    console.log('创建会话返回:', res, 'data:', res.data)
    currentSession.value = res.data  // 实际数据在 res.data 里
    currentStage.value = res.data.current_stage || 1
    collectedParams.value = []
    messages.value = [{
      role: 'assistant',
      content: '您好！我是智慧水利方案生成助手。请问您需要设计什么类型的水利工程？\n\n例如：\n- 灌溉工程（农田、果园灌溉）\n- 供水工程（村镇供水）\n- 水库工程（小型水库）\n- 排水工程（农田排涝）'
    }]
    ElMessage.success('会话创建成功')
    scrollToBottom()
  } catch (error) {
    console.error('创建会话失败:', error)
    ElMessage.error('创建会话失败：' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// 发送消息
const sendMessage = async () => {
  const message = inputMessage.value.trim()
  if (!message || !currentSession.value) return

  // 添加用户消息
  messages.value.push({ role: 'user', content: message })
  inputMessage.value = ''
  scrollToBottom()

  try {
    loading.value = true
    const res = await chatWithSession(currentSession.value.session_id, message)
    console.log('对话返回:', res.data)

    // 添加 AI 回复
    messages.value.push({ role: 'assistant', content: res.data.message })

    // 更新会话信息
    currentStage.value = res.data.current_stage
    if (res.data.data) {
      if (res.data.data.scheme_type) {
        currentSession.value.scheme_type = res.data.data.scheme_type
      }
      // 刷新参数列表
      await loadParameters()
    }

    // 如果会话已完成，刷新会话信息
    if (res.data.current_stage === 6) {
      await loadSessionInfo()
    }

    scrollToBottom()
  } catch (error) {
    console.error('发送失败:', error)
    ElMessage.error('发送失败：' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// 加载参数列表
const loadParameters = async () => {
  if (!currentSession.value) return
  try {
    const res = await getSessionParameters(currentSession.value.session_id)
    collectedParams.value = res.data || []
  } catch (error) {
    console.error('加载参数失败:', error)
  }
}

// 加载会话信息
const loadSessionInfo = async () => {
  if (!currentSession.value) return
  try {
    const res = await getSchemeSession(currentSession.value.session_id)
    currentSession.value = res.data
    currentStage.value = res.data.current_stage
  } catch (error) {
    console.error('加载会话信息失败:', error)
  }
}

// 显示方案列表
const showSchemeList = async () => {
  schemeListVisible.value = true
  try {
    const res = await getSchemes()
    schemeList.value = res.data || []
  } catch (error) {
    ElMessage.error('加载方案列表失败')
  }
}

// 查看方案详情
const viewScheme = async (schemeId) => {
  try {
    const res = await getScheme(schemeId)
    currentScheme.value = res.data
    schemeDetailVisible.value = true
  } catch (error) {
    ElMessage.error('加载方案失败')
  }
}

// 导出方案
const exportScheme = (schemeId) => {
  ElMessage.info('导出功能开发中...')
}

// 清空消息
const clearMessages = () => {
  messages.value = []
}

// 页面加载时获取会话列表
onMounted(async () => {
  if (!userStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    return
  }

  // 获取最近的会话
  try {
    const res = await getSchemeSessions({ limit: 1 })
    const sessions = res.data || []
    if (sessions && sessions.length > 0) {
      currentSession.value = sessions[0]
      currentStage.value = sessions[0].current_stage
      await loadParameters()
      messages.value = [{
        role: 'assistant',
        content: `欢迎回来！您有一个${sessions[0].scheme_type || '进行中'}的方案会话，当前阶段：${stageNames[currentStage.value - 1] || '未知'}。\n\n您可以继续对话，或者创建新方案。`
      }]
    } else {
      messages.value = [{
        role: 'assistant',
        content: '您好！我是智慧水利方案生成助手。\n\n请点击右上角的"新建方案"按钮，开始生成您的水利工程设计方案！'
      }]
    }
  } catch (error) {
    console.error('加载会话失败:', error)
  }
})
</script>

<style scoped>
.scheme-generator {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.actions {
  display: flex;
  gap: 12px;
}

.main-content {
  flex: 1;
  display: flex;
  padding: 16px;
  gap: 16px;
  overflow: hidden;
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.progress-indicator {
  padding: 16px 24px;
  border-bottom: 1px solid #e4e7ed;
  background: #fafafa;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.message {
  margin-bottom: 24px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message-content {
  max-width: 80%;
  padding: 12px 16px;
  border-radius: 8px;
}

.message.assistant .message-content {
  background: #f0f2f5;
  color: #303133;
}

.message.user .message-content {
  background: #409EFF;
  color: white;
}

.message-role {
  font-size: 12px;
  margin-bottom: 4px;
  opacity: 0.8;
}

.message-text {
  font-size: 14px;
  line-height: 1.6;
}

.message-text :deep(strong) {
  color: #E6A23C;
}

.message.user .message-text :deep(strong) {
  color: #FFD679;
}

.input-area {
  padding: 16px 24px;
  border-top: 1px solid #e4e7ed;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
}

.side-panel {
  width: 300px;
  display: flex;
  flex-direction: column;
}

.params-card,
.info-card {
  background: white;
}

.scheme-content {
  max-height: 600px;
  overflow-y: auto;
  line-height: 1.8;
}

.scheme-content :deep(h1) {
  font-size: 24px;
  color: #303133;
  margin: 24px 0 16px;
}

.scheme-content :deep(h2) {
  font-size: 20px;
  color: #409EFF;
  margin: 20px 0 12px;
}

.scheme-content :deep(h3) {
  font-size: 16px;
  color: #606266;
  margin: 16px 0 8px;
}

.scheme-content :deep(strong) {
  color: #E6A23C;
}
</style>
