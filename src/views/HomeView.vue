<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

// 文章接口
interface Article {
  id: number;
  title: string;
  category: string;
  subcategory: string;
  created_at: string;
  content?: string;
}

const articles = ref<Article[]>([]);
const loading = ref(true);

// 获取最新文章
const fetchArticles = async () => {
  try {
    const res = await fetch('http://localhost:5000/api/articles');
    articles.value = await res.json();
  } catch (e) {
    console.error('获取文章失败', e);
  } finally {
    loading.value = false;
  }
};

// 标签颜色映射
const tagColors: Record<string, string> = {
  'Docker': '#2496ed',
  'Python': '#ffd43b',
  'Vue': '#42b883',
  '培训知识': '#ff69b4',
  '计算机笔记': '#da70d6',
  '其他': '#888',
};

const getTagColor = (cat: string) => tagColors[cat] || '#ff69b4';

// 跳转文章详情
const goToArticle = (id: number) => {
  router.push(`/article/${id}`);
};

// 获取描述
const getSummary = (cat: string, sub: string) => {
  if (sub) return `${cat} / ${sub.split('/').pop()}`;
  return cat;
};

onMounted(() => {
  fetchArticles();
});
</script>

<template>
  <div class="home-page">
    <!-- 背景光晕装饰 -->
    <div class="bg-orbs">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="orb orb-3"></div>
    </div>

    <!-- Hero 区域 -->
    <section class="hero">
      <div class="hero-content">
        <p class="hero-subtitle">Welcome to my blog</p>
        <h1 class="hero-title">你好，我是<span class="highlight">Qi</span></h1>
        <div class="hero-email">
          <span class="email-icon">✉</span>
          <span class="email-text">qi.zhang.2004@icloud.com</span>
        </div>
        <p class="hero-desc">记录技术，分享生活</p>
      </div>
    </section>

    <!-- 文章列表 -->
    <section class="articles-section">
      <h2 class="section-title">
        <span class="title-line"></span>
        最新文章
        <span class="title-line"></span>
      </h2>

      <div class="articles-grid">
        <!-- 加载状态 -->
        <div v-if="loading" class="loading-card">
          <div class="spinner"></div>
          <p>加载文章中...</p>
        </div>

        <!-- 文章卡片 -->
        <article
          v-else
          v-for="(article, index) in articles.slice(0, 6)"
          :key="article.id"
          class="article-card"
          :style="{ animationDelay: `${0.1 + index * 0.08}s` }"
          @click="goToArticle(article.id)"
        >
          <!-- 顶部标签 -->
          <div class="card-tag" :style="{ '--tag-color': getTagColor(article.category) }">
            {{ article.category }}
          </div>

          <!-- 内容 -->
          <h3 class="card-title">{{ article.title }}</h3>
          <p class="card-desc">{{ getSummary(article.category, article.subcategory) }}</p>

          <!-- 底部信息 -->
          <div class="card-footer">
            <span class="card-date">📅 {{ article.created_at?.split(' ')[0] || '未知日期' }}</span>
            <span class="card-views">📁 {{ article.subcategory ? article.subcategory.split('/').pop() : '文章' }}</span>
          </div>

          <!-- 阅读按钮 -->
          <div class="card-btn">
            阅读全文 →
          </div>
        </article>

        <!-- 空状态 -->
        <div v-if="!loading && articles.length === 0" class="empty-card">
          <span>📝</span>
          <p>暂无文章</p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
/* ========== 全局页面 ========== */
.home-page {
  min-height: 100vh;
  padding-top: 68px; /* 导航栏高度 */
  overflow-x: hidden;
}

/* ========== 背景光晕 ========== */
.bg-orbs {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: float 8s ease-in-out infinite;
}

.orb-1 {
  width: 400px;
  height: 400px;
  background: rgba(255, 105, 180, 0.3);
  top: 10%;
  left: -10%;
  animation-delay: 0s;
}

.orb-2 {
  width: 300px;
  height: 300px;
  background: rgba(147, 112, 219, 0.25);
  top: 50%;
  right: -5%;
  animation-delay: -3s;
}

.orb-3 {
  width: 350px;
  height: 350px;
  background: rgba(255, 182, 193, 0.3);
  bottom: 10%;
  left: 30%;
  animation-delay: -5s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(20px, -20px) scale(1.05); }
  66% { transform: translate(-10px, 15px) scale(0.95); }
}

/* ========== Hero 区域 ========== */
.hero {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 68px);
  padding: 60px 24px;
}

.hero-content {
  text-align: center;
  animation: slideUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  opacity: 0;
  transform: translateY(60px);
}

@keyframes slideUp {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero-subtitle {
  font-size: 14px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: #999;
  margin-bottom: 16px;
}

.hero-title {
  font-size: clamp(36px, 6vw, 64px);
  font-weight: 800;
  color: #333;
  margin-bottom: 24px;
  line-height: 1.2;
}

.highlight {
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-email {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 14px 28px;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.8);
  border-radius: 50px;
  font-size: 16px;
  color: #555;
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.hero-email:hover {
  background: rgba(255, 255, 255, 0.9);
  transform: scale(1.02);
  box-shadow: 0 8px 30px rgba(255, 105, 180, 0.2);
}

.email-icon {
  font-size: 18px;
  color: #ff69b4;
}

.hero-desc {
  font-size: 16px;
  color: #888;
  letter-spacing: 2px;
}

/* ========== 文章区域 ========== */
.articles-section {
  position: relative;
  z-index: 1;
  padding: 60px 24px 80px;
  max-width: 1100px;
  margin: 0 auto;
}

.section-title {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  font-size: 22px;
  font-weight: 600;
  color: #555;
  margin-bottom: 48px;
}

.title-line {
  display: block;
  width: 60px;
  height: 2px;
  background: linear-gradient(90deg, transparent, #ff69b4, transparent);
}

.articles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

/* ========== 文章卡片 ========== */
.article-card {
  position: relative;
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 20px;
  padding: 28px;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
  animation: cardSlideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  opacity: 0;
  transform: translateY(40px);
}

.article-card:nth-child(1) { animation-delay: 0.1s; }
.article-card:nth-child(2) { animation-delay: 0.2s; }
.article-card:nth-child(3) { animation-delay: 0.3s; }
.article-card:nth-child(4) { animation-delay: 0.4s; }

@keyframes cardSlideUp {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.article-card:hover {
  transform: translateY(-8px);
  background: rgba(255, 255, 255, 0.7);
  box-shadow: 0 20px 60px rgba(255, 105, 180, 0.2);
  border-color: rgba(255, 105, 180, 0.3);
}

/* 左侧彩色竖条装饰 */
.article-card::before {
  content: '';
  position: absolute;
  left: 0;
  top: 20px;
  bottom: 20px;
  width: 3px;
  background: var(--tag-color, #ff69b4);
  border-radius: 0 3px 3px 0;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.article-card:hover::before {
  opacity: 1;
}

/* 标签 */
.card-tag {
  display: inline-block;
  padding: 4px 12px;
  font-size: 12px;
  font-weight: 600;
  color: var(--tag-color);
  background: color-mix(in srgb, var(--tag-color) 15%, transparent);
  border-radius: 6px;
  margin-bottom: 16px;
}

/* 标题 */
.card-title {
  font-size: 18px;
  font-weight: 700;
  color: #333;
  margin-bottom: 12px;
  line-height: 1.4;
  transition: color 0.3s ease;
}

.article-card:hover .card-title {
  color: #ff69b4;
}

/* 描述 */
.card-desc {
  font-size: 14px;
  color: #777;
  line-height: 1.7;
  margin-bottom: 20px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* 底部信息 */
.card-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #aaa;
  margin-bottom: 16px;
}

/* 阅读按钮 */
.card-btn {
  font-size: 14px;
  font-weight: 600;
  color: #ff69b4;
  opacity: 0;
  transform: translateX(-10px);
  transition: all 0.3s ease;
}

.article-card:hover .card-btn {
  opacity: 1;
  transform: translateX(0);
}

/* ========== 响应式 ========== */
@media (max-width: 768px) {
  .hero-title {
    font-size: 32px;
  }

  .articles-grid {
    grid-template-columns: 1fr;
  }

  .section-title {
    font-size: 18px;
  }
}

/* ========== 加载/空状态 ========== */
.loading-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #aaa;
  grid-column: 1 / -1;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 3px solid rgba(255,105,180,0.3);
  border-top-color: #ff69b4;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-bottom: 12px;
}

@keyframes spin { to { transform: rotate(360deg); } }

.empty-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px;
  color: #aaa;
  grid-column: 1 / -1;
}

.empty-card span { font-size: 2rem; margin-bottom: 8px; }
</style>
