"""
博客后端 API - 连接 MySQL 数据库
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'Zq//02089754',
    'database': 'blog',
    'charset': 'utf8mb4'
}

def get_db():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)

@app.route('/')
def index():
    return jsonify({'message': '博客 API 服务运行中', 'version': '1.0'})

@app.route('/api/categories')
def get_categories():
    """获取所有分类"""
    try:
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT id, name, description, article_count FROM categories ORDER BY article_count DESC")
        categories = cursor.fetchall()
        cursor.close()
        db.close()
        return jsonify(categories)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/articles')
def get_articles():
    """获取文章列表"""
    try:
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        
        # 支持按分类筛选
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
        params = []
        
        if category_id:
            sql += " AND a.category_id = %s"
            params.append(category_id)
        
        if search:
            sql += " AND (a.title LIKE %s OR a.summary LIKE %s)"
            params.extend([f'%{search}%', f'%{search}%'])
        
        sql += " ORDER BY a.created_at DESC, a.id DESC LIMIT 200"
        
        cursor.execute(sql, params)
        articles = cursor.fetchall()
        
        # 转换日期为字符串
        for article in articles:
            if article.get('created_at'):
                article['created_at'] = article['created_at'].isoformat() if hasattr(article['created_at'], 'isoformat') else str(article['created_at'])
            if article.get('updated_at'):
                article['updated_at'] = article['updated_at'].isoformat() if hasattr(article['updated_at'], 'isoformat') else str(article['updated_at'])
        
        cursor.close()
        db.close()
        return jsonify(articles)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/articles/<int:article_id>')
def get_article(article_id):
    """获取单篇文章详情"""
    try:
        db = get_db()
        cursor = db.cursor(pymysql.cursors.DictCursor)
        
        cursor.execute("""
            SELECT a.*, c.name as category_name
            FROM articles a
            LEFT JOIN categories c ON a.category_id = c.id
            WHERE a.id = %s
        """, (article_id,))
        
        article = cursor.fetchone()
        cursor.close()
        db.close()
        
        if article:
            if article.get('created_at'):
                article['created_at'] = article['created_at'].isoformat() if hasattr(article['created_at'], 'isoformat') else str(article['created_at'])
            if article.get('updated_at'):
                article['updated_at'] = article['updated_at'].isoformat() if hasattr(article['updated_at'], 'isoformat') else str(article['updated_at'])
            return jsonify(article)
        else:
            return jsonify({'error': '文章不存在'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 启动博客 API 服务...")
    print("📡 地址: http://localhost:5000")
    print("📚 文章列表: http://localhost:5000/api/articles")
    print("📂 分类列表: http://localhost:5000/api/categories")
    app.run(host='0.0.0.0', port=5000, debug=True)
