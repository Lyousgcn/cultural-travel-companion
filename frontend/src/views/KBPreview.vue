<template>
  <div class="p-8 max-w-6xl mx-auto">
    <div class="flex items-center space-x-4 mb-8">
      <el-button :icon="ArrowLeft" circle @click="$router.back()" />
      <div>
        <h2 class="text-2xl font-bold text-gray-900">知识预览与上传</h2>
        <p class="text-gray-500 mt-1">上传文档并配置解析参数，预览已索引的内容</p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Upload Section -->
      <div class="lg:col-span-1 space-y-6">
        <div class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm">
          <h3 class="text-lg font-bold text-gray-800 mb-4">上传新文档</h3>
          <el-upload
            class="upload-demo"
            drag
            action="#"
            :auto-upload="false"
            :on-change="handleFileChange"
            multiple
          >
            <div class="flex flex-col items-center">
              <UploadCloud class="w-10 h-10 text-indigo-400 mb-2" />
              <div class="text-sm text-gray-500 text-center">
                点击或拖拽文件到此处上传<br>支持 PDF, Markdown, Word, PPT, 图片
              </div>
            </div>
          </el-upload>

          <div class="mt-6 space-y-4">
            <div>
              <div class="flex justify-between text-xs text-gray-500 mb-1">
                <span>文本切块大小</span>
                <span>{{ uploadParams.chunk_size }}</span>
              </div>
              <el-slider v-model="uploadParams.chunk_size" :min="100" :max="2000" :step="100" size="small" />
            </div>
            <div>
              <div class="flex justify-between text-xs text-gray-500 mb-1">
                <span>重叠大小</span>
                <span>{{ uploadParams.chunk_overlap }}</span>
              </div>
              <el-slider v-model="uploadParams.chunk_overlap" :min="0" :max="500" :step="10" size="small" />
            </div>
            <el-button type="primary" class="w-full !rounded-xl" :loading="uploading" @click="handleUpload">
              开始上传并解析
            </el-button>
          </div>
        </div>
      </div>

      <!-- Document List Section -->
      <div class="lg:col-span-2">
        <div class="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <el-table :data="documents" style="width: 100%" v-loading="loading">
            <el-table-column prop="filename" label="文件名" min-width="200">
              <template #default="{ row }">
                <div class="flex items-center space-x-3">
                  <FileText class="w-4 h-4 text-gray-400" />
                  <span class="text-sm font-medium">{{ row.filename }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">
                  {{ row.status === 'completed' ? '已完成' : row.status === 'processing' ? '处理中' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="上传时间" width="180">
              <template #default="{ row }">
                <span class="text-xs text-gray-400">{{ formatDate(row.created_at) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100" align="right">
              <template #default="{ row }">
                <el-button link type="danger" :icon="Trash2" @click="deleteDoc(row.id)" />
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, UploadCloud, FileText, Trash2 } from 'lucide-vue-next'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const kbId = route.params.id
const documents = ref<any[]>([])
const loading = ref(false)
const uploading = ref(false)
const selectedFile = ref<any>(null)

const uploadParams = ref({
  chunk_size: 500,
  chunk_overlap: 50
})

const fetchDocuments = async () => {
  loading.value = true
  try {
    const res = await axios.get(`/api/v1/kb/${kbId}/documents`, {
      headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
    })
    documents.value = res.data
  } finally {
    loading.value = false
  }
}

const handleFileChange = (file: any) => {
  selectedFile.value = file.raw
}

const handleUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', selectedFile.value)
  formData.append('chunk_size', uploadParams.value.chunk_size.toString())
  formData.append('chunk_overlap', uploadParams.value.chunk_overlap.toString())

  try {
    await axios.post(`/api/v1/kb/${kbId}/upload`, formData, {
      headers: { 
        'Content-Type': 'multipart/form-data',
        Authorization: `Bearer ${localStorage.getItem('token')}` 
      }
    })
    ElMessage.success('上传成功，正在后台解析')
    selectedFile.value = null
    fetchDocuments()
  } catch (error) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const deleteDoc = async (id: number) => {
  await axios.delete(`/api/v1/kb/documents/${id}`, {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  ElMessage.success('删除成功')
  fetchDocuments()
}

const getStatusType = (status: string) => {
  if (status === 'completed') return 'success'
  if (status === 'processing') return 'warning'
  return 'danger'
}

const formatDate = (date: string) => {
  return new Date(date).toLocaleString()
}

onMounted(fetchDocuments)
</script>
