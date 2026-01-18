import os
import json
import time
import pika
import redis
from PIL import Image, ImageFilter

BROKER_URL = os.environ.get('BROKER_URL', 'amqp://guest:guest@localhost:5672/')
REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
INPUT_DIR = "/app/dane_wejsciowe"
OUTPUT_DIR = "/app/wyniki"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

r = redis.from_url(REDIS_URL)

def process_real_image(image_name):
    input_path = os.path.join(INPUT_DIR, image_name)
    output_path = os.path.join(OUTPUT_DIR, f"processed_{image_name}")

    print(f" [?] DIAGNOSTYKA: Sprawdzam folder {INPUT_DIR}")
    try:
        files = os.listdir(INPUT_DIR)
        print(f" [?] PLIKI W FOLDERZE: {files}")
    except Exception as e:
        print(f" [!!!] Nie mogę otworzyć folderu wejściowego: {e}")
        raise e

    if image_name not in files:
        files_lower = {f.lower(): f for f in files}
        if image_name.lower() in files_lower:
            image_name = files_lower[image_name.lower()]
            input_path = os.path.join(INPUT_DIR, image_name)
            print(f" [!] Znaleziono plik pod inną nazwą (wielkość liter): {image_name}")
        else:
            raise FileNotFoundError(f"Nie ma pliku '{image_name}'! Widzę tylko: {files}")

    print(f" [x] Przetwarzam: {input_path}")
    
    try:
        with Image.open(input_path) as img:
            img = img.convert("L")
            img = img.filter(ImageFilter.GaussianBlur(3))
            img.save(output_path)
        print(f" [V] SUKCES! Zapisano w: {output_path}")
    except Exception as e:
        print(f" [!!!] Błąd przetwarzania obrazu: {e}")
        raise e
    
    return f"processed_{image_name}"

def callback(ch, method, properties, body):
    data = json.loads(body)
    task_id = data['task_id']
    image_name = data['image_name']

    print(f" [!] Otrzymano zadanie: {image_name}")
    r.hset(f"task:{task_id}", "status", "processing")
    
    try:
        result_name = process_real_image(image_name)
        status = "completed"
        r.hset(f"task:{task_id}", mapping={"status": status, "result": result_name})
    except Exception as e:
        print(f" [X] Zadanie nieudane: {e}")
        r.hset(f"task:{task_id}", mapping={"status": "error", "error": str(e)})

    ch.basic_ack(delivery_tag=method.delivery_tag)

def start_consuming():
    print(" [*] Worker startuje...")
    
    params = pika.URLParameters(BROKER_URL)
    while True:
        try:
            connection = pika.BlockingConnection(params)
            print(" [*] Połączono z RabbitMQ!")
            break
        except pika.exceptions.AMQPConnectionError:
            print(" [!] RabbitMQ jeszcze nie gotowy. Czekam 5 sekund...")
            time.sleep(5)

    channel = connection.channel()
    channel.queue_declare(queue='task_queue', durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='task_queue', on_message_callback=callback)
    
    print(" [*] Czekam na wiadomości. Wrzuć pliki do folderu 'dane_wejsciowe'!")
    channel.start_consuming()

if __name__ == "__main__":
    start_consuming()