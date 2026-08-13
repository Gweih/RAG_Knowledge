<template>
  <section class="knowledge-page">
    <div class="stats-grid">
      <article class="stat-card panel-surface delay-1">
        <span class="stat-icon purple"><Collection /></span>
        <div><small>知识库</small><strong>{{ mergedCollections.length }}</strong><span>个集合空间</span></div>
      </article>
      <article class="stat-card panel-surface delay-2">
        <span class="stat-icon blue"><Document /></span>
        <div><small>文档总数</small><strong>{{ totals.documents }}</strong><span>份已入库文档</span></div>
      </article>
      <article class="stat-card panel-surface delay-3">
        <span class="stat-icon pink"><DataAnalysis /></span>
        <div><small>内容片段</small><strong>{{ totals.chunks }}</strong><span>个可检索片段</span></div>
      </article>
      <article class="stat-card panel-surface delay-4">
        <span class="stat-icon green"><CircleCheck /></span>
        <div><small>数据来源</small><strong class="status-word">Milvus</strong><span>通过后端接口实时读取</span></div>
      </article>
    </div>

    <div class="library-panel panel-surface">
      <div class="library-toolbar">
        <div>
          <span class="panel-kicker">KNOWLEDGE LIBRARY</span>
          <h2>全部知识库</h2>
        </div>
        <div class="toolbar-actions">
          <el-input v-model="filter" clearable placeholder="搜索知识库或文档">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-button :loading="loading" @click="loadData"><el-icon><Refresh /></el-icon>刷新</el-button>
          <el-button class="primary-action small" @click="$emit('navigate', 'upload')"><el-icon><Plus /></el-icon>添加文档</el-button>
        </div>
      </div>

      <div v-if="loading" class="library-skeleton">
        <el-skeleton v-for="i in 3" :key="i" animated :rows="2" />
      </div>

      <div v-else-if="filteredCollections.length" class="collection-list">
        <article v-for="item in filteredCollections" :key="item.collection_name" class="collection-row">
          <button class="collection-summary" type="button" @click="toggleCollection(item)">
            <span class="collection-folder"><FolderOpened /></span>
            <span class="collection-title">
              <strong>{{ item.collection_name }}</strong>
              <small>最近更新 {{ latestUpload(item) }}</small>
            </span>
            <span class="metric"><b>{{ item.document_count }}</b><small>文档</small></span>
            <span class="metric"><b>{{ item.total_chunks }}</b><small>片段</small></span>
            <span class="collection-state">{{ item.document_count ? '可用' : '空集合' }}</span>
            <ArrowDown :class="['expand-icon', { rotated: expanded.has(item.collection_name) }]" />
          </button>

          <Transition name="source-expand">
            <div v-if="expanded.has(item.collection_name)" class="collection-detail">
              <div class="detail-strip">
                <span><Coin /> {{ detailText(item.collection_name) }}</span>
                <div>
                  <button type="button" @click="openSearch(item.collection_name)"><Search />搜索内容</button>
                  <button type="button" @click="openUpload(item.collection_name)"><Upload />上传文档</button>
                  <button type="button" class="warning-action" @click="clearCollection(item)"><DeleteFilled />清空</button>
                  <button type="button" class="danger-action" @click="deleteCollection(item)"><Delete />删除</button>
                </div>
              </div>
              <div v-if="item.documents.length" class="document-table-wrap">
                <table class="document-table">
                  <thead><tr><th>文档名称</th><th>内容片段</th><th>上传时间</th><th>状态</th></tr></thead>
                  <tbody>
                    <tr v-for="document in item.documents" :key="`${document.file_name}-${document.upload_time}`">
                      <td><span class="doc-type">{{ extensionOf(document.file_name) }}</span><strong>{{ document.file_name }}</strong></td>
                      <td>{{ document.chunks }}</td>
                      <td>{{ document.upload_time }}</td>
                      <td><span class="ready-tag">已入库</span></td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div v-else class="empty-collection"><DocumentRemove /><span>这个知识库中还没有文档</span></div>
            </div>
          </Transition>
        </article>
      </div>

      <el-empty v-else description="暂未找到知识库">
        <el-button class="primary-action small" @click="$emit('navigate', 'upload')">上传第一份文档</el-button>
      </el-empty>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import {
  ArrowDown,
  CircleCheck,
  Collection,
  DataAnalysis,
  Coin,
  Delete,
  DeleteFilled,
  Document,
  DocumentRemove,
  FolderOpened,
  Plus,
  Refresh,
  Search,
  Upload,
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../services/api'

const props = defineProps({ collections: { type: Array, default: () => [] } })
const emit = defineEmits(['navigate', 'collections-changed'])
const collectionModel = defineModel('collection', { type: String, default: '' })

const summaries = ref([])
const details = reactive({})
const expanded = reactive(new Set())
const filter = ref('')
const loading = ref(false)

const mergedCollections = computed(() => {
  const map = new Map(summaries.value.map((item) => [item.collection_name, {
    collection_name: item.collection_name,
    document_count: Number(item.document_count || 0),
    total_chunks: Number(item.total_chunks || 0),
    documents: item.documents || [],
  }]))
  props.collections.forEach((name) => {
    if (!map.has(name)) map.set(name, { collection_name: name, document_count: 0, total_chunks: 0, documents: [] })
  })
  return [...map.values()]
})

const totals = computed(() => mergedCollections.value.reduce((sum, item) => ({
  documents: sum.documents + item.document_count,
  chunks: sum.chunks + item.total_chunks,
}), { documents: 0, chunks: 0 }))

const filteredCollections = computed(() => {
  const value = filter.value.trim().toLowerCase()
  if (!value) return mergedCollections.value
  return mergedCollections.value.filter((item) =>
    item.collection_name.toLowerCase().includes(value) ||
    item.documents.some((doc) => doc.file_name.toLowerCase().includes(value)))
})

const extensionOf = (name) => (name.split('.').pop() || 'DOC').toUpperCase()
const latestUpload = (item) => item.documents.map((doc) => doc.upload_time).sort().at(-1) || '暂无记录'
const detailText = (name) => {
  const info = details[name]
  if (!info) return '正在读取集合详情…'
  return info.exists ? `Milvus ${info.milvus_host}:${info.milvus_port} · ${info.document_count} 条向量记录` : '集合尚未创建'
}

const loadData = async () => {
  loading.value = true
  try {
    const { data } = await api.collectionSummary()
    summaries.value = data.collections || []
  } catch (error) {
    ElMessage.error(api.messageFromError(error, '知识库列表加载失败'))
  } finally {
    loading.value = false
  }
}

const toggleCollection = async (item) => {
  const name = item.collection_name
  if (expanded.has(name)) {
    expanded.delete(name)
    return
  }
  expanded.add(name)
  if (!details[name]) {
    try {
      const { data } = await api.collectionInfo(name)
      details[name] = data.info
    } catch {
      details[name] = { exists: false }
    }
  }
}

const openSearch = (name) => { collectionModel.value = name; emit('navigate', 'search') }
const openUpload = (name) => { collectionModel.value = name; emit('navigate', 'upload') }

const clearCollection = async (item) => {
  try {
    await ElMessageBox.confirm(
      `将清空“${item.collection_name}”中的 ${item.total_chunks} 个内容片段，集合结构会保留。`,
      '确认清空知识库',
      { confirmButtonText: '确认清空', cancelButtonText: '取消', type: 'warning', confirmButtonClass: 'purple-confirm' },
    )
    await api.clearCollection(item.collection_name)
    ElMessage.success('知识库内容已清空')
    delete details[item.collection_name]
    await loadData()
    emit('collections-changed')
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(api.messageFromError(error, '清空失败'))
  }
}

const deleteCollection = async (item) => {
  try {
    await ElMessageBox.confirm(
      `删除后“${item.collection_name}”及其中全部数据都无法恢复。`,
      '永久删除知识库？',
      { confirmButtonText: '永久删除', cancelButtonText: '取消', type: 'error', confirmButtonClass: 'danger-confirm' },
    )
    await api.deleteCollection(item.collection_name)
    ElMessage.success('知识库已删除')
    expanded.delete(item.collection_name)
    await loadData()
    emit('collections-changed')
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') ElMessage.error(api.messageFromError(error, '删除失败'))
  }
}

onMounted(loadData)
</script>
