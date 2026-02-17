<template>
  <div class="h-full flex bg-white">
    <aside class="w-64 border-r border-slate-100 bg-slate-50/80 flex flex-col">
      <div class="px-4 pt-4 pb-2 border-b border-slate-100">
        <p class="text-xs font-medium text-slate-700">会话记录</p>
        <p class="text-[11px] text-slate-400 mt-0.5">仅展示历史对话</p>
      </div>
      <div class="flex-1 overflow-y-auto px-2 pb-3 pt-2 soft-scrollbar">
        <div
          v-for="session in sessions"
          :key="session.id"
          @click="selectSession(session)"
          class="group flex items-center justify-between px-3 py-2 rounded-2xl cursor-pointer transition-colors duration-150"
          :class="[
            currentSession?.id === session.id
              ? 'bg-slate-900 text-slate-50'
              : 'text-slate-700 hover:bg-slate-100'
          ]"
        >
          <div class="flex items-center gap-2 truncate">
            <div
              class="w-7 h-7 rounded-lg border border-slate-300 flex items-center justify-center flex-shrink-0"
            >
              <MessageSquare class="w-3.5 h-3.5" />
            </div>
            <span class="text-xs font-medium truncate">{{ session.title }}</span>
          </div>
          <el-popconfirm title="确定删除吗？" @confirm="deleteSession(session.id)">
            <template #reference>
              <button
                @click.stop
                class="opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-red-500 transition-colors duration-150 rounded-full"
              >
                <Trash2 class="w-3.5 h-3.5" />
              </button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </aside>

    <div class="flex-1 flex flex-col">
      <div class="flex-1 flex justify-center px-4">
        <div class="w-full max-w-3xl flex flex-col">
          <div
            v-if="messages.length === 0 && !streamingContent"
            class="pt-10 pb-8 text-center"
          >
            <h1 class="text-2xl font-semibold mb-3">有什么可以帮忙的？</h1>
            <p class="text-sm text-slate-400">
              问问题，尽管问，一切基于你的文旅知识库
            </p>
          </div>

          <div
            v-else
            ref="messageContainer"
            class="flex-1 overflow-y-auto py-6 soft-scrollbar"
          >
            <transition-group name="msg-fade" tag="div" class="space-y-6">
              <div
                v-for="(msg, index) in messages"
                :key="index"
                :class="['flex', msg.role === 'user' ? 'justify-end' : 'justify-start']"
              >
                <div
                  :class="[
                    'max-w-[80%] px-4 py-3.5 rounded-2xl text-sm leading-relaxed whitespace-pre-wrap',
                    msg.role === 'user'
                      ? 'bg-slate-900 text-white'
                      : 'bg-slate-100 text-slate-900'
                  ]"
                >
                  {{ msg.content }}
                </div>
              </div>
            </transition-group>
            <div v-if="streamingContent" class="mt-4 flex justify-start">
              <div
                class="max-w-[80%] px-4 py-3.5 rounded-2xl bg-slate-100 text-slate-900 text-sm leading-relaxed whitespace-pre-wrap"
              >
                {{ streamingContent }}
              </div>
            </div>
          </div>

          <div class="pb-8 pt-4">
            <div class="mb-3 flex items-center justify-between text-xs text-slate-400">
              <div class="flex items-center gap-2">
                <el-button text size="small" @click="kbDialogVisible = true">
                  选择知识库
                </el-button>
                <el-button text size="small" @click="paramDialogVisible = true">
                  推理参数
                </el-button>
              </div>
              <div class="flex items-center gap-2">
                <span
                  v-if="currentSession"
                  class="text-[11px] text-slate-400 truncate max-w-[140px]"
                >
                  当前对话：{{ currentSession.title }}
                </span>
                <el-button text size="small" :icon="Plus" @click="createNewSession">
                  新建对话
                </el-button>
              </div>
            </div>

            <div
              class="border border-slate-200 rounded-3xl shadow-sm bg-white px-4 py-3 flex items-end gap-3"
            >
              <el-input
                v-model="inputMsg"
                type="textarea"
                :rows="1"
                placeholder="输入您的问题..."
                class="flex-1 !border-0 !shadow-none"
                @keydown.enter.prevent="handleSend"
                :disabled="loading"
              />
              <el-button
                type="primary"
                class="!h-9 !w-9 !rounded-full !flex items-center justify-center p-0"
                :loading="loading"
                @click="handleSend"
              >
                <Send class="w-4 h-4" />
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <el-dialog v-model="kbDialogVisible" title="选择知识库" width="480px">
        <el-select
          v-model="selectedKbs"
          multiple
          collapse-tags
          placeholder="选择知识库"
          class="w-full"
        >
          <el-option v-for="kb in kbs" :key="kb.id" :label="kb.name" :value="kb.id" />
        </el-select>
      </el-dialog>

      <el-dialog v-model="paramDialogVisible" title="推理参数" width="520px">
        <div class="space-y-4 p-1">
          <div>
            <div class="text-xs text-gray-500 mb-1">模型选择</div>
            <el-select v-model="params.model" size="small" class="w-full">
              <el-option label="qwen-max" value="qwen-max" />
              <el-option label="qwen-plus" value="qwen-plus" />
              <el-option label="qwen-turbo" value="qwen-turbo" />
            </el-select>
          </div>
          <div>
            <div class="flex justify-between text-xs text-gray-500 mb-1">
              <span>温度 (Temperature)</span>
              <span>{{ params.temperature }}</span>
            </div>
            <el-slider v-model="params.temperature" :min="0" :max="2" :step="0.1" size="small" />
          </div>
          <div>
            <div class="flex justify-between text-xs text-gray-500 mb-1">
              <span>TopP</span>
              <span>{{ params.topP }}</span>
            </div>
            <el-slider v-model="params.topP" :min="0" :max="1" :step="0.1" size="small" />
          </div>
          <div>
            <div class="flex justify-between text-xs text-gray-500 mb-1">
              <span>历史轮数</span>
              <span>{{ params.history_len }}</span>
            </div>
            <el-slider v-model="params.history_len" :min="0" :max="20" :step="1" size="small" />
          </div>
        </div>
      </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { Plus, MessageSquare, Trash2, Send, Settings } from 'lucide-vue-next'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const sessions = ref<any[]>([])
const currentSession = ref<any>(null)
const messages = ref<any[]>([])
const kbs = ref<any[]>([])
const selectedKbs = ref<number[]>([])
const inputMsg = ref('')
const loading = ref(false)
const streamingContent = ref('')
const messageContainer = ref<HTMLElement | null>(null)

const kbDialogVisible = ref(false)
const paramDialogVisible = ref(false)

const params = ref({
  model: 'qwen-max',
  temperature: 0.7,
  topP: 0.8,
  max_tokens: 1500,
  history_len: 5
})

const scrollToBottom = () => {
  nextTick(() => {
    if (messageContainer.value) {
      messageContainer.value.scrollTop = messageContainer.value.scrollHeight
    }
  })
}

const fetchSessions = async () => {
  const res = await axios.get('/api/v1/chat/sessions', {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  sessions.value = res.data
}

const fetchKbs = async () => {
  const res = await axios.get('/api/v1/kb/', {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  kbs.value = res.data
}

const createNewSession = async () => {
  const res = await axios.post('/api/v1/chat/sessions', { title: '新对话' }, {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  sessions.value.unshift(res.data)
  selectSession(res.data)
}

const deleteSession = async (id: number) => {
  await axios.delete(`/api/v1/chat/sessions/${id}`, {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  sessions.value = sessions.value.filter(s => s.id !== id)
  if (currentSession.value?.id === id) {
    currentSession.value = null
    messages.value = []
  }
}

const selectSession = async (session: any) => {
  currentSession.value = session
  const res = await axios.get(`/api/v1/chat/sessions/${session.id}/messages`, {
    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
  })
  messages.value = res.data
  scrollToBottom()
}

const handleSend = async () => {
  if (!inputMsg.value.trim() || !currentSession.value || loading.value) return
  if (selectedKbs.value.length === 0) {
    ElMessage.warning('请先选择知识库')
    return
  }

  const userQuery = inputMsg.value
  messages.value.push({ role: 'user', content: userQuery })
  inputMsg.value = ''
  loading.value = true
  streamingContent.value = ''
  scrollToBottom()

  try {
    const response = await fetch(`/api/v1/chat/sessions/${currentSession.value.id}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify({
        kb_ids: selectedKbs.value,
        content: userQuery,
        ...params.value
      })
    })

    const reader = response.body?.getReader()
    if (!reader) return

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      const chunk = new TextDecoder().decode(value)
      streamingContent.value += chunk
      scrollToBottom()
    }

    messages.value.push({ role: 'assistant', content: streamingContent.value })
    streamingContent.value = ''
  } catch (error) {
    ElMessage.error('对话出错，请稍后重试')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchSessions()
  fetchKbs()
})
</script>
