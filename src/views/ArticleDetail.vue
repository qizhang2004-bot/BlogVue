<script setup lang="ts">
import { ref, onMounted, computed, watch, nextTick } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { marked } from 'marked';

interface TocItem {
  level: number;
  text: string;
  id: string;
}

const route = useRoute();
const router = useRouter();
const article = ref<any>(null);
const loading = ref(true);
const error = ref('');
const tocList = ref<TocItem[]>([]);
const activeTocId = ref('');

// 解析目录
const parseToc = (content: string) => {
  const headings: TocItem[] = [];
  const regex = /^(#{1,3})\s+(.+)$/gm;
  let match;
  let h1Count = 0;
  let h2Count = 0;
  let h3Count = 0;
  
  while ((match = regex.exec(content)) !== null) {
    const level = match[1]?.length || 1;
    const text = (match[2] || '').trim();
    let id = '';
    
    if (level === 1) {
      id = `h1-${h1Count++}`;
      h2Count = 0;
    } else if (level === 2) {
      id = `h2-${h1Count-1}-${h2Count++}`;
      h3Count = 0;
    } else {
      id = `h3-${h1Count-1}-${h2Count-1}-${h3Count++}`;
    }
    
    headings.push({ level, text, id });
  }
  
  return headings;
};

// 自定义渲染器
const createRenderer = () => {
  const renderer = new marked.Renderer();
  let h1Count = 0;
  let h2Count = 0;
  let h3Count = 0;
  
  renderer.heading = ({ text, depth }) => {
    let id = '';
    if (depth === 1) {
      id = `h1-${h1Count++}`;
      h2Count = 0;
    } else if (depth === 2) {
      id = `h2-${h1Count-1}-${h2Count++}`;
      h3Count = 0;
    } else {
      id = `h3-${h1Count-1}-${h2Count-1}-${h3Count++}`;
    }
    return `<h${depth} id="${id}">${text}</h${depth}>`;
  };
  
  return renderer;
};

// 获取文章
const fetchArticle = async () => {
  const id = route.params.id;
  if (!id) return;
  
  try {
    loading.value = true;
    const res = await fetch(`http://localhost:5000/api/article/${id}`);
    if (!res.ok) throw new Error('文章不存在');
    article.value = await res.json();
    
    if (article.value?.content) {
      tocList.value = parseToc(article.value.content);
    }
  } catch (e: any) {
    error.value = e.message || '获取文章失败';
  } finally {
    loading.value = false;
  }
};

// 返回
const goBack = () => {
  router.push('/Content');
};

// 跳转目录
const scrollToHeading = (id: string) => {
  activeTocId.value = id;
  const el = document.getElementById(id);
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
};

// 渲染内容
const renderedContent = computed(() => {
  if (!article.value?.content) return '';
  const renderer = createRenderer();
  return marked(article.value.content, { renderer });
});

onMounted(() => {
  fetchArticle();
});

// 监听路由变化
watch(() => route.params.id, () => {
  fetchArticle();
});
</script>

<template>
  <div class="article-page">
    <!-- 返回 -->
    <button class="back-btn glass" @click="goBack">
      ← 返回列表
    </button>

    <!-- 加载 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- 错误 -->
    <div v-else-if="error" class="error-box">
      <span class="error-icon">⚠️</span>
      <p>{{ error }}</p>
      <button class="btn" @click="goBack">返回列表</button>
    </div>

    <!-- 文章内容 -->
    <div v-else class="detail-layout">
      <!-- 左侧：文章 -->
      <article class="detail-content glass">
        <h1 class="detail-title">{{ article?.title }}</h1>
        <div class="detail-meta">
          <span class="meta-cat">{{ article?.category }}</span>
          <span v-if="article?.subcategory"> / {{ article.subcategory.split('/').pop() }}</span>
          <span class="meta-date">{{ article?.created_at?.split(' ')[0] }}</span>
        </div>
        <div class="markdown-body" v-html="renderedContent"></div>
      </article>

      <!-- 右侧：目录 -->
      <aside v-if="tocList.length > 0" class="toc-sidebar glass">
        <div class="toc-title">📑 目录</div>
        <div class="toc-list">
          <div
            v-for="item in tocList"
            :key="item.id"
            class="toc-item"
            :class="[`toc-level-${item.level}`, { active: activeTocId === item.id }]"
            @click="scrollToHeading(item.id)"
          >
            {{ item.text }}
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.article-page {
  min-height: 100vh;
  padding: 80px 24px 40px;
  max-width: 1200px;
  margin: 0 auto;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  padding: 10px 20px;
  margin-bottom: 20px;
  border-radius: 12px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6);
  cursor: pointer;
  font-size: 0.95rem;
  color: #4a5568;
  transition: all 0.2s;
}
.back-btn:hover {
  border-color: #ff69b4;
  color: #ff69b4;
}

.loading, .error-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80px;
}

.spinner {
  width: 36px;
  height: 36px;
  border: 3px solid rgba(255,105,180,0.3);
  border-top-color: #ff69b4;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-bottom: 16px;
}
@keyframes spin { to { transform: rotate(360deg); } }

.error-icon { font-size: 3rem; margin-bottom: 12px; }

.btn {
  margin-top: 16px;
  padding: 10px 24px;
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.detail-layout {
  display: flex;
  gap: 24px;
}

.detail-content {
  flex: 1;
  min-width: 0;
  padding: 36px;
  border-radius: 20px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6);
}

.detail-title { font-size: 1.8rem; color: #2d3748; margin-bottom: 12px; }

.detail-meta {
  display: flex;
  gap: 10px;
  font-size: 0.85rem;
  color: #a0aec0;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(0,0,0,0.06);
}

.meta-cat {
  padding: 2px 10px;
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  color: white;
  border-radius: 8px;
  font-size: 0.8rem;
}

/* 目录 */
.toc-sidebar {
  width: 220px;
  flex-shrink: 0;
  padding: 20px;
  border-radius: 16px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6);
  position: sticky;
  top: 100px;
  max-height: calc(100vh - 140px);
  overflow-y: auto;
}

.toc-title {
  font-weight: 700;
  font-size: 0.95rem;
  color: #2d3748;
  margin-bottom: 16px;
  padding-bottom: 10px;
  border-bottom: 2px solid rgba(255,105,180,0.2);
}

.toc-list { display: flex; flex-direction: column; gap: 2px; }

.toc-item {
  padding: 6px 10px;
  font-size: 0.8rem;
  color: #4a5568;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.toc-item:hover {
  background: rgba(255,105,180,0.1);
  color: #ff69b4;
}

.toc-item.active {
  background: rgba(255,105,180,0.15);
  color: #ff69b4;
  font-weight: 500;
}

.toc-level-1 { padding-left: 6px; font-weight: 600; }
.toc-level-2 { padding-left: 16px; }
.toc-level-3 { padding-left: 26px; font-size: 0.75rem; color: #718096; }

/* Markdown */
.markdown-body { color: #2d3748; line-height: 1.8; }
.markdown-body :deep(h1) { font-size: 1.7rem; margin: 28px 0 14px; border-bottom: 2px solid rgba(255,105,180,0.3); padding-bottom: 8px; scroll-margin-top: 90px; }
.markdown-body :deep(h2) { font-size: 1.4rem; margin: 24px 0 12px; color: #ff69b4; scroll-margin-top: 90px; }
.markdown-body :deep(h3) { font-size: 1.2rem; margin: 20px 0 10px; scroll-margin-top: 90px; }
.markdown-body :deep(p) { margin: 14px 0; }
.markdown-body :deep(code) { background: rgba(255,105,180,0.12); padding: 2px 6px; border-radius: 4px; color: #d63384; font-size: 0.9em; }
.markdown-body :deep(pre) { background: #1a202c; padding: 16px; border-radius: 12px; overflow-x: auto; margin: 16px 0; }
.markdown-body :deep(pre code) { background: transparent; color: #e2e8f0; }
.markdown-body :deep(blockquote) { border-left: 4px solid #ff69b4; padding: 12px 20px; background: rgba(255,105,180,0.08); border-radius: 0 8px 8px 0; }
.markdown-body :deep(img) { max-width: 100%; border-radius: 12px; margin: 16px 0; }
.markdown-body :deep(ul), .markdown-body :deep(ol) { padding-left: 24px; margin: 12px 0; }
.markdown-body :deep(li) { margin: 6px 0; }
.markdown-body :deep(table) { width: 100%; border-collapse: collapse; margin: 16px 0; }
.markdown-body :deep(th), .markdown-body :deep(td) { padding: 10px; border: 1px solid rgba(0,0,0,0.1); }
.markdown-body :deep(th) { background: rgba(255,105,180,0.1); font-weight: 600; }

@media (max-width: 900px) {
  .detail-layout { flex-direction: column; }
  .toc-sidebar { width: 100%; position: static; max-height: none; margin-bottom: 20px; }
  .toc-list { flex-direction: row; flex-wrap: wrap; gap: 6px; }
  .toc-item { padding: 4px 8px; }
  .toc-level-2, .toc-level-3 { padding-left: 8px; }
}

@media (max-width: 768px) {
  .article-page { padding: 60px 12px 30px; }
  .detail-content { padding: 20px; }
}
</style>
