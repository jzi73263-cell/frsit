from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os

app = Flask(__name__, static_folder='static')
DATABASE = 'data.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/items', methods=['GET'])
def get_items():
    conn = get_db()
    items = conn.execute('SELECT * FROM items ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify([dict(item) for item in items])

@app.route('/api/items', methods=['POST'])
def add_item():
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    if name:
        conn = get_db()
        cursor = conn.execute('INSERT INTO items (name, description) VALUES (?, ?)', (name, description))
        conn.commit()
        item_id = cursor.lastrowid
        conn.close()
        return jsonify({'id': item_id, 'name': name, 'description': description}), 201
    return jsonify({'error': 'Name is required'}), 400

@app.route('/api/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    conn = get_db()
    conn.execute('DELETE FROM items WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/items/<int:id>', methods=['PUT'])
def update_item(id):
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    conn = get_db()
    conn.execute('UPDATE items SET name = ?, description = ? WHERE id = ?', (name, description, id))
    conn.commit()
    conn.close()
    return jsonify({'id': id, 'name': name, 'description': description})

if __name__ == '__main__':
    init_db()
    print("=" * 40)
    print("服务器已启动!")
    print("请在浏览器打开: http://127.0.0.1:5555")
    print("=" * 40)
    app.run(debug=False, host='127.0.0.1', port=5555)
