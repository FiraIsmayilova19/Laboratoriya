import json
import time
from kafka import KafkaProducer, KafkaConsumer

bootstrap = "localhost:9092"
topic = "lab7_json"

producer = KafkaProducer(
    bootstrap_servers=bootstrap,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    key_serializer=lambda k: str(k).encode("utf-8"),
    acks="all",
    retries=5,
)

for i in range(1, 6):
    msg = {"id": i, "name": f"user_{i}", "score": 70 + i, "ts": int(time.time())}
    producer.send(topic, key=i, value=msg)
producer.flush()

consumer = KafkaConsumer(
    topic,
    bootstrap_servers=bootstrap,
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="lab7_group",
    value_deserializer=lambda v: json.loads(v.decode("utf-8")),
    key_deserializer=lambda k: k.decode("utf-8") if k else None,
)

t0 = time.time()
for m in consumer:
    print({"topic": m.topic, "partition": m.partition, "offset": m.offset, "key": m.key, "value": m.value})
    if time.time() - t0 > 10:
        break

consumer.close()
producer.close()
