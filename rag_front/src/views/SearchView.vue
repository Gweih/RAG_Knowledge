<template>
  <section class="search-page panel-surface">
    <div class="search-hero">
      <div class="search-glow"></div>
      <span class="search-icon"><Search /></span>
      <span class="panel-kicker">SEMANTIC SEARCH</span>
      <h2>搜索知识，而不只是关键词</h2>
      <p>使用向量相似度，从文档片段中找到与问题语义最接近的内容。</p>

      <form class="semantic-search" @submit.prevent="runSearch">
        <Search />
        <input v-model="query" placeholder="输入关键词、问题或一段描述…" />
        <button type="submit" :disabled="!query.trim() || searching">
          <Loading v-if="searching" class="spinning" />
          <span>{{ searching ? '搜索中' : '开始搜索' }}</span>
        </button>
      </form>

      <div class="search-controls">
        <div>
          <label>搜索范围</label>
          <el-select v-model="collectionModel" filterable allow-create placeholder="选择知识库">
            <el-option v-for="name in collections" :key="name" :label="name" :value="name" />
          </el-select>
        </div>
        <div class="result-count-control">
          <label>返回数量 <b>{{ k }}</b></label>
          <el-slider v-model="k" :min="1" :max="20" :show-tooltip="false" />
        </div>
      </div>
    </div>

    <div v-if="hasSearched" class="search-results">
      <div class="results-heading">
        <div>
          <span>搜索结果</span>
          <strong>“{{ lastQuery }}”</strong>
        </div>
        <span>找到 {{ results.length }} 个相关片段 · 距离越小越相关</span>
      </div>

      <div v-if="results.length" class="result-list">
        <TransitionGroup name="list-rise">
          <article v-for="(result, index) in results" :key="`${index}-${result.distance}`" class="result-card">
            <div class="result-rank">{{ String(index + 1).padStart(2, '0') }}</div>
            <div class="result-content">
              <div class="result-meta">
                <span><Document /> {{ result.metadata?.file_name || result.metadata?.source || '未知来源' }}</span>
                <span v-if="result.metadata?.file_type" class="type-tag">{{ result.metadata.file_type }}</span>
              </div>
              <p>{{ result.content }}</p>
            </div>
            <div class="score-ring" :style="{ '--score': `${similarity(result.distance) * 3.6}deg` }">
              <div><strong>{{ similarity(result.distance) }}%</strong><small>相似度</small></div>
            </div>
          </article>
        </TransitionGroup>
      </div>
      <el-empty v-else description="没有找到相关内容，请尝试更换关键词或知识库" />
    </div>

    <div v-else class="search-empty-state">
      <div class="empty-lines"><i></i><i></i><i></i></div>
      <strong>搜索结果将在这里呈现</strong>
      <span>每条结果都会标明来源文件、内容片段和相似度</span>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { Document, Loading, Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { api } from '../services/api'

defineProps({ collections: { type: Array, default: () => [] } })
const collectionModel = defineModel('collection', { type: String, default: '' })

const query = ref('')
const lastQuery = ref('')
const k = ref(8)
const results = ref([])
const searching = ref(false)
const hasSearched = ref(false)

const similarity = (distance) => Math.round((1 / (1 + Math.max(Number(distance) || 0, 0))) * 100)

const runSearch = async () => {
  const value = query.value.trim()
  if (!value || searching.value) return
  if (!collectionModel.value) {
    ElMessage.warning('请先选择要搜索的知识库')
    return
  }
  searching.value = true
  try {
    const { data } = await api.search({ query: value, collection_name: collectionModel.value, k: k.value })
    results.value = data.results || []
    lastQuery.value = value
    hasSearched.value = true
  } catch (error) {
    ElMessage.error(api.messageFromError(error, '搜索失败，请稍后重试'))
  } finally {
    searching.value = false
  }
}
</script>

