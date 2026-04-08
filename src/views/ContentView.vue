<script setup lang="ts">
import { ref, onMounted, computed, nextTick, watch } from 'vue';
import { marked } from 'marked';

interface Category {
  name: string;
  count: number;
  subcategories: string[];
}

interface Article {
  id: number;
  title: string;
  category: string;
  subcategory: string;
  created_at: string;
  content?: string;
  [key: string]: any;
}

interface TocItem {
  level: number;
  text: string;
  id: string;
}

const categories = ref<Category[]>([]);
const articles = ref<Article[]>([]);
const currentArticle = ref<any>(null);
const selectedCategory = ref('');
const selectedSubcategory = ref('');
const featured = ref<Article | null>(null);
const loading = ref(false);
const viewMode = ref<'main' | 'detail'>('main');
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

// 自定义渲染器 - 给标题加 id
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

// 获取分类
const fetchCategories = async () => {
  const res = await fetch('http://localhost:5000/api/categories');
  categories.value = await res.json();
};

// 获取文章
const fetchArticles = async (cat?: string, sub?: string) => {
  loading.value = true;
  let url = 'http://localhost:5000/api/articles';
  const params = new URLSearchParams();
  if (cat) params.append('category', cat);
  if (sub) params.append('subcategory', sub);
  if (params.toString()) url += '?' + params.toString();
  const res = await fetch(url);
  articles.value = await res.json();
  loading.value = false;
};

// 精选文章
const fetchFeatured = async () => {
  try {
    const res = await fetch('http://localhost:5000/api/articles');
    const all = await res.json();
    if (all.length > 0) {
      const random = all[Math.floor(Math.random() * all.length)];
      const detail = await fetch(`http://localhost:5000/api/article/${random.id}`);
      featured.value = await detail.json();
    }
  } catch {}
};

// 选择分类
const selectCategory = (name: string) => {
  selectedCategory.value = name;
  selectedSubcategory.value = '';
  fetchArticles(name);
};

// 选择子分类
const selectSub = (sub: string) => {
  selectedSubcategory.value = selectedSubcategory.value === sub ? '' : sub;
  fetchArticles(selectedCategory.value, selectedSubcategory.value || undefined);
};

// 查看文章
const viewArticle = async (article: Article) => {
  loading.value = true;
  const res = await fetch(`http://localhost:5000/api/article/${article.id}`);
  currentArticle.value = await res.json();
  
  // 解析目录
  if (currentArticle.value?.content) {
    tocList.value = parseToc(currentArticle.value.content);
  }
  
  viewMode.value = 'detail';
  loading.value = false;
};

// 返回
const goBack = () => {
  viewMode.value = 'main';
  currentArticle.value = null;
  tocList.value = [];
};

// 跳转到标题
const scrollToHeading = (id: string) => {
  activeTocId.value = id;
  const el = document.getElementById(id);
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
};

// 精选文章摘要
const featuredSummary = computed(() => {
  if (!featured.value?.content) return '';
  const text = featured.value.content
    .replace(/```[\s\S]*?```/g, '')
    .replace(/!\[.*?\]\(.*?\)/g, '')
    .replace(/[#*`\[\]\(\)>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  return text.slice(0, 150) + '...';
});

// 渲染内容
const renderedContent = computed(() => {
  if (!currentArticle.value?.content) return '';
  const renderer = createRenderer();
  return marked(currentArticle.value.content, { renderer });
});

onMounted(async () => {
  await fetchCategories();
  await fetchArticles();
  fetchFeatured();
});
</script>

<template>
  <div class="content-page">

    <!-- 精选文章 -->
    <div v-if="featured && viewMode === 'main'" class="featured-section" @click="viewArticle(featured)">
      <div class="featured-glass">
        <div class="featured-badge">✨ 每日精选</div>
        <h2 class="featured-title">{{ featured.title }}</h2>
        <p class="featured-summary">{{ featuredSummary }}</p>
        <div class="featured-meta">
          <span class="featured-cat">{{ featured.category }}</span>
          <span v-if="featured.subcategory">{{ featured.subcategory.split('/').pop() }}</span>
          <span class="featured-hint">点击阅读 →</span>
        </div>
      </div>
    </div>

    <!-- 主布局 -->
    <div v-if="viewMode === 'main'" class="main-layout">

      <!-- 左侧栏 -->
      <aside class="sidebar">
        <div class="sidebar-title">📂 分类</div>
        <div
          v-for="cat in categories"
          :key="cat.name"
          class="cat-group"
          :class="{ active: selectedCategory === cat.name }"
        >
          <div class="cat-row" @click="selectCategory(cat.name)">
            <span class="cat-arrow" :class="{ open: selectedCategory === cat.name }">▶</span>
            <span class="cat-icon">📁</span>
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-count">{{ cat.count }}</span>
          </div>
          <div v-if="selectedCategory === cat.name && cat.subcategories.length > 0" class="sub-list">
            <div
              v-for="sub in cat.subcategories"
              :key="sub"
              class="sub-item"
              :class="{ active: selectedSubcategory === sub }"
              @click.stop="selectSub(sub)"
            >
              <span class="sub-dot">●</span>
              <span>{{ sub.split('/').pop() }}</span>
            </div>
            <div class="sub-item" :class="{ active: !selectedSubcategory }" @click.stop="fetchArticles(selectedCategory)">
              <span class="sub-dot">●</span>
              <span>全部</span>
            </div>
          </div>
        </div>
      </aside>

      <!-- 右侧文章列表 -->
      <div class="article-panel">
        <div class="panel-header">
          <h2>{{ selectedSubcategory ? selectedSubcategory.split('/').pop() : (selectedCategory || '最新文章') }}</h2>
          <span class="panel-count">{{ articles.length }} 篇</span>
        </div>

        <div v-if="loading" class="loading"><div class="spinner"></div></div>

        <div v-else class="article-list">
          <div
            v-for="(article, i) in articles"
            :key="article.id"
            class="article-card glass"
            :style="{ animationDelay: `${i * 0.04}s` }"
            @click="viewArticle(article)"
          >
            <div class="card-breadcrumb">
              <span>{{ article.category }}</span>
              <span v-if="article.subcategory"> / {{ article.subcategory.split('/').pop() }}</span>
            </div>
            <h3 class="card-title">{{ article.title }}</h3>
            <div class="card-footer">
              <span class="card-date">{{ article.created_at?.split(' ')[0] || '' }}</span>
              <span class="card-link">阅读 →</span>
            </div>
          </div>
          <div v-if="!loading && articles.length === 0" class="empty">
            <span>📭</span><p>暂无文章</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 文章详情 -->
    <div v-if="viewMode === 'detail' && currentArticle" class="detail-view">
      <button class="back-btn glass" @click="goBack">← 返回列表</button>
      
      <div class="detail-layout">
        <!-- 左侧：文章内容 -->
        <article class="detail-content glass">
          <h1 class="detail-title">{{ currentArticle.title }}</h1>
          <div class="detail-meta">
            <span class="meta-cat">{{ currentArticle.category }}</span>
            <span v-if="currentArticle.subcategory"> / {{ currentArticle.subcategory.split('/').pop() }}</span>
            <span class="meta-date">{{ currentArticle.created_at?.split(' ')[0] }}</span>
          </div>
          <div class="markdown-body" v-html="renderedContent"></div>
        </article>

        <!-- 右侧：目录导航 -->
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
  </div>
</template>

<style scoped>
.content-page {
  min-height: 100vh;
  padding: 80px 24px 40px;
  max-width: 1200px;
  margin: 0 auto;
}

/* ========== 精选文章 ========== */
.featured-section { margin-bottom: 28px; cursor: pointer; }

.featured-glass {
  padding: 28px 32px;
  border-radius: 20px;
  background: linear-gradient(135deg, rgba(255,105,180,0.18), rgba(218,112,214,0.12));
  backdrop-filter: blur(24px);
  border: 2px solid rgba(255,105,180,0.35);
  transition: all 0.3s;
}

.featured-glass:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 36px rgba(255,105,180,0.18);
}

.featured-badge {
  display: inline-block;
  padding: 4px 12px;
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  color: white;
  border-radius: 12px;
  font-size: 0.8rem;
  margin-bottom: 12px;
}

.featured-title { font-size: 1.6rem; color: #2d3748; margin-bottom: 10px; }
.featured-summary { color: #4a5568; font-size: 0.95rem; margin-bottom: 12px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.featured-meta { display: flex; gap: 12px; font-size: 0.85rem; color: #a0aec0; }
.featured-hint { margin-left: auto; color: #ff69b4; font-weight: 500; }

/* ========== 主布局 ========== */
.main-layout { display: flex; gap: 24px; }

/* ========== 左侧栏 ========== */
.sidebar { width: 240px; flex-shrink: 0; }
.sidebar-title { font-weight: 700; font-size: 1.1rem; color: #2d3748; margin-bottom: 12px; padding-left: 8px; }

.cat-group { margin-bottom: 2px; border-radius: 12px; overflow: hidden; }
.cat-row {
  display: flex; align-items: center; gap: 8px; padding: 10px 12px;
  border-radius: 12px; cursor: pointer; transition: all 0.2s;
}
.cat-row:hover { background: rgba(255,255,255,0.5); }
.cat-group.active .cat-row { background: rgba(255,255,255,0.6); font-weight: 600; }
.cat-arrow { font-size: 0.6rem; color: #a0aec0; transition: transform 0.2s; }
.cat-arrow.open { transform: rotate(90deg); color: #ff69b4; }
.cat-icon { font-size: 1rem; }
.cat-name { flex: 1; font-size: 0.9rem; color: #2d3748; }
.cat-count { font-size: 0.75rem; color: #a0aec0; background: rgba(0,0,0,0.05); padding: 2px 8px; border-radius: 10px; }

.sub-list { padding: 4px 0 4px 28px; animation: slideDown 0.2s ease; }
@keyframes slideDown { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: translateY(0); } }

.sub-item {
  display: flex; align-items: center; gap: 8px; padding: 7px 10px;
  font-size: 0.85rem; color: #4a5568; border-radius: 8px; cursor: pointer; transition: all 0.2s;
}
.sub-item:hover { background: rgba(255,105,180,0.1); color: #ff69b4; }
.sub-item.active { background: rgba(255,105,180,0.15); color: #ff69b4; font-weight: 500; }
.sub-dot { font-size: 0.4rem; color: #ccc; }
.sub-item.active .sub-dot { color: #ff69b4; }

/* ========== 右侧面板 ========== */
.article-panel { flex: 1; min-width: 0; }
.panel-header { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; }
.panel-header h2 { font-size: 1.4rem; color: #2d3748; }
.panel-count { font-size: 0.85rem; color: #a0aec0; }

.article-list { display: flex; flex-direction: column; gap: 12px; }

.article-card {
  padding: 18px 22px; border-radius: 14px;
  background: rgba(255,255,255,0.5); backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6); cursor: pointer;
  transition: all 0.3s; animation: fadeIn 0.4s ease forwards; opacity: 0;
}
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.article-card:hover { transform: translateX(6px); border-color: #ff69b4; box-shadow: 0 6px 24px rgba(255,105,180,0.12); }

.card-breadcrumb { font-size: 0.75rem; color: #ff69b4; margin-bottom: 6px; }
.card-title { font-size: 1.1rem; font-weight: 600; color: #2d3748; margin-bottom: 10px; line-height: 1.4; }
.card-footer { display: flex; justify-content: space-between; padding-top: 10px; border-top: 1px solid rgba(0,0,0,0.04); }
.card-date { font-size: 0.8rem; color: #a0aec0; }
.card-link { font-size: 0.85rem; color: #ff69b4; font-weight: 500; }

.empty { text-align: center; padding: 60px; color: #a0aec0; }
.empty span { font-size: 2.5rem; }

/* ========== 详情页 ========== */
.detail-view { max-width: 1200px; }

.back-btn {
  display: inline-flex; align-items: center; padding: 10px 20px; margin-bottom: 20px;
  border-radius: 12px; background: rgba(255,255,255,0.5); backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6); cursor: pointer; font-size: 0.95rem;
  color: #4a5568; transition: all 0.2s;
}
.back-btn:hover { border-color: #ff69b4; color: #ff69b4; }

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
  display: flex; gap: 10px; font-size: 0.85rem; color: #a0aec0;
  margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid rgba(0,0,0,0.06);
}
.meta-cat {
  padding: 2px 10px; background: linear-gradient(135deg, #ff69b4, #da70d6);
  color: white; border-radius: 8px; font-size: 0.8rem;
}

/* ========== 目录侧边栏 ========== */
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

.toc-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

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

/* ========== Markdown ========== */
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

/* ========== 加载 ========== */
.loading { display: flex; justify-content: center; padding: 60px; }
.spinner { width: 32px; height: 32px; border: 3px solid rgba(255,105,180,0.3); border-top-color: #ff69b4; border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* ========== 响应式 ========== */
@media (max-width: 900px) {
  .detail-layout { flex-direction: column; }
  .toc-sidebar { width: 100%; position: static; max-height: none; margin-bottom: 20px; }
  .toc-list { flex-direction: row; flex-wrap: wrap; gap: 6px; }
  .toc-item { padding: 4px 8px; }
  .toc-level-2, .toc-level-3 { padding-left: 8px; }
}

@media (max-width: 768px) {
  .content-page { padding: 60px 12px 30px; }
  .main-layout { flex-direction: column; }
  .sidebar { width: 100%; }
  .detail-content { padding: 20px; }
}
</style>
