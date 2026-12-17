import os
import time
from redis_client import (
    CHANNEL_NAME,
    META_KEY,
    RANKING_KEY,
    display_name,
    get_client,
)


""" 
funcion que limpia la consola!!

-> indica que no va a devolver nada es una funcion sin return!!
"""
def clear_console() -> None:
    os.system("cls" if os.name == "nt" else "clear")

# 

""" 
Regoge y muestra los primeros 15 jugadores de la base de datos ordenados de mayor a menor
el último cambio
mostrando los numeros con decimales o enteros
"""
def render_ranking(client) -> None:
    top = client.zrevrange(RANKING_KEY, 0, 14, withscores=True)
    
    #Muestra el ultimo evento o modificación del ranking
    #
    last_event = client.hget(META_KEY, "last_event") or "Sin eventos aún"
    clear_console()#Llamada a la limpieza de consola
    
    # ZREVRANGE con WITHSCORES devuelve de mayor a menor puntuación los primeros 15 jugadores
    #withscores=true, true indica que devuelve cada elementojunto con su puntuacion en lista de tupla
    #




    print("=== RANKING DE PUNTUACIONES EN TIEMPO REAL ===")
    print(f"Último cambio: {last_event}")
    print("-" * 46)

    if not top:
        print("Todavía no hay jugadores en el ranking.")
    else:
        print(f"{'POS':<5} {'JUGADOR':<20} {'PUNTOS':>10}")
        print("-" * 46)
        for idx, (player, score) in enumerate(top, start=1):
            visible_name = display_name(player)
            score_fmt = int(score) if float(score).is_integer() else score
            print(f"#{idx:<4} {visible_name:<20} {score_fmt:>10}")

    print("-" * 46)
    print("Escuchando cambios en tiempo real... (Ctrl + C para salir)")


def main() -> None:
    client = get_client()
    client.ping()

    pubsub = client.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe(CHANNEL_NAME)

    render_ranking(client)

    try:
        while True:
            # Espera hasta 5 segundos por un evento; si no hay, sigue limpio
            msg = pubsub.get_message(timeout=5.0)
            if msg and msg.get("type") == "message":
                render_ranking(client)
            time.sleep(0.05)
    except KeyboardInterrupt:
        print("\nCerrando visor de ranking...")
    finally:
        pubsub.close()
        client.close()


if __name__ == "__main__":
    main()