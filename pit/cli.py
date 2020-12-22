import argparse
from pathlib import Path
 
from pit.repository import init_repository
 
 
def main():
    parser = argparse.ArgumentParser(prog="pit")
    sub = parser.add_subparsers(dest="command")
 
    sub.add_parser("init")
 
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        raise SystemExit(1)
 
    if args.command == "init":
        gitdir = init_repository(Path.cwd())
        print(f"initialized empty pit repository in {gitdir}")
 
 
if __name__ == "__main__":
    main()