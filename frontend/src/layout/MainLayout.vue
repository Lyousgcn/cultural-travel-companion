<template>
  <div class="flex h-screen bg-transparent">
    <div class="flex-1 m-4 rounded-3xl shadow-[0_18px_60px_rgba(15,23,42,0.08)] overflow-hidden flex bg-white/70 backdrop-blur-2xl border border-slate-100">
      <aside class="w-72 border-r border-slate-100 flex flex-col glass-panel">
        <div class="p-6 border-b border-slate-100 flex items-center space-x-3">
          <div class="w-10 h-10 rounded-2xl bg-gradient-to-br from-indigo-500 via-sky-500 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-400/40">
            <span class="text-white text-xl font-extrabold tracking-tight">QA</span>
          </div>
          <div class="flex flex-col">
            <h1 class="text-base font-semibold text-slate-900">文旅智能问答</h1>
            <p class="text-xs text-slate-400">年轻人的城市探索助手</p>
          </div>
        </div>
        
        <nav class="flex-1 p-4 space-y-2 overflow-y-auto soft-scrollbar">
          <router-link 
            v-for="item in navItems" 
            :key="item.path"
            :to="item.path"
            class="relative flex items-center gap-3 px-4 py-3 rounded-2xl transition-all duration-200 group"
            :class="[
              $route.path === item.path 
                ? 'bg-indigo-500/10 text-indigo-600 shadow-sm shadow-indigo-500/10' 
                : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
            ]"
          >
            <div class="flex items-center gap-3">
              <div class="w-8 h-8 rounded-2xl bg-indigo-500/10 flex items-center justify-center text-indigo-500 group-hover:bg-indigo-500 group-hover:text-white transition-colors duration-200">
                <component :is="item.icon" class="w-4 h-4" />
              </div>
              <span class="text-sm font-medium tracking-wide">{{ item.name }}</span>
            </div>
            <span
              class="absolute inset-y-2 left-1 w-1 rounded-full bg-gradient-to-b from-indigo-500 to-sky-500 opacity-0 group-hover:opacity-60 transition-opacity duration-200"
              :class="[$route.path === item.path ? 'opacity-100' : '']"
            />
          </router-link>
        </nav>
        
        <div class="p-4 border-t border-slate-100">
          <div class="flex items-center justify-between px-4 py-2.5 bg-slate-50/80 rounded-2xl">
            <div class="flex items-center space-x-3 overflow-hidden">
              <div class="w-9 h-9 bg-gradient-to-br from-indigo-500 to-sky-500 rounded-2xl flex items-center justify-center flex-shrink-0 text-white text-xs font-semibold">
                {{ username.charAt(0).toUpperCase() }}
              </div>
              <div class="flex flex-col">
                <span class="text-xs font-medium text-slate-800 truncate max-w-[140px]">{{ username }}</span>
                <span class="text-[11px] text-slate-400">点击右侧退出当前账号</span>
              </div>
            </div>
            <button @click="handleLogout" class="text-slate-400 hover:text-red-500 transition-colors duration-150 p-2 rounded-full hover:bg-red-50">
              <LogOut class="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      <main class="flex-1 flex flex-col overflow-hidden bg-slate-50/70">
        <header class="h-16 px-8 flex items-center justify-between border-b border-slate-100 bg-white/80 backdrop-blur-xl">
          <div class="flex items-center gap-3">
            <span class="inline-flex h-8 items-center rounded-full bg-slate-100 px-3 text-[11px] font-medium tracking-wide text-slate-500">
              {{ currentRouteName || '页面' }}
            </span>
            <h2 class="text-lg font-semibold text-slate-900 tracking-tight">
              {{ currentRouteName || '文旅智能问答' }}
            </h2>
          </div>
          <div class="flex items-center space-x-3 text-xs text-slate-400">
            <span class="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-50 text-emerald-600">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              实时在线
            </span>
          </div>
        </header>
        
        <div class="flex-1 overflow-auto">
          <router-view v-slot="{ Component }">
            <transition name="fade" mode="out-in">
              <component :is="Component" />
            </transition>
          </router-view>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { MessageSquare, Library, LogOut } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const username = localStorage.getItem('username') || '用户'

const navItems = [
  { name: '对话中心', path: '/', icon: MessageSquare },
  { name: '知识库管理', path: '/kb', icon: Library },
]

const currentRouteName = computed(() => {
  const current = navItems.find(item => item.path === route.path)
  if (current) return current.name
  if (route.path.startsWith('/kb/')) return '知识预览'
  return ''
})

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  router.push('/login')
}
</script>
