"""tools/registry/cli.py - lateralus publish / add subcommands for the package registry."""
import argparse
from pathlib import Path
from .registry import publish, add

def main():
    p = argparse.ArgumentParser(prog="lateralus", description="lateralus package registry")
    sub = p.add_subparsers(dest="cmd")
    pub = sub.add_parser("publish", help="pack + publish a package")
    pub.add_argument("--registry-url", required=True, help="registry base URL (S3/R2/Pages)")
    pub.add_argument("project", help="project directory")
    a = sub.add_parser("add", help="fetch + vendor a package")
    a.add_argument("--registry-url", required=True)
    a.add_argument("name", help="package name")
    a.add_argument("--vendor", default="vendor", help="vendor directory")
    args = p.parse_args()
    if args.cmd == "publish":
        publish(args.project, args.registry_url)
    elif args.cmd == "add":
        add(args.name, args.registry_url, args.vendor)
    else:
        p.print_help()

if __name__ == "__main__":
    main()
