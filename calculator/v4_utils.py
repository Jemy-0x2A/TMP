
import readchar  # type: ignore
from readchar import key


# -- NUMBER

def get_number(previous_touch: str) -> str:
    valids_input = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."}
    buffer: str = ""

    buffer = "0"
    print(f"\r\033[K{buffer}", end="", flush=True)

    while True:
        if previous_touch:
            touch = previous_touch
            previous_touch = ""
        else:
            touch: str = readchar.readkey()

        if touch in "+-*/=":
            break

        if touch in valids_input:  # - DIGIT
            if buffer == "0":
                if touch != ".":
                    buffer = touch
                else:
                    buffer += touch
            else:
                if touch == "." and touch in buffer:
                    continue

                buffer += touch

            print(f"\r{buffer}", end="", flush=True)

        if touch == key.BACKSPACE:  # - BACKSPACE
            buffer = buffer[:-1]

            if not buffer:
                buffer = "0"

            print(f"\r\033[K{buffer}", end="", flush=True)

    return float(buffer), touch

# -- OPERATOR

def get_operator(previous_touch: str) -> str:
    valids_input = {"+", "-", "*", "/"}
    buffer: str = ""

    while True:
        if previous_touch:
            touch = previous_touch
            previous_touch = ""
        else:
            touch: str = readchar.readkey()

        if touch in "0123456789=":
            break

        if touch in valids_input:
            buffer = touch

            print(f"\r{buffer}", end="", flush=True)

    return buffer, touch

# -- OPERATOR

def get_result(n1: float, operator: str, n2: float) -> float:
    result: float = 0.0

    if operator == "+":
        result = n1 + n2
    elif operator == "-":
        result = n1 - n2
    elif operator == "*":
        result = n1 * n2
    elif operator == "/":
        result = n1 / n2

    return result

