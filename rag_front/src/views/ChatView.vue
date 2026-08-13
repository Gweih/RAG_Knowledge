<template>
  <section class="chat-workspace panel-surface">
    <aside class="chat-sidebar">
      <div class="side-heading">
        <span class="side-icon"><Collection /></span>
        <div>
          <strong>问答设置</strong>
          <small>控制本次知识检索范围</small>
        </div>
      </div>

      <label class="field-label">知识库</label>
      <el-select
        v-model="collectionModel"
        filterable
        allow-create
        default-first-option
        placeholder="选择知识库"
      >
        <el-option v-for="name in collections" :key="name" :label="name" :value="name" />
      </el-select>

      <label class="field-label with-value">
        <span>参考片段数量</span>
        <b>{{ k }}</b>
      </label>
      <el-slider v-model="k" :min="1" :max="10" :show-tooltip="false" />

      <div class="setting-note">
        <InfoFilled />
        <p>回答会优先使用当前知识库，并展示置信度和原始引用片段。</p>
      </div>

      <div class="side-bottom">
        <button class="text-action danger-text" type="button" :disabled="!messages.length" @click="clearHistory">
          <Delete />
          清空本次对话
        </button>
      </div>
    </aside>

    <div class="chat-main-panel">
      <div ref="messagesRef" class="message-stream">
        <div v-if="!messages.length" class="chat-empty">
          <div class="orbital-mark">
            <span class="orbit"></span>
            <MagicStick />
          </div>
          <span class="welcome-tag">NEXUS AI</span>
          <h2>从你的知识中，找到可靠答案</h2>
          <p>当前连接至 <strong>{{ collectionModel || '未选择知识库' }}</strong>，回答将附带来源依据。</p>
          <div class="prompt-grid">
            <button v-for="prompt in prompts" :key="prompt" type="button" @click="usePrompt(prompt)">
              <span>{{ prompt }}</span>
              <ArrowRight />
            </button>
          </div>
        </div>

        <TransitionGroup v-else name="message-rise" tag="div" class="message-list">
          <article v-for="(message, index) in messages" :key="message.id" :class="['message', message.role]">
            <div class="message-avatar">
              <User v-if="message.role === 'user'" />
              <MagicStick v-else />
            </div>
            <div class="message-body">
              <div class="message-meta">
                <strong>{{ message.role === 'user' ? '你' : 'Nexus AI' }}</strong>
                <span>{{ message.time }}</span>
                <template v-if="message.role === 'assistant' && message.confidence !== undefined">
                  <span :class="['confidence-chip', confidenceTone(message.confidence)]">
                    {{ Math.round(message.confidence * 100) }}% 置信度
                  </span>
                  <span v-if="!message.hasContext" class="context-chip">未检索到知识库内容</span>
                </template>
              </div>
              <div :class="['message-bubble', { error: message.error }]" v-html="renderMarkdown(message.content)"></div>

              <div v-if="message.sources?.length" class="source-stack">
                <button type="button" class="source-toggle" @click="message.expanded = !message.expanded">
                  <span><DocumentCopy /> {{ message.sources.length }} 条参考来源</span>
                  <ArrowDown :class="{ rotated: message.expanded }" />
                </button>
                <Transition name="source-expand">
                  <div v-if="message.expanded" class="source-list">
                    <article v-for="source in message.sources" :key="source.index" class="source-card">
                      <div class="source-card-head">
                        <span class="source-index">{{ source.index }}</span>
                        <strong>{{ source.metadata?.file_name || source.metadata?.source || '未知来源' }}</strong>
                        <span>相似度 {{ similarity(source.distance) }}%</span>
                      </div>
                      <p>{{ source.content }}</p>
                    </article>
                  </div>
                </Transition>
              </div>
            </div>
          </article>

          <article v-if="thinking" key="thinking" class="message assistant thinking-message">
            <div class="message-avatar"><MagicStick /></div>
            <div class="message-body">
              <div class="message-meta"><strong>Nexus AI</strong><span>正在检索并组织答案</span></div>
              <div class="thinking-bubble"><i></i><i></i><i></i></div>
            </div>
          </article>
        </TransitionGroup>
      </div>

      <div class="composer-wrap">
        <div class="composer">
          <textarea
            ref="inputRef"
            v-model="question"
            rows="1"
            placeholder="输入你的问题，Nexus 将从知识库中寻找答案…"
            @keydown.enter="handleEnter"
            @input="resizeInput"
          ></textarea>
          <button class="send-button" type="button" :disabled="!question.trim() || thinking" @click="sendQuestion">
            <Promotion />
          </button>
        </div>
        <div class="composer-foot">
          <span><kbd>Enter</kbd> 发送 · <kbd>Shift + Enter</kbd> 换行</span>
          <span>检索 {{ k }} 条片段</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { nextTick, ref } from 'vue'
import {
  ArrowDown,
  ArrowRight,
  Collection,
  Delete,
  DocumentCopy,
  InfoFilled,
  Promotion,
  MagicStick,
  User,
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import MarkdownIt from 'markdown-it'
import { api } from '../services/api'

defineProps({ collections: { type: Array, default: () => [] } })
const collectionModel = defineModel('collection', { type: String, default: '' })

const md = new MarkdownIt({ html: false, breaks: true, linkify: true })
const question = ref('')
const k = ref(5)
const messages = ref([])
const thinking = ref(false)
const messagesRef = ref(null)
const inputRef = ref(null)

const prompts = [
  '总结这个知识库的核心内容',
  '提炼最重要的三个结论',
  '有哪些值得注意的风险？',
  '帮我生成一份简明摘要',
]

const renderMarkdown = (value) => md.render(value || '')
const similarity = (distance) => Math.round((1 / (1 + Math.max(Number(distance) || 0, 0))) * 100)
const confidenceTone = (value) => value >= 0.75 ? 'high' : value >= 0.5 ? 'medium' : 'low'
const now = () => new Intl.DateTimeFormat('zh-CN', { hour: '2-digit', minute: '2-digit' }).format(new Date())

const scrollBottom = () => nextTick(() => {
  if (messagesRef.value) messagesRef.value.scrollTop = messagesRef.value.scrollHeight
})

const resizeInput = () => {
  const input = inputRef.value
  if (!input) return
  input.style.height = 'auto'
  input.style.height = `${Math.min(input.scrollHeight, 150)}px`
}

const usePrompt = (prompt) => {
  question.value = prompt
  nextTick(() => {
    inputRef.value?.focus()
    resizeInput()
  })
}

const handleEnter = (event) => {
  if (event.shiftKey) return
  event.preventDefault()
  sendQuestion()
}

const sendQuestion = async () => {
  const value = question.value.trim()
  if (!value || thinking.value) return
  if (!collectionModel.value) {
    ElMessage.warning('请先选择或输入知识库')
    return
  }

  messages.value.push({ id: crypto.randomUUID(), role: 'user', content: value, time: now() })
  question.value = ''
  thinking.value = true
  nextTick(resizeInput)
  scrollBottom()

  try {
    const { data } = await api.query({ question: value, collection_name: collectionModel.value, k: k.value })
    if (!data.success) throw new Error(data.message || '回答失败')
    messages.value.push({
      id: crypto.randomUUID(),
      role: 'assistant',
      content: data.answer,
      confidence: Number(data.confidence || 0),
      hasContext: Boolean(data.has_context),
      sources: data.sources || [],
      expanded: false,
      time: now(),
    })
  } catch (error) {
    messages.value.push({
      id: crypto.randomUUID(),
      role: 'assistant',
      content: api.messageFromError(error, error.message || '回答失败，请稍后重试'),
      error: true,
      time: now(),
    })
  } finally {
    thinking.value = false
    scrollBottom()
  }
}

const clearHistory = async () => {
  try {
    await ElMessageBox.confirm('确定清空当前页面中的全部对话吗？', '清空对话', {
      confirmButtonText: '确认清空',
      cancelButtonText: '保留对话',
      type: 'warning',
    })
    messages.value = []
  } catch {
    // 用户取消
  }
}
</script>
