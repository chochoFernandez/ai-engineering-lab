from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Transferencia:
    origen: str
    destino: str
    monto: Decimal
    moneda: str = "PYG"

    def es_alto_valor(self, umbral: Decimal = Decimal(50000000)) -> bool:
        return self.monto >= umbral

    def __post_init__(self) -> None:
        if self.monto <= 0:
            raise ValueError("El monto debe ser mayor a cero.")
        if self.origen == self.destino:
            raise ValueError("No se puede transferir al mismo destino.")


def total_por_moneda(lista: list[Transferencia]) -> dict[str, Decimal]:
    totales: dict[str, Decimal] = {}
    for t in lista:
        moneda_actual = t.moneda
        if moneda_actual not in totales:
            totales[moneda_actual] = Decimal(0)
        totales[moneda_actual] += t.monto
    return totales


def main() -> None:
    t = Transferencia("001-123", "002-456", Decimal(1500000))
    print(t)
    transferencias = [
        Transferencia("111", "222", Decimal(500000)),
        Transferencia("333", "444", Decimal(500), "USD"),
        Transferencia("555", "666", Decimal(300000)),
        Transferencia("777", "888", Decimal(200), "USD"),
    ]
    totales = total_por_moneda(transferencias)
    print(totales)
    print("¿Alto valor?", t.es_alto_valor())

    datos_invalidos = [
        ("123", "123", Decimal(100000)),
        ("123", "321", Decimal(-1)),
    ]

    for origen, destino, monto in datos_invalidos:
        try:
            Transferencia(origen, destino, monto)
        except ValueError as error:
            print("Transferencia rechazada:", error)


if __name__ == "__main__":
    main()
