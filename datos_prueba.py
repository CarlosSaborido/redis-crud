from datetime import datetime
from redis_client import CHANNEL_NAME, META_KEY, RANKING_KEY, get_client

SAMPLE_SCORES = {
    "Elena#A9x2K": 3250,
    "Marco#7mP4L": 2840,
    "Elena#Q3z8R": 2190,
    "Nuria#5vB1N": 1950,
    "Rubén#8cT6W": 1710,
    "Carla#2jH9Y": 1380,
    "Óscar#4kD7M": 960,
    "Inés#6pF3X": 640,
}


def main() -> None:
    client = get_client()
    client.ping()

    client.zadd(RANKING_KEY, SAMPLE_SCORES)
    msg = f"[{datetime.now().strftime('%H:%M:%S')}] Cargados {len(SAMPLE_SCORES)} jugadores de prueba"
    client.hset(META_KEY, "last_event", msg)
    client.publish(CHANNEL_NAME, msg)

    print("Datos de prueba insertados correctamente.")
    client.close()


if __name__ == "__main__":
    main()