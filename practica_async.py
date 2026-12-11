import asyncio
import os
import sys
import time

import httpx
from dotenv import load_dotenv

load_dotenv()


API_URL = "https://api.anthropic.com/v1/messages"


async def preguntar(
    cliente: httpx.AsyncClient, pregunta: str, modelo: str = "claude-haiku-5-5"
) -> str:
    respuesta = await cliente.post(
        API_URL,
        json={
            "model": modelo,
            "max_tokens": 300,
            "messages": [{"role": "user", "content": pregunta}],
        },
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    if datos["stop_reason"] == "max_tokens":
        print(f"Se cortó por límite de tokens: {pregunta}")
    for bloque in datos["content"]:
        if bloque["type"] == "text":
            return bloque["text"]

    raise ValueError("No se tuvo respuesta")


async def main() -> None:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit("Falta ANTHROPIC_API_KEY en el .env")
    async with httpx.AsyncClient(
        timeout=30,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    ) as cliente:
        inicio = time.perf_counter()
        preguntas = [
            "Qué es KYC? En una oración.",
            "Qué es el fraccionamiento, en prevención de lavado de dinero? En una oración.",
            "Qué es el lavado de dinero? En una oración.",
        ]

        resultados = await asyncio.gather(
            *[preguntar(cliente, pregunta) for pregunta in preguntas],
            return_exceptions=True,
        )
        for pregunta, resultado in zip(preguntas, resultados):
            print(f"Pregunta: {pregunta}")
            if isinstance(resultado, httpx.HTTPStatusError):
                print(
                    f"Falló: {resultado.response.status_code}: {resultado.response.text}"
                )
            elif isinstance(resultado, Exception):
                print(f"Falló {resultado}")
            else:
                print(resultado)
        print(f"1. Tardó {time.perf_counter() - inicio:.1f} s")


if __name__ == "__main__":
    asyncio.run(main())
