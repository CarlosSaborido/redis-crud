from datetime import datetime
from redis_client import (
    CHANNEL_NAME,
    META_KEY,
    RANKING_KEY,
    display_name,
    get_client,
)

INVALID_TAG_MSG = (
    "Formato inválido. Usa 'nombre#id' donde 'nombre' no esté vacío "
    "y 'id' tenga exactamente 5 caracteres alfanuméricos (ej. Ana#A1b2C)."
)


def notify_update(client, message: str) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    summary = f"[{timestamp}] {message}"
    client.hset(META_KEY, "last_event", summary)
    client.publish(CHANNEL_NAME, summary)


def parse_player_tag(raw_input: str) -> str | None:
    """
    Valida y devuelve 'nombre#id' conservando mayúsculas/minúsculas.
    - nombre: cualquier carácter (no vacío tras quitar espacios externos).
    - id: exactamente 5 caracteres alfanuméricos (A-Z, a-z, 0-9).
    """
    tag = raw_input.strip()
    if "#" not in tag:
        return None

    name_part, id_part = tag.split("#", 1)
    name = name_part.strip()
    player_id = id_part.strip()

    if not name or len(player_id) != 5 or not player_id.isalnum():
        return None

    return f"{name}#{player_id}"


def prompt_player_tag(prompt_text: str) -> str | None:
    raw = input(prompt_text)
    player_tag = parse_player_tag(raw)
    if not player_tag:
        print(INVALID_TAG_MSG)
        return None
    return player_tag


def create_player(client) -> None:
    player_tag = prompt_player_tag("Jugador (nombre#id, ej. Ana#A1b2C): ")
    if not player_tag:
        return

    if client.zscore(RANKING_KEY, player_tag) is not None:
        print(f"'{player_tag}' ya existe. Usa la opción de actualizar.")
        return

    try:
        score = float(input("Puntuación inicial: ").strip())
    except ValueError:
        print("Introduce un número válido.")
        return

    visible = display_name(player_tag)
    client.zadd(RANKING_KEY, {player_tag: score})
    notify_update(client, f"Creado {visible} ({player_tag}) con {score:g} pts")
    print(f"Jugador '{visible}' [{player_tag}] añadido.")


def read_scores(client) -> None:
    print("\n1. Ver puntuación de un jugador (nombre#id)")
    print("2. Ver todos los jugadores (mayor a menor)")
    option = input("Elige opción: ").strip()

    if option == "1":
        player_tag = prompt_player_tag("Jugador a buscar (nombre#id): ")
        if not player_tag:
            return

        visible = display_name(player_tag)
        score = client.zscore(RANKING_KEY, player_tag)
        if score is None:
            print(f"No se encontró a '{visible}' [{player_tag}].")
        else:
            rank = client.zrevrank(RANKING_KEY, player_tag)
            pos = (rank + 1) if rank is not None else "-"
            print(f"{visible} [{player_tag}] -> Posición #{pos} | Puntuación: {score:g}")
    elif option == "2":
        items = client.zrevrange(RANKING_KEY, 0, -1, withscores=True)
        if not items:
            print("No hay puntuaciones registradas.")
            return
        for idx, (player_tag, score) in enumerate(items, start=1):
            print(f"#{idx} {display_name(player_tag)} ({player_tag}): {score:g}")
    else:
        print("Opción no válida.")


def update_player(client) -> None:
    player_tag = prompt_player_tag("Jugador a actualizar (nombre#id): ")
    if not player_tag:
        return

    current = client.zscore(RANKING_KEY, player_tag)
    if current is None:
        print(f"No existe el jugador '{player_tag}'.")
        return

    visible = display_name(player_tag)
    print(f"Puntuación actual de {visible} ({player_tag}): {current:g}")
    print("1. Establecer nueva puntuación")
    print("2. Sumar/restar puntos (incremento)")
    mode = input("Elige modo: ").strip()

    try:
        value = float(input("Valor: ").strip())
    except ValueError:
        print("Introduce un número válido.")
        return

    if mode == "1":
        client.zadd(RANKING_KEY, {player_tag: value})
        notify_update(client, f"{visible} ahora tiene {value:g} pts")
        print("Puntuación actualizada.")
    elif mode == "2":
        new_score = client.zincrby(RANKING_KEY, value, player_tag)
        notify_update(client, f"{visible} ({value:+g} pts) -> {new_score:g} pts")
        print(f"Nueva puntuación: {new_score:g}")
    else:
        print("Modo no válido.")


def delete_player(client) -> None:
    player_tag = prompt_player_tag("Jugador a borrar (nombre#id): ")
    if not player_tag:
        return

    visible = display_name(player_tag)
    removed = client.zrem(RANKING_KEY, player_tag)
    if removed:
        notify_update(client, f"Eliminado {visible}")
        print(f"'{visible}' [{player_tag}] eliminado del ranking.")
    else:
        print(f"No se encontró a '{visible}' [{player_tag}].")


def main() -> None:
    client = get_client()
    client.ping()
    print("Conectado a Redis correctamente.")

    actions = {
        "1": ("Crear jugador", create_player),
        "2": ("Leer puntuación / listado", read_scores),
        "3": ("Actualizar puntuación", update_player),
        "4": ("Borrar jugador", delete_player),
    }

    try:
        while True:
            print("\n--- CRUD RANKING ---")
            for key, (label, _) in actions.items():
                print(f"{key}. {label}")
            print("0. Salir")

            choice = input("Selecciona una opción: ").strip()
            if choice == "0":
                break
            action = actions.get(choice)
            if action:
                action[1](client)
            else:
                print("Opción no válida.")
    except KeyboardInterrupt:
        print("\nSaliendo del CRUD...")
    finally:
        client.close()


if __name__ == "__main__":
    main()