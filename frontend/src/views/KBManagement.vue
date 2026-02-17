<template>
  <div class="p-8 max-w-6xl mx-auto">
    <div class="flex items-center justify-between mb-8">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">知识库管理</h2>
        <p class="text-gray-500 mt-1">管理您的多模态知识库，支持上传 PDF、Markdown、文档等</p>
      </div>
      <el-button type="primary" :icon="Plus" class="!rounded-xl" @click="showCreateDialog = true">
        创建知识库
      </el-button>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div 
        v-for="kb in kbs" 
        :key="kb.id"
        class="bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition group"
      >
        <div class="p-6">
          <div class="flex items-start justify-between">
            <div class="w-12 h-12 bg-indigo-50 rounded-xl flex items-center justify-center text-indigo-600 mb-4">
              <Library class="w-6 h-6" />
            </div>
            <div class="flex space-x-1">
              <el-button link :icon="Edit2" @click="handleEdit(kb)"></el-button>
              <el-popconfirm title="确定删除吗？" @confirm="handleDelete(kb.id)">
                <template #reference>
                  <el-button link type="danger" :icon="Trash2"></el-button>
                </template>
              </el-popconfirm>
            </div>
          </div>
          <h3 class="text-lg font-bold text-gray-800 mb-2 group-hover:text-indigo-600 transition">{{ kb.name }}</h3>
          <p class="text-sm text-gray-500 line-clamp-2 mb-6 h-10">{{ kb.description || '暂无描述' }}</p>
          
          <div class="flex items-center justify-between pt-4 border-t">
            <span class="text-xs text-gray-400">创建于 {{ formatDate(kb.created_at) }}</span>
            <el-button type="primary" plain size="small" class="!rounded-lg" @click="$router.push(`/kb/${kb.id}`)">
              进入管理
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="showCreateDialog" :title="editingKb ? '编辑知识库' : '创建知识库'" width="400px" custom-class="!rounded-2xl">
      <el-form :model="kbForm" label-position="top">
        <el-form-item label="名称">
          <el-input v-model="kbForm.name" placeholder="请输入知识库名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="kbForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="flex space-x-3 justify-end">
          <el-button @click="showCreateDialog = false" class="!rounded-lg">取消</el-button>
          <el-button type="primary" @click="submitKb" :loading="loading" class="!rounded-lg">确定</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Plus, Library, Trash2, Edit2 } from 'lucide-vue-next'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const kbs = ref<any[]>([])
const showCreateDialog = ref(false)
const loading = ref(false)
const editingKb = ref<any>(null)
const kbForm = ref({ name: '', description: '' })

const fetchKbs = async () => {
  const res = await axios.get('/api/v1/kb/', {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  kbs.value = res.data
}

const submitKb = async () => {
  if (!kbForm.value.name) return
  loading.value = true
  try {
    if (editingKb.value) {
      // Edit logic if needed
    } else {
      await axios.post('/api/v1/kb/', kbForm.value, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
      })
    }
    ElMessage.success('操作成功')
    showCreateDialog.value = false
    kbForm.value = { name: '', description: '' }
    fetchKbs()
  } catch (error) {
    ElMessage.error('操作失败')
  } finally {
    loading.value = false
  }
}

const handleDelete = async (id: number) => {
  // Delete logic
  fetchKbs()
}

const handleEdit = (kb: any) => {
  editingKb.value = kb
  kbForm.value = { name: kb.name, description: kb.description }
  showCreateDialog.value = true
}

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString()
}

onMounted(fetchKbs)
</script>
