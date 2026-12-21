
import readchar
from readchar import key
from function import get_number, get_operator, get_result


DIGITS = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}
OPERATORS = {"+", "-", "*", "/"}

def calculator() -> None:
    touch: str = ""
    result: float = 0.0

    result, touch = get_number("")

    print(f"\r\033[K{result}", flush=True)

    while True:
        if touch in OPERATORS:
            operator, touch = get_operator(touch)

        elif touch in DIGITS:
            print("\r\033[K\033[F\033[K", end="", flush=True)

            number, touch = get_number(touch)
            result = get_result(result, operator, number)

            print(f"\r\033[K{result}", flush=True)

        elif touch == "=":
            print(f"\r\033[K\033[F\033[K{result}", flush=True)
            touch = readchar.readkey()

        else:
            break


    print("\nFIN")

calculator()
