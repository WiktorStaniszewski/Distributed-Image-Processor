import os
import json
import uuid
from flask import Flask, request, jsonify
import pika
import redis

app = Flask(__name__)

BROKER_URL = os.environ.get('BROKER_URL', 'amqp://guest:guest@localhost:5672/')
REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')

r = redis.from_url(REDIS_URL)

def get_rabbitmq_channel():
    params = pika.URLParameters(BROKER_URL)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue='task_queue', durable=True)
    return connection, channel
   
@app.route('/')
def index():
    return "System Przetwarzania Rozproszonego działa!"

@app.route('/process', methods=['POST'])
def process_data():
    data = request.json
    image_name = data.get('image_name', 'unknown.jpg')
    
    task_id = str(uuid.uuid4())
    
    r.hset(f"task:{task_id}", mapping={"status": "queued", "image": image_name})
    
    connection, channel = get_rabbitmq_channel()
    message = json.dumps({'task_id': task_id, 'image_name': image_name})
    
    channel.basic_publish(
        exchange='',
        routing_key='task_queue',
        body=message,
        properties=pika.BasicProperties(
            delivery_mode=2, 
        ))
    
    connection.close()
    
    return jsonify({"message": "Zadanie przyjęte", "task_id": task_id}), 202

@app.route('/status/<task_id>', methods=['GET'])
def get_status(task_id):
    task = r.hgetall(f"task:{task_id}")
    if not task:
        return jsonify({"error": "Nie znaleziono zadania"}), 404
        
    task_decoded = {k.decode('utf-8'): v.decode('utf-8') for k, v in task.items()}
    return jsonify(task_decoded)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)