import os

import httpx
from dotenv import load_dotenv

PRECIO_TOKENS: dict[str, float] = {
    "Input": 0.10,
    "Output": 0.50,
}

TOKENS_POR_PRECIO = 1_000_000

load_dotenv()

API_URL = "https://api.anthropic.com/v1/messages"


def preguntar(pregunta: str) -> str:
    respuesta = httpx.post(
        API_URL,
        headers={
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-haiku-5-5",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": pregunta}],
        },
        timeout=30,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    uso = datos["usage"]
    for bloque in datos["content"]:
        if bloque["type"] == "text":
            print(
                f"input_tokens: {uso['input_tokens']} | output_tokens: {uso['output_tokens']}"
            )
            tasa = (
                uso["input_tokens"] * PRECIO_TOKENS["Input"]
                + uso["output_tokens"] * PRECIO_TOKENS["Output"]
            ) / TOKENS_POR_PRECIO
            print(f"Precio total USD: {tasa:.7f}")
            return bloque["text"]

    raise ValueError("No se tuvo respuesta")


if __name__ == "__main__":
    PREGUNTA = """Clasificá cada transferencia como SOSPECHOSA o NO SOSPECHOSA.

    Umbrales de alto valor: PYG 50.000.000 y USD 10.000.

    Es sospechosa si cumple al menos una de estas condiciones:
    - Iguala o supera el umbral y la cuenta destino tiene menos de 30 días.
    - Es parte de 3 o más envíos en 24 horas al mismo destino, cada uno apenas
    por debajo del umbral (posible fraccionamiento).

    Transferencias (origen, destino, monto, fecha y hora, antigüedad del destino):
    1. 111, 222, PYG 500.000, 07/12 09:00, 3 años
    2. 333, 444, PYG 49.900.000, 07/12 10:00, 5 días
    3. 333, 444, PYG 49.800.000, 07/12 10:20, 5 días
    4. 333, 444, PYG 49.900.000, 07/12 10:45, 5 días
    5. 555, 666, USD 15.000, 07/12 11:00, 2 días

    Respondé una línea por transferencia, sin introducción:
    número | clasificación | motivo breve"""

    try:
        print(preguntar(PREGUNTA))
    except httpx.HTTPStatusError as error:
        motivos = {401: "No Autorizado", 429: "Demasiadas solicitudes"}
        codigo = error.response.status_code
        motivo = motivos.get(codigo, "Error al llamar a API, verifique")
        print(f"Error {codigo}: {motivo}")
        print(f"Detalle: {error.response.text}")
        # ("Error al llamar a API, verificar: ", error)
    except httpx.TimeoutException as error:
        print("Reintentar en unos minutos: ", error)
    except httpx.RequestError as error:
        print("No se pudo conectar a la API, verifique: ", error)
    except ValueError as error:
        print("No llegó texto: ", error)
    except KeyError as error:
        print("Falta un dato: ", error)
