#!/usr/bin/env python3
"""
博客后端 API - 使用 docker exec 执行 MySQL
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import subprocess
import json

app = Flask(__name__)
CORS(app)

def run_mysql(query, db='blog'):
    """通过 docker exec 执行 MySQL 查询"""
    cmd = [
        'docker', 'exec', '-i', 'mysql',
        'mysql', '-uroot', '-pZq//02089754',
        '-N', '-B', '--raw', '-e', query, db
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"MySQL Error: {result.stderr}")
            return None
        return result.stdout
    except Exception as e:
        print(f"Error: {e}")
        return None

@app.route('/')
def index():
    return jsonify({'message': '博客 API 服务运行中', 'version': '1.0'})

@app.route('/api/categories')
def get_categories():
    """获取所有分类"""
    output = run_mysql("SELECT id, name, description, article_count FROM categories ORDER BY article_count DESC;")
    if output is None:
        return jsonify({'error': '数据库查询失败'}), 500
    
    categories = []
    for line in output.strip().split('\n'):
        if '\t' in line:
            parts = line.split('\t')
            categories.append({
                'id': int(parts[0]),
                'name': parts[1],
                'description': parts[2] if len(parts) > 2 and parts[2] else None,
                'article_count': int(parts[3]) if len(parts) > 3 else 0
            })
    return jsonify(categories)

@app.route('/api/articles')
def get_articles():
    """获取文章列表"""
    category_id = request.args.get('category_id')
    search = request.args.get('search', '')
    
    sql = """
        SELECT a.id, a.title, a.slug, a.summary, a.category_id, 
               a.word_count, a.created_at, a.updated_at,
               c.name as category_name
        FROM articles a
        LEFT JOIN categories c ON a.category_id = c.id
        WHERE 1=1
    """
    
    if category_id:
        sql += f" AND a.category_id = {int(category_id)}"
    
    if search:
        # 简单处理搜索（避免 SQL 注入）
        search = search.replace("'", "''")
        sql += f" AND (a.title LIKE '%{search}%' OR a.summary LIKE '%{search}%')"
    
    sql += " ORDER BY a.created_at DESC, a.id DESC LIMIT 200;"
    
    output = run_mysql(sql)
    if output is None:
        return jsonify({'error': '数据库查询失败'}), 500
    
    articles = []
    for line in output.strip().split('\n'):
        if '\t' in line:
            parts = line.split('\t')
            if len(parts) >= 9:
                try:
                    articles.append({
                        'id': int(parts[0].strip()) if parts[0].strip() else 0,
                        'title': parts[1] if parts[1] else '',
                        'slug': parts[2] if parts[2] else '',
                        'summary': parts[3] if parts[3] else '暂无描述',
                        'category_id': int(parts[4].strip()) if parts[4].strip() else None,
                        'word_count': int(parts[5].strip()) if parts[5].strip() else 0,
                        'created_at': parts[6] if parts[6] else None,
                        'updated_at': parts[7] if parts[7] else None,
                        'category_name': parts[8] if parts[8] else '未分类'
                    })
                except ValueError:
                    continue
    return jsonify(articles)

@app.route('/api/articles/<int:article_id>')
def get_article(article_id):
    """获取单篇文章详情"""
    sql = f"""
        SELECT a.*, c.name as category_name
        FROM articles a
        LEFT JOIN categories c ON a.category_id = c.id
        WHERE a.id = {article_id}
        LIMIT 1;
    """
    
    output = run_mysql(sql)
    if output is None:
        return jsonify({'error': '数据库查询失败'}), 500
    
    lines = output.strip().split('\n')
    if not lines or '\t' not in lines[0]:
        return jsonify({'error': '文章不存在'}), 404
    
    parts = lines[0].split('\t')
    article = {
        'id': int(parts[0]),
        'title': parts[1],
        'slug': parts[2],
        'content': parts[3] if len(parts) > 3 else '',
        'summary': parts[4] if len(parts) > 4 else '',
        'category_id': int(parts[5]) if len(parts) > 5 and parts[5] else None,
        'word_count': int(parts[6]) if len(parts) > 6 and parts[6] else 0,
        'file_path': parts[7] if len(parts) > 7 else '',
        'created_at': parts[8] if len(parts) > 8 else None,
        'updated_at': parts[9] if len(parts) > 9 else None,
        'category_name': parts[10] if len(parts) > 10 else '未分类'
    }
    return jsonify(article)

if __name__ == '__main__':
    print("🚀 启动博客 API 服务...")
    print("📡 地址: http://localhost:5000")
    print("📚 文章列表: http://localhost:5000/api/articles")
    print("📂 分类列表: http://localhost:5000/api/categories")
    app.run(host='0.0.0.0', port=5000, debug=True)
