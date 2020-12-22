import argparse
import sys
from pathlib import Path
 
from pit.repository import init_repository, find_repo
from pit.objects import hash_object, read_object
 
 
def main():
    parser = argparse.ArgumentParser(prog="pit")
    sub = parser.add_subparsers(dest="command")
 
    sub.add_parser("init")
 
    ho = sub.add_parser("hash-object")
    ho.add_argument("-w", action="store_true")
    ho.add_argument("file")
 
    cf = sub.add_parser("cat-file")
    cf.add_argument("sha")
 
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        raise SystemExit(1)
 
    if args.command == "init":
        gitdir = init_repository(Path.cwd())
        print(f"initialized empty pit repository in {gitdir}")
 
    elif args.command == "hash-object":
        data = Path(args.file).read_bytes()
        if args.w:
            gitdir = find_repo()
            sha = hash_object(data, write=True, gitdir=gitdir)
        else:
            sha = hash_object(data)
        print(sha)
 
    elif args.command == "cat-file":
        gitdir = find_repo()
        _, content = read_object(gitdir, args.sha)
        sys.stdout.buffer.write(content)
 
 
if __name__ == "__main__":
    main()