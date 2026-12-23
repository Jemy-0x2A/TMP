
import readchar  # type: ignore
from readchar import key
from decimal import Decimal, InvalidOperation


DIGITS = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."}
OPERATORS = {"+", "-", "*", "/"}

CLEAN_SCREEN = "\033[H\033[2J\033[3J"
WIDTH = 16
MAX_DECIMALS = 7


def update_number(buffer: str, touch: str) -> str:
    if touch == key.BACKSPACE:
        buffer = buffer[:-1]

        return "0" if not buffer else buffer

    if len(buffer) >= MAX_DECIMALS + 2:
        return buffer

    if touch == ".":
        if "." in buffer:
            return buffer
        if not buffer:
            return "0."

    if buffer == "0" and touch != ".":
        return touch

    return buffer + touch


def calculate(a: Decimal, operator: str, b: Decimal) -> tuple[Decimal, str]:
    try:
        if operator == "+":
            return (a + b, "")
        if operator == "-":
            return (a - b, "")
        if operator == "*":
            return (a * b, "")
        if operator == "/":
            return (a / b, "")
        return b, ""
    except (ZeroDivisionError, InvalidOperation):
        return Decimal(0), "ERROR"


def format_display(value: str | Decimal) -> str:
    if isinstance(value, str):
        return value

    if value == 0:
        return "0"

    norm = value.normalize()
    text = f"{norm:f}"

    if len(text) > MAX_DECIMALS + 2:
        text = f"{norm:.8g}"
        if "." in text and "e" not in text.lower():
            text = text.rstrip("0").rstrip(".")

    return text

def display(value: str | Decimal, operator: str, error: str) -> None:
    text = format_display(value)

    print(CLEAN_SCREEN, end="", flush=True)

    print(f"┌{'─' * (WIDTH + 2)}┐")
    print(f"│ {text:>{WIDTH}} │")
    print(f"│ {operator:>{WIDTH}} │")
    print(f"│ {error:<{WIDTH}} │")
    print(f"└{'─' * (WIDTH + 2)}┘")
    print("C: clear")
    print("Q: quit")


def reset() -> tuple[str, Decimal, str, str]:
    display("0", "", "")
    return "0", Decimal(0), "", ""


def calculator() -> None:
    buffer, result, operator, error = reset()

    while True:
        touch: str = readchar.readkey()

        # - digits / backspace
        if touch in DIGITS or touch == key.BACKSPACE:
            buffer = update_number(buffer, touch)

            display(buffer, operator, "")

        # - operators
        elif touch in OPERATORS:
            if buffer:
                result, error = calculate(result, operator, Decimal(buffer))
                buffer = ""
            operator = touch

            display(result, operator, error)

        # - result
        elif touch in ("=", key.ENTER):
            if buffer:
                result, error = calculate(result, operator, Decimal(buffer))
                buffer = ""
            operator = ""

            display(result, operator, error)

        # - clear
        elif touch in ("c", "C"):
            buffer, result, operator, error = reset()

        # - quit
        elif touch in ("q", "Q"):
            break

        else:
            continue


if __name__ == "__main__":
    calculator()
