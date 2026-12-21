
import readchar  # type: ignore
from readchar import key


DIGITS = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."}
OPERATORS = {"+", "-", "*", "/"}
WIDTH = 16


def update_number(buffer: str, touch: str) -> str:
    if touch == key.BACKSPACE:
        buffer = buffer[:-1]

        return "0" if not buffer else buffer

    if touch == "." and "." in buffer:
        return buffer

    if buffer == "0" and touch != ".":
        return touch

    return buffer + touch


def calculate(a: float, operator: str, b: float) -> float:
    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    if operator == "*":
        return a * b
    if operator == "/":
        return a / b if b != 0 else 0.0

    return b


def draw_screen(value: str | float, operator: str = "") -> None:
    text = str(value)
    print(f"┌{'─' * (WIDTH + 2)}┐")
    print(f"│ {text:>{WIDTH}} │")
    print(f"│ {operator:>{WIDTH}} │")
    print(f"└{'─' * (WIDTH + 2)}┘")
    print("q/Q: quit")


def render(value: str | float, operator: str = "") -> None:
    print("\r\033[2K" + ("\033[A\r\033[2K" * 5), end="")
    draw_screen(value, operator)


def calculator() -> None:
    buffer: str = "0"
    result: float = 0.0
    operator: str = ""

    draw_screen("0")

    while True:
        touch: str = readchar.readkey()

        # - digits / backspace
        if touch in DIGITS or touch == key.BACKSPACE:
            buffer = update_number(buffer, touch)

            render(buffer, operator)

        # - operators
        elif touch in OPERATORS:
            if buffer:
                result = calculate(result, operator, float(buffer))
                buffer = ""
            operator = touch

            render(result, operator)

        # - result
        elif touch in ("=", key.ENTER):
            if buffer:
                result = calculate(result, operator, float(buffer))
                buffer = ""
            operator = ""

            render(result, operator)

        # - quit
        elif touch in ("q", "Q"):
            break

        else:
            continue


if __name__ == "__main__":
    calculator()
