#!/usr/bin/env python3
"""
博客后端 API - 支持 category + subcategory 结构
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import subprocess

app = Flask(__name__)
CORS(app)

def run_mysql(query):
    cmd = ['docker', 'exec', '-i', 'mysql', 'mysql', '-uroot', '-pZq//02089754', '-N', '-B', '--raw', '-e', query, 'blog']
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            return None
        return result.stdout
    except:
        return None

def get_columns(table):
    output = run_mysql(f"DESCRIBE {table};")
    if not output: return []
    return [line.split('\t')[0] for line in output.strip().split('\n') if line]

@app.route('/')
def index():
    return jsonify({'message': '博客 API v2.0', 'version': '2.0'})

@app.route('/api/categories')
def get_categories():
    """获取分类结构"""
    output = run_mysql("SELECT category, subcategory FROM articles ORDER BY category, subcategory;")
    if not output: return jsonify([])
    
    # 构建层级结构
    cats = {}
    for line in output.strip().split('\n'):
        parts = line.split('\t')
        if len(parts) >= 1:
            cat = parts[0] if parts[0] else '其他'
            sub = parts[1] if len(parts) > 1 and parts[1] else ''
            
            if cat not in cats:
                cats[cat] = {'name': cat, 'subs': set(), 'count': 0}
            
            if sub:
                cats[cat]['subs'].add(sub)
            cats[cat]['count'] += 1
    
    result = []
    for cat in sorted(cats.keys()):
        result.append({
            'name': cat,
            'count': cats[cat]['count'],
            'subcategories': sorted(list(cats[cat]['subs'])) if cats[cat]['subs'] else []
        })
    
    return jsonify(result)

@app.route('/api/articles')
def get_articles():
    """获取文章列表，支持分类筛选"""
    category = request.args.get('category', '')
    subcategory = request.args.get('subcategory', '')
    search = request.args.get('search', '')
    
    sql = "SELECT id, title, category, subcategory, created_at FROM articles WHERE 1=1"
    params = []
    
    if category:
        sql += f" AND category = '{category}'"
    if subcategory:
        sql += f" AND subcategory = '{subcategory}'"
    if search:
        sql += f" AND (title LIKE '%{search}%' OR content LIKE '%{search}%')"
    
    sql += " ORDER BY created_at DESC LIMIT 200;"
    
    output = run_mysql(sql)
    if not output: return jsonify([])
    
    articles = []
    for line in output.strip().split('\n'):
        if '\t' not in line: continue
        parts = line.split('\t')
        if len(parts) >= 4:
            articles.append({
                'id': parts[0],
                'title': parts[1],
                'category': parts[2] if len(parts) > 2 else '',
                'subcategory': parts[3] if len(parts) > 3 else '',
                'created_at': parts[4] if len(parts) > 4 else ''
            })
    
    return jsonify(articles)

@app.route('/api/article/<int:article_id>')
def get_article(article_id):
    """获取文章详情"""
    output = run_mysql(f"SELECT * FROM articles WHERE id = {article_id} LIMIT 1;")
    
    if not output or '\t' not in output:
        return jsonify({'error': '文章不存在'}), 404
    
    cols = get_columns('articles')
    parts = output.strip().split('\t')
    
    article = {}
    for i, col in enumerate(cols):
        article[col] = parts[i] if i < len(parts) else ''
    
    return jsonify(article)

@app.route('/api/contributions')
def get_contributions():
    """获取贡献数据"""
    output = run_mysql("SELECT DATE(created_at) as date, COUNT(*) as count FROM articles GROUP BY DATE(created_at) ORDER BY date;")
    if not output: return jsonify([])
    result = []
    for line in output.strip().split('\n'):
        if '\t' not in line: continue
        parts = line.split('\t')
        result.append({
            'date': parts[0],
            'count': int(parts[1]) if len(parts) > 1 and parts[1] else 0
        })
    return jsonify(result)

@app.route('/api/upload', methods=['POST'])
def upload_article():
    """上传文章"""
    import json, re, base64, os
    from datetime import datetime
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '缺少数据'}), 400
    
    category = data.get('category', '其他')
    subcategory = data.get('subcategory', '').strip()
    content = data.get('content', '')
    filename = data.get('filename', '')
    
    if not content:
        return jsonify({'error': '内容为空'}), 400
    
    # 提取标题
    m = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    title = m.group(1).strip() if m else os.path.splitext(filename)[0] if filename else '未命名'
    
    # 处理图片 Base64
    content = process_images_upload(content)
    
    # 转义
    def esc(s):
        s = str(s).replace('\\', '\\\\').replace("'", "\\'").replace('\r', '').replace('\t', '\\t')
        return s.replace('\n', '\\n')
    
    sql = f"INSERT INTO articles (category, subcategory, title, content) VALUES ('{esc(category)}', '{esc(subcategory)}', '{esc(title)}', '{esc(content)}');"
    
    run_mysql(sql)
    
    # 用 max(id) 获取刚插入的ID
    id_output = run_mysql("SELECT MAX(id) FROM articles;")
    article_id = int(id_output.strip()) if id_output and id_output.strip() else 0
    
    return jsonify({'id': article_id, 'title': title, 'category': category})

def process_images_upload(content):
    """处理上传内容中的图片"""
    return content  # 暂不处理，保持原样

if __name__ == '__main__':
    print("🚀 博客 API 启动...")
    print("📡 http://localhost:5000")
    print("📂 /api/categories - 分类结构")
    print("📄 /api/articles?category=xxx - 文章列表")
    print("📖 /api/article/{id} - 文章详情")
    print("📊 /api/contributions - 贡献数据")
    print("📤 /api/upload - 上传文章")
    app.run(host='0.0.0.0', port=5000, debug=True)