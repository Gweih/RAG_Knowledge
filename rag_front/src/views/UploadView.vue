<template>
  <section class="upload-layout">
    <div class="upload-card panel-surface">
      <div class="panel-heading">
        <div>
          <span class="panel-kicker">DOCUMENT INGESTION</span>
          <h2>添加知识文档</h2>
          <p>上传后将自动解析、切分并写入所选知识库。</p>
        </div>
        <div class="format-badges">
          <span v-for="format in formats" :key="format">{{ format }}</span>
        </div>
      </div>

      <el-upload
        ref="uploadRef"
        class="purple-uploader"
        drag
        multiple
        action="#"
        :auto-upload="false"
        :show-file-list="false"
        :accept="formats.map((item) => `.${item.toLowerCase()}`).join(',')"
        :on-change="handleChange"
      >
        <div class="upload-illustration">
          <span class="upload-ring ring-one"></span>
          <span class="upload-ring ring-two"></span>
          <UploadFilled />
        </div>
        <h3>拖拽文件到这里，或点击选择</h3>
        <p>支持一次选择多个文件，单个文件将依次完成解析入库</p>
        <span class="choose-file">选择文件</span>
      </el-upload>

      <div v-if="files.length" class="upload-queue">
        <div class="queue-head">
          <strong>上传队列</strong>
          <button v-if="!uploading" type="button" @click="clearFiles">清空全部</button>
        </div>
        <TransitionGroup name="list-rise" tag="div" class="queue-list">
          <article v-for="item in files" :key="item.uid" class="queue-item">
            <span class="file-type">{{ extensionOf(item.name) }}</span>
            <div class="file-info">
              <div><strong>{{ item.name }}</strong><span>{{ sizeOf(item.size) }}</span></div>
              <el-progress
                v-if="item.status !== 'ready'"
                :percentage="item.progress"
                :status="item.status === 'error' ? 'exception' : item.status === 'success' ? 'success' : ''"
                :stroke-width="5"
              />
              <small v-else>等待上传</small>
              <small v-if="item.message" :class="item.status">{{ item.message }}</small>
            </div>
            <button v-if="!uploading && item.status === 'ready'" class="remove-file" type="button" @click="removeFile(item.uid)">
              <Close />
            </button>
            <CircleCheckFilled v-else-if="item.status === 'success'" class="file-success" />
          </article>
        </TransitionGroup>
      </div>
    </div>

    <aside class="upload-settings panel-surface">
      <div class="side-heading">
        <span class="side-icon"><Setting /></span>
        <div><strong>入库设置</strong><small>设置目标和切分策略</small></div>
      </div>

      <label class="field-label">目标知识库</label>
      <el-select
        v-model="collectionModel"
        filterable
        allow-create
        default-first-option
        placeholder="选择或创建知识库"
      >
        <el-option v-for="name in collections" :key="name" :label="name" :value="name" />
      </el-select>
      <p class="field-help">直接输入新名称即可创建新的知识库。</p>

      <button type="button" class="advanced-toggle" @click="showAdvanced = !showAdvanced">
        <span><Operation /> 高级切分设置</span>
        <ArrowDown :class="{ rotated: showAdvanced }" />
      </button>

      <Transition name="source-expand">
        <div v-if="showAdvanced" class="advanced-settings">
          <label class="field-label with-value"><span>片段大小</span><b>{{ chunkSize }}</b></label>
          <el-slider v-model="chunkSize" :min="200" :max="1500" :step="50" :show-tooltip="false" />
          <label class="field-label with-value"><span>重叠字符</span><b>{{ chunkOverlap }}</b></label>
          <el-slider v-model="chunkOverlap" :min="0" :max="Math.min(300, chunkSize - 1)" :step="10" :show-tooltip="false" />
          <div class="setting-note compact"><InfoFilled /><p>适当重叠可保留段落上下文，默认参数适合多数文档。</p></div>
        </div>
      </Transition>

      <div class="upload-summary">
        <span>待上传</span>
        <strong>{{ readyCount }} 个文件</strong>
      </div>

      <el-button class="primary-action" :loading="uploading" :disabled="!readyCount" @click="startUpload">
        <el-icon v-if="!uploading"><Upload /></el-icon>
        {{ uploading ? '正在解析入库…' : '开始上传并入库' }}
      </el-button>
    </aside>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'
import {
  ArrowDown,
  CircleCheckFilled,
  Close,
  InfoFilled,
  Operation,
  Setting,
  Upload,
  UploadFilled,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { api } from '../services/api'

const props = defineProps({ collections: { type: Array, default: () => [] } })
const emit = defineEmits(['collections-changed'])
const collectionModel = defineModel('collection', { type: String, default: '' })

const formats = ['TXT', 'CSV', 'PDF', 'DOCX', 'XLSX', 'MD']
const allowed = new Set(formats.map((item) => item.toLowerCase()))
const files = ref([])
const uploadRef = ref(null)
const uploading = ref(false)
const showAdvanced = ref(false)
const chunkSize = ref(500)
const chunkOverlap = ref(50)

const readyCount = computed(() => files.value.filter((item) => item.status === 'ready').length)
const extensionOf = (name) => (name.split('.').pop() || 'FILE').toUpperCase()
const sizeOf = (bytes) => bytes < 1024 * 1024 ? `${(bytes / 1024).toFixed(1)} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`

const handleChange = (file) => {
  const extension = extensionOf(file.name).toLowerCase()
  if (!allowed.has(extension)) {
    ElMessage.warning(`${file.name} 的格式不受支持`)
    return
  }
  if (files.value.some((item) => item.uid === file.uid)) return
  files.value.push({
    uid: file.uid,
    name: file.name,
    size: file.size,
    raw: file.raw,
    status: 'ready',
    progress: 0,
    message: '',
  })
}

const removeFile = (uid) => { files.value = files.value.filter((item) => item.uid !== uid) }
const clearFiles = () => {
  files.value = []
  uploadRef.value?.clearFiles()
}

const startUpload = async () => {
  if (!collectionModel.value?.trim()) {
    ElMessage.warning('请先选择或输入目标知识库')
    return
  }
  if (chunkOverlap.value >= chunkSize.value) {
    ElMessage.warning('重叠字符必须小于片段大小')
    return
  }

  uploading.value = true
  let succeeded = 0
  for (const item of files.value.filter((file) => file.status === 'ready')) {
    item.status = 'uploading'
    item.progress = 5
    item.message = '正在上传并解析…'
    const formData = new FormData()
    formData.append('file', item.raw)
    formData.append('collection_name', collectionModel.value.trim())
    formData.append('chunk_size', String(chunkSize.value))
    formData.append('chunk_overlap', String(chunkOverlap.value))

    try {
      const { data } = await api.upload(formData, (event) => {
        if (event.total) item.progress = Math.min(85, Math.round((event.loaded / event.total) * 80))
      })
      if (!data.success) throw new Error(data.message || '上传失败')
      item.status = 'success'
      item.progress = 100
      item.message = `已入库 · ${data.chunks} 个内容片段`
      succeeded += 1
    } catch (error) {
      item.status = 'error'
      item.progress = 100
      item.message = api.messageFromError(error, error.message || '上传失败')
    }
  }
  uploading.value = false
  if (succeeded) {
    ElMessage.success(`${succeeded} 个文件已成功写入知识库`)
    emit('collections-changed')
  }
}
</script>
