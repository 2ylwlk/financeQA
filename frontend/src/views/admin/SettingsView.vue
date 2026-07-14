<template>
  <div class="p-8">
    <section>
      <div class="flex items-center gap-3 mb-6">
        <span class="material-symbols-outlined text-primary text-3xl">settings</span>
        <h3 class="text-xl font-bold">系统设置</h3>
      </div>

      <div class="space-y-6">
        <!-- 基本设置 -->
        <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-6">
          <h4 class="text-lg font-bold mb-4">基本设置</h4>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                平台名称
              </label>
              <input
                v-model="settings.platformName"
                type="text"
                class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
                placeholder="金融智学平台"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                平台描述
              </label>
              <textarea
                v-model="settings.platformDescription"
                rows="3"
                class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
                placeholder="智能金融知识学习平台"
              ></textarea>
            </div>
          </div>
        </div>

        <!-- AI 模型设置 -->
        <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-6">
          <h4 class="text-lg font-bold mb-4">AI 模型设置</h4>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                LLM 模型
              </label>
              <input
                v-model="settings.llmModel"
                type="text"
                class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
                placeholder="deepseek-v3.2"
                readonly
              />
              <p class="mt-2 text-xs text-slate-500">当前使用的大语言模型</p>
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                Embedding 模型
              </label>
              <input
                v-model="settings.embeddingModel"
                type="text"
                class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
                placeholder="text-embedding-v4"
                readonly
              />
              <p class="mt-2 text-xs text-slate-500">当前使用的词嵌入模型</p>
            </div>
          </div>
        </div>

        <!-- 知识库设置 -->
        <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-6">
          <h4 class="text-lg font-bold mb-4">知识库设置</h4>
          <div class="space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <p class="font-medium text-slate-700 dark:text-slate-300">自动向量化</p>
                <p class="text-sm text-slate-500">上传文档后自动进行向量化处理</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.autoVectorize" class="sr-only peer">
                <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
              </label>
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                检索数量 (Top K)
              </label>
              <input
                v-model.number="settings.retrievalTopK"
                type="number"
                min="1"
                max="10"
                class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              />
              <p class="mt-2 text-xs text-slate-500">RAG 检索时返回的文档数量</p>
            </div>
          </div>
        </div>

        <!-- 用户设置 -->
        <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-6">
          <h4 class="text-lg font-bold mb-4">用户设置</h4>
          <div class="space-y-4">
            <div class="flex items-center justify-between">
              <div>
                <p class="font-medium text-slate-700 dark:text-slate-300">允许用户注册</p>
                <p class="text-sm text-slate-500">开放用户自主注册功能</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.allowRegistration" class="sr-only peer">
                <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
              </label>
            </div>
            <div class="flex items-center justify-between">
              <div>
                <p class="font-medium text-slate-700 dark:text-slate-300">邮箱验证</p>
                <p class="text-sm text-slate-500">注册时需要验证邮箱</p>
              </div>
              <label class="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" v-model="settings.requireEmailVerification" class="sr-only peer">
                <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
              </label>
            </div>
          </div>
        </div>

        <!-- 保存按钮 -->
        <div class="flex justify-end gap-3">
          <button
            @click="resetSettings"
            class="px-6 py-3 bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-bold rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all"
          >
            重置
          </button>
          <button
            @click="saveSettings"
            class="px-6 py-3 bg-primary hover:bg-primary/90 text-white font-bold rounded-xl transition-all shadow-lg shadow-primary/20"
          >
            保存设置
          </button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const settings = ref({
  platformName: '金融智学平台',
  platformDescription: '智能金融知识学习平台',
  llmModel: 'deepseek-v3.2',
  embeddingModel: 'text-embedding-v4',
  autoVectorize: true,
  retrievalTopK: 4,
  allowRegistration: true,
  requireEmailVerification: false,
})

const saveSettings = () => {
  // TODO: 实现保存设置到后端
  alert('设置已保存')
}

const resetSettings = () => {
  settings.value = {
    platformName: '金融智学平台',
    platformDescription: '智能金融知识学习平台',
    llmModel: 'deepseek-v3.2',
    embeddingModel: 'text-embedding-v4',
    autoVectorize: true,
    retrievalTopK: 4,
    allowRegistration: true,
    requireEmailVerification: false,
  }
}
</script>
