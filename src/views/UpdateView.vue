<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const categories = ref<string[]>(['Docker', 'Django项目', 'k8s', 'PCB设计', '培训知识', '大学笔记', '计算机笔记', '其他']);
const selectedCategory = ref('');
const subcategory = ref('');
const fileContent = ref('');
const fileName = ref('');
const uploading = ref(false);
const message = ref('');
const messageType = ref<'success' | 'error'>('success');

// 返回
const goBack = () => {
  router.push('/Content');
};

// 处理文件上传
const handleFile = (e: Event) => {
  const target = e.target as HTMLInputElement;
  const file = target.files?.[0];
  if (!file) return;
  
  fileName.value = file.name;
  const reader = new FileReader();
  reader.onload = (e) => {
    fileContent.value = (e.target?.result as string) || '';
  };
  reader.readAsText(file);
};

// 提交上传
const submitUpload = async () => {
  if (!selectedCategory.value) {
    message.value = '请选择分类';
    messageType.value = 'error';
    return;
  }
  if (!fileContent.value) {
    message.value = '请选择文件';
    messageType.value = 'error';
    return;
  }
  
  uploading.value = true;
  message.value = '';
  
  try {
    const res = await fetch('http://localhost:5000/api/upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: selectedCategory.value,
        subcategory: subcategory.value,
        content: fileContent.value,
        filename: fileName.value
      })
    });
    
    const data = await res.json();
    if (res.ok) {
      message.value = `✅ 上传成功！文章ID: ${data.id}`;
      messageType.value = 'success';
      // 清空
      fileContent.value = '';
      fileName.value = '';
      subcategory.value = '';
      (document.getElementById('fileInput') as HTMLInputElement).value = '';
      
      // 2秒后跳转到文章详情
      setTimeout(() => {
        router.push(`/article/${data.id}`);
      }, 1500);
    } else {
      message.value = data.error || '上传失败';
      messageType.value = 'error';
    }
  } catch (e) {
    message.value = '网络错误';
    messageType.value = 'error';
  } finally {
    uploading.value = false;
  }
};
</script>

<template>
  <div class="update-page">
    <button class="back-btn glass" @click="goBack">← 返回</button>
    
    <div class="upload-card glass">
      <h1 class="page-title">📝 上传文章</h1>
      
      <!-- 分类选择 -->
      <div class="form-group">
        <label>选择分类 *</label>
        <select v-model="selectedCategory" class="form-select">
          <option value="">请选择...</option>
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
      </div>
      
      <!-- 子分类 -->
      <div class="form-group">
        <label>子分类（可选）</label>
        <input 
          v-model="subcategory" 
          type="text" 
          class="form-input" 
          placeholder="如：Python/基础"
        />
      </div>
      
      <!-- 文件上传 -->
      <div class="form-group">
        <label>选择 Markdown 文件 *</label>
        <input 
          id="fileInput"
          type="file" 
          accept=".md,.markdown" 
          class="form-file"
          @change="handleFile"
        />
        <p v-if="fileName" class="file-name">📄 {{ fileName }}</p>
      </div>
      
      <!-- 预览 -->
      <div v-if="fileContent" class="preview-section">
        <label>内容预览</label>
        <pre class="preview-content">{{ fileContent.slice(0, 500) }}{{ fileContent.length > 500 ? '...' : '' }}</pre>
      </div>
      
      <!-- 消息 -->
      <div v-if="message" class="message" :class="messageType">
        {{ message }}
      </div>
      
      <!-- 提交按钮 -->
      <button 
        class="submit-btn" 
        :disabled="uploading || !selectedCategory || !fileContent"
        @click="submitUpload"
      >
        <span v-if="uploading">⏳ 上传中...</span>
        <span v-else>🚀 确认上传</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.update-page {
  min-height: 100vh;
  padding: 80px 24px 40px;
  max-width: 600px;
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

.upload-card {
  padding: 32px;
  border-radius: 20px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(255,255,255,0.6);
}

.page-title {
  font-size: 1.6rem;
  color: #2d3748;
  margin-bottom: 24px;
  text-align: center;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 0.9rem;
  color: #4a5568;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-select, .form-input, .form-file {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid rgba(255,255,255,0.6);
  border-radius: 12px;
  background: rgba(255,255,255,0.4);
  font-size: 0.95rem;
  color: #2d3748;
  transition: all 0.3s;
}

.form-select:focus, .form-input:focus {
  outline: none;
  border-color: #ff69b4;
  box-shadow: 0 0 0 3px rgba(255,105,180,0.15);
}

.file-name {
  margin-top: 8px;
  font-size: 0.85rem;
  color: #ff69b4;
}

.preview-section {
  margin: 20px 0;
}

.preview-section label {
  display: block;
  font-size: 0.9rem;
  color: #4a5568;
  margin-bottom: 8px;
}

.preview-content {
  padding: 16px;
  background: rgba(0,0,0,0.03);
  border-radius: 12px;
  font-size: 0.85rem;
  color: #666;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
  word-break: break-all;
}

.message {
  padding: 12px 16px;
  border-radius: 10px;
  margin-bottom: 20px;
  font-size: 0.9rem;
}

.message.success {
  background: rgba(72, 187, 120, 0.15);
  color: #276749;
  border: 1px solid rgba(72, 187, 120, 0.3);
}

.message.error {
  background: rgba(245, 101, 101, 0.15);
  color: #c53030;
  border: 1px solid rgba(245, 101, 101, 0.3);
}

.submit-btn {
  width: 100%;
  padding: 14px 24px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(135deg, #ff69b4, #da70d6);
  color: white;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(255,105,180,0.3);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .update-page { padding: 60px 16px 30px; }
  .upload-card { padding: 24px; }
}
</style>
