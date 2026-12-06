from ..stage1.isa import ADDRESS_BITS, MIN_OPERAND


MAX_ADDRESS = (1 << ADDRESS_BITS) - 1
EMPTY_CELL = 0


class DataMemory:
    """Хранит данные отдельно от байтов программы."""

    def __init__(self) -> None:
        self._cells: dict[int, int] = {}

    def read(self, address: int) -> int:
        return self._cells.get(address, EMPTY_CELL)

    def write(self, address: int, value: int) -> None:
        self._cells[address] = value

    def dump(self, start: int, end: int) -> dict[int, int]:
        """Возвращает срез памяти с обеими границами включительно."""
        if not MIN_OPERAND <= start <= end <= MAX_ADDRESS:
            raise ValueError(
                f"Ожидается диапазон от {MIN_OPERAND} до {MAX_ADDRESS}, "
                "начальный адрес не должен превышать конечный"
            )
        addresses = range(start, end + 1)
        return {address: self.read(address) for address in addresses}
