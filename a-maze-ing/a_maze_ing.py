
import sys
from config_parser import parse_config
from mazegen.generator import MazeGenerator
from display import print_maze


def save_maze(filepath: str, content: str) -> None:
    try:
        with open(filepath, "w") as file:
            file.write(content)
    except PermissionError:
        raise PermissionError(f"permission denied for '{filepath}'")
    except IsADirectoryError:
        raise IsADirectoryError(f"'{filepath}' is a directory")
    except OSError as err:
        raise OSError(f"cannot write '{filepath}': {err.strerror}")


def main() -> None:

    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        sys.exit(1)

    try:
        config = parse_config(sys.argv[1])
    except (OSError, ValueError) as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    try:
        maze = MazeGenerator(
            width=config.width,
            height=config.height,
            entry_pos=config.entry_coords,
            exit_pos=config.exit_coords,
            perfect=config.perfect,
            seed=config.seed
        )
    except (ValueError, TypeError) as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    try:
        save_maze(config.output_file, maze.format_output())
    except OSError as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    show_path = False
    colors = ["W", "C", "Y", "G", "M"]
    color_index = 0

    while True:
        print_maze(
            maze.grid,
            maze.entry_pos,
            maze.exit_pos,
            maze.logo_coords,
            maze.solution_coords if show_path else None,
            colors[color_index]
        )
        
        # Test temporaire pour vérifier que tout est bien chargé
        print(f"Loaded config: {config}")
        print("Output file:")
        with open(config.output_file, "r") as file:
            print(file.read(), end="")
        
        print(
                "\n=== A-Maze-ing ===\n"
                "1. Re-generate a new maze\n"
                "2. Show/Hide path from entry to exit\n"
                "3. Rotate maze colors\n"
                "4. Quit\n"
        )

        try:
            choice = input("Choice? (1-4): ").strip()

            if choice == "1":
                maze.generate()
                try:
                    save_maze(config.output_file, maze.format_output())
                except OSError as err:
                    print(f"Error: {err}", file=sys.stderr)
                    sys.exit(1)

            elif choice == "2":
                show_path = not show_path
            elif choice == "3":
                color_index = (color_index + 1) % len(colors)
            elif choice == "4":
                print("Exiting.")
                break
            else:
                continue
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break


if __name__ == "__main__":
    main()
