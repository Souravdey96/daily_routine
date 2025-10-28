from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Configure SQLite database
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'routine.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Task Model with from_time and to_time
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    from_time = db.Column(db.String(10), nullable=False)
    to_time = db.Column(db.String(10), nullable=False)
    task = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'from_time': self.from_time,
            'to_time': self.to_time,
            'task': self.task,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

# Create database tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

# API to get all tasks
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.order_by(Task.from_time).all()
    return jsonify([task.to_dict() for task in tasks])

# API to add a new task
@app.route('/api/tasks', methods=['POST'])
def add_task():
    data = request.get_json()
    
    if not data or 'from_time' not in data or 'to_time' not in data or 'task' not in data:
        return jsonify({'error': 'Invalid data'}), 400
    
    new_task = Task(from_time=data['from_time'], to_time=data['to_time'], task=data['task'])
    db.session.add(new_task)
    db.session.commit()
    
    return jsonify(new_task.to_dict()), 201

# API to update a task
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Invalid data'}), 400
    
    if 'from_time' in data:
        task.from_time = data['from_time']
    if 'to_time' in data:
        task.to_time = data['to_time']
    if 'task' in data:
        task.task = data['task']
    
    db.session.commit()
    return jsonify(task.to_dict())

# API to delete a task
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Task deleted successfully'}), 200

if __name__ == '__main__':
    app.run(debug=True)
