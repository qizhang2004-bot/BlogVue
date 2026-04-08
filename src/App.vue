<script setup lang="ts">
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const navList = [
  { name: '首页', path: '/' },
  { name: '关于我', path: '/Main' },
  { name: '文章', path: '/Content' }
];

const go = (path: string) => {
  router.push(path);
};
</script>

<template>
  <div class="page-container">
    <!-- 导航栏 -->
    <nav class="navbar">
      <!-- 左侧品牌区 -->
      <div class="navbar-brand">
        <span class="brand-icon">✦</span>
        <span class="brand-text">我的博客</span>
      </div>

      <!-- 导航菜单 -->
      <ul class="nav-list">
        <li
          v-for="item in navList"
          :key="item.path"
          :class="{ active: route.path === item.path }"
          @click="go(item.path)"
        >
          <span class="nav-text">{{ item.name }}</span>
          <!-- 下划线滑块 -->
          <span class="nav-underline"></span>
        </li>
      </ul>

      <!-- 右侧留空（可扩展） -->
      <div class="navbar-right"></div>
    </nav>

    <!-- 内容区 -->
    <router-view></router-view>
  </div>
</template>

<style>
/* ========== 全局重置 ========== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.page-container {
  width: 100%;
  min-height: 100vh;
  background-image: linear-gradient(135deg, #fdcbf1 0%, #e6dee9 50%, #f3e7f9 100%);
}

/* ========== 导航栏 ========== */
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 48px;
  height: 68px;
  background: rgba(255, 255, 255, 0.25);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.06);
}

/* 品牌区 */
.navbar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}

.brand-icon {
  font-size: 22px;
  color: #ff69b4;
  animation: sparkle 3s ease-in-out infinite;
}

@keyframes sparkle {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(1.1); }
}

.brand-text {
  font-size: 18px;
  font-weight: 700;
  color: #444;
  letter-spacing: 0.5px;
}

/* 导航菜单 */
.nav-list {
  list-style: none;
  display: flex;
  gap: 4px;
}

.nav-list li {
  position: relative;
  padding: 10px 22px;
  font-size: 15px;
  font-weight: 500;
  color: #666;
  cursor: pointer;
  border-radius: 10px;
  overflow: hidden;
  transition: color 0.35s ease;
  user-select: none;
}

/* hover 深粉色背景，文字变白 */
.nav-list li:hover {
  background: linear-gradient(135deg, #ff69b4, #ff85c0);
  color: #fff;
  box-shadow: 0 4px 20px rgba(255, 105, 180, 0.4);
}

/* 选中态 */
.nav-list li.active {
  color: #ff69b4;
  font-weight: 600;
}

/* 下划线滑块（伪元素） */
.nav-underline {
  position: absolute;
  bottom: 6px;
  left: 50%;
  transform: translateX(-50%) scaleX(0);
  width: 28px;
  height: 3px;
  background: linear-gradient(90deg, #ff69b4, #ff85c0);
  border-radius: 2px;
  transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 选中时显示下划线 */
.nav-list li.active .nav-underline {
  transform: translateX(-50%) scaleX(1);
}

/* hover 时下划线也显示 */
.nav-list li:hover .nav-underline {
  background: rgba(255, 255, 255, 0.7);
  transform: translateX(-50%) scaleX(1);
}

/* 右侧留空 */
.navbar-right {
  flex: 1;
  display: flex;
  justify-content: flex-end;
}
</style>
