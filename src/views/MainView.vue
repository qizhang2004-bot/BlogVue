<script setup lang="ts">
import { ref, onMounted } from 'vue';

// 个人技能
const skills = ref([
  { name: 'Django / Jinja2', level: 85, color: '#092e20' },
  { name: 'MySQL / Redis', level: 80, color: '#00758f' },
  { name: 'Docker', level: 75, color: '#2496ed' },
  { name: 'Python', level: 88, color: '#ffd43b' },
  { name: 'Vue / HTML / JS', level: 70, color: '#42b883' },
  { name: 'AI (RAG / 微调)', level: 72, color: '#ff6b6b' },
]);

// 联系方式
const contacts = ref([
  { icon: '✉', label: '邮箱', value: 'qi.zhang.2004@icloud.com', color: '#ff69b4' },
  { icon: '⌨', label: 'GitHub', value: 'github.com/qizhang2004-bot', color: '#333' },
]);

// 标签
const tags = ref(['后端开发', 'Python爱好者', 'Docker实践者', '全栈探索中', '机械背景']);

// 贡献日历数据
const contributionData = ref<{ level: number; date: string; color: string }[]>([]);
const totalContributions = ref(0);

// 贡献等级颜色（level-0用灰白色）
const levelColors = ['#ebedf0', '#9be9a8', '#40c463', '#30a14e', '#216e39'];

// 获取贡献数据
const fetchContributions = async () => {
  try {
    const res = await fetch('http://localhost:5000/api/contributions');
    const data = await res.json() as { date: string; count: number }[];
    
    const today = new Date();
    const todayStr = today.getFullYear() + '-' + 
      String(today.getMonth() + 1).padStart(2, '0') + '-' + 
      String(today.getDate()).padStart(2, '0');
    
    const dateMap = new Map<string, number>();
    data.forEach(d => dateMap.set(d.date, d.count));
    
    const result: { level: number; date: string; color: string }[] = [];
    let totalCount = 0;
    
    // 最近52周
    for (let week = 51; week >= 0; week--) {
      for (let day = 0; day < 7; day++) {
        const date = new Date(today);
        date.setDate(date.getDate() - (week * 7 + (6 - day)));
        const dateStr = date.getFullYear() + '-' + 
          String(date.getMonth() + 1).padStart(2, '0') + '-' + 
          String(date.getDate()).padStart(2, '0');
        
        const count = dateMap.get(dateStr) || 0;
        totalCount += count;
        
        let level = 0;
        if (count >= 1) level = 1;
        if (count >= 3) level = 2;
        if (count >= 5) level = 3;
        if (count >= 10) level = 4;
        
        result.push({ level, date: dateStr, color: levelColors[level] || '#ebedf0' });
      }
    }
    
    contributionData.value = result;
    totalContributions.value = totalCount;
  } catch (e) {
    console.error('获取贡献数据失败', e);
  }
};

// 项目经历
const projects = ref([
  {
    name: 'CMS 社区管理系统',
    role: '后端开发负责人',
    time: '2023.10 - 2024.06',
    desc: '负责后端用户认证和数据处理等核心功能，进行中间层性能优化，辅助编写前端代码。',
    tags: ['Django', 'MySQL', 'Redis'],
  },
  {
    name: 'LinkedIn 数据采集系统',
    role: '总负责人',
    time: '2022.07 - 2022.08',
    desc: '设计多页数据连续采集系统，日均收集超10,000条记录，效率提升5倍。',
    tags: ['Python', 'Selenium', 'Scrapy'],
  },
  {
    name: '数据可视化网站',
    role: '全栈开发',
    time: '2021.09 - 2023.03',
    desc: '采集并分析数据，使用可视化工具展示结果，运用Docker优化部署流程。',
    tags: ['Python', 'Docker', '可视化'],
  },
]);

// 初始化
onMounted(() => {
  fetchContributions();
});
</script>

<template>
  <div class="about-page">
    <!-- 背景光晕 -->
    <div class="bg-orbs">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="orb orb-3"></div>
    </div>

    <!-- 主内容 -->
    <div class="about-content">

      <!-- 左侧：个人信息卡片 -->
      <div class="left-col">
        <!-- 头像卡片 -->
        <div class="profile-card">
          <div class="avatar">
            <span class="avatar-text">Q</span>
            <div class="avatar-ring"></div>
          </div>
          <h1 class="name">qi.zhang.2004</h1>
          <p class="role">后端开发爱好者 / 25届应届生</p>

          <!-- 标签 -->
          <div class="tags">
            <span v-for="tag in tags" :key="tag" class="tag">{{ tag }}</span>
          </div>

          <!-- 联系方式 -->
          <div class="contact-list">
            <a
              v-for="c in contacts"
              :key="c.label"
              class="contact-item"
              :style="{ '--c-color': c.color }"
              href="#"
            >
              <span class="contact-icon">{{ c.icon }}</span>
              <span class="contact-value">{{ c.value }}</span>
            </a>
          </div>
        </div>

        <!-- GitHub 风格贡献日历 -->
        <div class="contribution-card">
          <div class="contribution-header">
            <span class="contribution-title">📊 贡献记录</span>
            <span class="contribution-count">{{ totalContributions }} 次贡献</span>
          </div>
          
          <!-- 调试：显示有数据的格子数 -->
          <div v-if="contributionData.some(d => d.level > 0)" class="debug-info">
            有 {{ contributionData.filter(d => d.level > 0).length }} 个贡献日
          </div>
          
          <div class="contribution-grid">
            <div
              v-for="(day, index) in contributionData"
              :key="index"
              class="contribution-cell"
              :style="{ backgroundColor: day.color }"
              :title="`${day.date}: 级别${day.level}`"
            ></div>
          </div>
          <div class="contribution-legend">
            <span>Less</span>
            <div class="legend-cell level-0"></div>
            <div class="legend-cell level-1"></div>
            <div class="legend-cell level-2"></div>
            <div class="legend-cell level-3"></div>
            <div class="legend-cell level-4"></div>
            <span>More</span>
          </div>
        </div>
      </div>

      <!-- 右侧：技能展示 -->
      <div class="right-col">

        <!-- 自我介绍 -->
        <div class="glass-card intro-card">
          <h2 class="card-title">
            <span class="title-icon">✦</span>
            关于我
          </h2>
          <p class="intro-text">
            你好！我是 qi.zhang.2004，一名热爱后端开发的应届生。本科学习机械设计，通过自学转型编程，
            在 Python 后端、数据采集和容器化部署方面有较多实践经验。
          </p>
          <p class="intro-text">
            喜欢专注于喜欢的事情去研究探讨，性格开朗、干活稳重。擅长独立思考和解决问题，
            有全栈项目经验，熟悉 Django、MySQL、Redis、Docker 等技术栈。
          </p>
        </div>

        <!-- 技能卡片 -->
        <div class="glass-card skills-card">
          <h2 class="card-title">
            <span class="title-icon">⚡</span>
            技能栈
          </h2>

          <div class="skills-list">
            <div
              v-for="skill in skills"
              :key="skill.name"
              class="skill-item"
            >
              <div class="skill-header">
                <span class="skill-name">{{ skill.name }}</span>
                <span class="skill-percent">{{ skill.level }}%</span>
              </div>
              <div class="skill-bar">
                <div
                  class="skill-fill"
                  :style="{
                    width: skill.level + '%',
                    background: `linear-gradient(90deg, ${skill.color}, ${skill.color}aa)`
                  }"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <!-- 项目经历 -->
        <div class="glass-card projects-card">
          <h2 class="card-title">
            <span class="title-icon">🚀</span>
            项目经历
          </h2>

          <div class="projects-list">
            <div
              v-for="project in projects"
              :key="project.name"
              class="project-item"
            >
              <div class="project-header">
                <h3 class="project-name">{{ project.name }}</h3>
                <span class="project-role">{{ project.role }}</span>
              </div>
              <p class="project-time">{{ project.time }}</p>
              <p class="project-desc">{{ project.desc }}</p>
              <div class="project-tags">
                <span v-for="tag in project.tags" :key="tag" class="project-tag">{{ tag }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部名言 -->
        <div class="glass-card quote-card">
          <p class="quote-text">"热爱学习与交际，专注于喜欢的事情去研究探讨。"</p>
          <p class="quote-author">— qi.zhang.2004</p>
        </div>

      </div>
    </div>
  </div>
</template>

<style scoped>
/* ========== 页面基础 ========== */
.about-page {
  min-height: 100vh;
  padding-top: 68px;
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

/* ========== 内容布局 ========== */
.about-content {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: 32px;
  max-width: 1100px;
  margin: 0 auto;
  padding: 48px 24px;
  animation: fadeIn 0.6s ease forwards;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ========== 左侧：个人信息卡片 ========== */
.left-col {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.profile-card {
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 24px;
  padding: 36px 28px;
  text-align: center;
  transition: all 0.4s ease;
}

.profile-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 20px 60px rgba(255, 105, 180, 0.2);
  background: rgba(255, 255, 255, 0.6);
}

/* 头像 */
.avatar {
  position: relative;
  width: 96px;
  height: 96px;
  margin: 0 auto 20px;
}

.avatar-text {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96px;
  height: 96px;
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  border-radius: 50%;
  font-size: 36px;
  font-weight: 800;
  color: #fff;
  position: relative;
  z-index: 1;
}

.avatar-ring {
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 3px solid transparent;
  background: linear-gradient(135deg, #ff69b4, #da70d6) border-box;
  -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: spin 4s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.name {
  font-size: 26px;
  font-weight: 800;
  color: #333;
  margin-bottom: 6px;
}

.role {
  font-size: 14px;
  color: #888;
  margin-bottom: 20px;
}

/* 标签 */
.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  margin-bottom: 28px;
}

.tag {
  padding: 5px 12px;
  font-size: 12px;
  font-weight: 500;
  color: #ff69b4;
  background: rgba(255, 105, 180, 0.12);
  border: 1px solid rgba(255, 105, 180, 0.3);
  border-radius: 20px;
  transition: all 0.3s ease;
}

.tag:hover {
  background: rgba(255, 105, 180, 0.25);
  transform: scale(1.05);
}

/* 联系方式 */
.contact-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.contact-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  background: rgba(255, 255, 255, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.5);
  border-radius: 12px;
  text-decoration: none;
  transition: all 0.3s ease;
}

.contact-item:hover {
  background: rgba(255, 255, 255, 0.7);
  transform: translateX(4px);
  border-color: var(--c-color);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.contact-icon {
  font-size: 16px;
  width: 24px;
  text-align: center;
}

.contact-value {
  font-size: 13px;
  color: #555;
}

/* ========== 右侧：技能展示 ========== */
.right-col {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 通用毛玻璃卡片 */
.glass-card {
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 20px;
  padding: 28px 32px;
  transition: all 0.4s ease;
}

.glass-card:hover {
  background: rgba(255, 255, 255, 0.6);
  box-shadow: 0 12px 40px rgba(255, 105, 180, 0.15);
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 700;
  color: #333;
  margin-bottom: 20px;
}

.title-icon {
  font-size: 18px;
  color: #ff69b4;
}

/* 自我介绍 */
.intro-card .intro-text {
  font-size: 15px;
  color: #666;
  line-height: 1.8;
  margin-bottom: 12px;
}

.intro-card .intro-text:last-child {
  margin-bottom: 0;
}

/* 技能列表 */
.skills-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.skill-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.skill-name {
  font-size: 14px;
  font-weight: 600;
  color: #444;
}

.skill-percent {
  font-size: 13px;
  color: #999;
}

.skill-bar {
  height: 8px;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 4px;
  overflow: hidden;
}

.skill-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
}

.skill-fill::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

/* 项目经历 */
.projects-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.project-item {
  padding: 16px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  transition: all 0.3s ease;
}

.project-item:hover {
  background: rgba(255, 255, 255, 0.5);
  transform: translateX(4px);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.project-name {
  font-size: 16px;
  font-weight: 700;
  color: #333;
}

.project-role {
  font-size: 12px;
  color: #ff69b4;
  background: rgba(255, 105, 180, 0.15);
  padding: 3px 10px;
  border-radius: 10px;
}

.project-time {
  font-size: 12px;
  color: #aaa;
  margin-bottom: 8px;
}

.project-desc {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  margin-bottom: 10px;
}

.project-tags {
  display: flex;
  gap: 6px;
}

.project-tag {
  font-size: 11px;
  color: #888;
  background: rgba(0, 0, 0, 0.05);
  padding: 2px 8px;
  border-radius: 6px;
}

/* 名言 */
.quote-card {
  text-align: center;
  padding: 32px;
}

.quote-text {
  font-size: 18px;
  font-style: italic;
  color: #555;
  margin-bottom: 10px;
}

.quote-author {
  font-size: 14px;
  color: #aaa;
}

/* ========== 响应式 ========== */
@media (max-width: 768px) {
  .about-content {
    grid-template-columns: 1fr;
  }

  .left-col {
    order: -1;
  }

  .avatar {
    width: 80px;
    height: 80px;
  }

  .avatar-text {
    width: 80px;
    height: 80px;
    font-size: 30px;
  }

  .skills-card,
  .intro-card {
    padding: 20px;
  }
}

/* ========== 贡献日历 ========== */
.contribution-card {
  padding: 20px;
  border-radius: 16px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6);
  margin-top: 16px;
}

.contribution-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.contribution-title {
  font-weight: 600;
  font-size: 0.95rem;
  color: #2d3748;
}

.contribution-count {
  font-size: 0.8rem;
  color: #ff69b4;
  font-weight: 500;
}

.debug-info {
  font-size: 0.75rem;
  color: #ff69b4;
  margin-bottom: 8px;
}

.contribution-grid {
  display: grid;
  grid-template-columns: repeat(52, 1fr);
  grid-template-rows: repeat(7, 1fr);
  gap: 2px;
  width: 100%;
}

.contribution-cell {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 2px;
}

.contribution-cell.level-0 { background: #ebedf0; }
.contribution-cell.level-1 { background: #9be9a8; }
.contribution-cell.level-2 { background: #40c463; }
.contribution-cell.level-3 { background: #30a14e; }
.contribution-cell.level-4 { background: #216e39; }

.contribution-legend {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  margin-top: 12px;
  font-size: 0.7rem;
  color: #888;
}

.legend-cell {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

.legend-cell.level-0 { background: #ebedf0; }
.legend-cell.level-1 { background: #9be9a8; }
.legend-cell.level-2 { background: #40c463; }
.legend-cell.level-3 { background: #30a14e; }
.legend-cell.level-4 { background: #216e39; }
</style>
