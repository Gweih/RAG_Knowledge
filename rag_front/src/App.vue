<template>
  <div class="app-shell">
    <div class="ambient ambient-one"></div>
    <div class="ambient ambient-two"></div>

    <header class="topbar">
      <button class="brand" type="button" @click="activePage = 'chat'">
        <span class="brand-mark"><MagicStick /></span>
        <span class="brand-copy">
          <strong>NEXUS</strong>
          <small>知识智能中台</small>
        </span>
      </button>

      <nav class="main-nav" aria-label="主导航">
        <button
          v-for="item in navItems"
          :key="item.key"
          type="button"
          :class="['nav-item', { active: activePage === item.key }]"
          @click="activePage = item.key"
        >
          <component :is="item.icon" />
          <span>{{ item.label }}</span>
        </button>
      </nav>

      <div class="topbar-actions">
        <button class="status-pill" type="button" @click="checkService">
          <span :class="['status-dot', serviceStatus]"></span>
          <span>{{ serviceText }}</span>
          <Refresh :class="{ spinning: checkingService }" />
        </button>
        <div class="avatar">KB</div>
      </div>
    </header>

    <main class="main-stage">
      <div class="context-bar">
        <div>
          <span class="eyebrow">{{ currentNav.eyebrow }}</span>
          <h1>{{ currentNav.title }}</h1>
        </div>
        <div class="context-actions">
          <label for="global-collection">当前知识库</label>
          <el-select
            id="global-collection"
            v-model="selectedCollection"
            class="collection-select"
            filterable
            allow-create
            default-first-option
            placeholder="选择或输入知识库"
          >
            <el-option
              v-for="name in collections"
              :key="name"
              :label="name"
              :value="name"
            />
          </el-select>
          <el-button class="icon-button" circle :loading="loadingCollections" @click="loadCollections">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </div>
      </div>

      <div class="page-slot">
        <Transition name="page-slide" mode="out-in">
          <KeepAlive :max="4">
            <component
              :is="currentNav.component"
              :key="activePage"
              v-model:collection="selectedCollection"
              :collections="collections"
              @navigate="activePage = $event"
              @collections-changed="loadCollections"
            />
          </KeepAlive>
        </Transition>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, markRaw, onMounted, ref, watch } from 'vue'
import {
  ChatDotRound,
  Collection,
  Files,
  Refresh,
  Search,
  MagicStick,
  UploadFilled,
} from '@element-plus/icons-vue'
import ChatView from './views/ChatView.vue'
import UploadView from './views/UploadView.vue'
import KnowledgeView from './views/KnowledgeView.vue'
import SearchView from './views/SearchView.vue'
import { api } from './services/api'

const navItems = [
  {
    key: 'chat',
    label: '智能问答',
    title: '智能问答',
    eyebrow: 'ASK YOUR KNOWLEDGE',
    icon: markRaw(ChatDotRound),
    component: markRaw(ChatView),
  },
  {
    key: 'upload',
    label: '文档上传',
    title: '文档上传',
    eyebrow: 'BUILD YOUR KNOWLEDGE',
    icon: markRaw(UploadFilled),
    component: markRaw(UploadView),
  },
  {
    key: 'knowledge',
    label: '知识库管理',
    title: '知识库管理',
    eyebrow: 'MANAGE YOUR LIBRARY',
    icon: markRaw(Files),
    component: markRaw(KnowledgeView),
  },
  {
    key: 'search',
    label: '内容搜索',
    title: '内容搜索',
    eyebrow: 'DISCOVER CONTEXT',
    icon: markRaw(Search),
    component: markRaw(SearchView),
  },
]

const activePage = ref('chat')
const collections = ref([])
const selectedCollection = ref(localStorage.getItem('nexus-collection') || 'my_knowledge_base')
const serviceStatus = ref('checking')
const checkingService = ref(false)
const loadingCollections = ref(false)

const currentNav = computed(() => navItems.find((item) => item.key === activePage.value) || navItems[0])
const serviceText = computed(() => ({
  online: '服务正常',
  offline: '服务不可用',
  checking: '正在检测',
}[serviceStatus.value]))

watch(selectedCollection, (value) => {
  if (value) localStorage.setItem('nexus-collection', value)
})

const checkService = async () => {
  checkingService.value = true
  serviceStatus.value = 'checking'
  try {
    await api.health()
    serviceStatus.value = 'online'
  } catch {
    serviceStatus.value = 'offline'
  } finally {
    checkingService.value = false
  }
}

const loadCollections = async () => {
  loadingCollections.value = true
  try {
    const { data } = await api.collections()
    collections.value = data.collections || []
    if (!selectedCollection.value && collections.value.length) {
      selectedCollection.value = collections.value[0]
    }
  } catch {
    collections.value = []
  } finally {
    loadingCollections.value = false
  }
}

onMounted(() => {
  checkService()
  loadCollections()
})
</script>
