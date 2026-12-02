#!/usr/bin/python

import os
import sys
import ast
import argparse


class DocObject:
    type_s: str
    name: str
    doc: str

    def __init__(self, t: str, n: str, d: str | None) -> None:
        self.type_s = t
        self.name = n
        self.doc = d

    def display(self) -> None:
        print(f"------ {self.type_s} {self.name} ------")
        if self.doc:
            print(self.doc)


def arguments() -> argparse.Namespace:
    """..."""
    parser = argparse.ArgumentParser()
    parser.add_argument("-e", default='.')
    parser.add_argument("--display", action=argparse.BooleanOptionalAction)
    return parser.parse_args()


def process_element(result, element, type_str):
    doc = ast.get_docstring(element)
    new_element = DocObject(type_str, element.name, doc)
    result.append(new_element)


def get_docstrings_in_file(filepath: str
                           ) -> tuple[list[DocObject], list[DocObject]]:
    """..."""
    with open(filepath, 'r') as file:
        node = ast.parse(file.read())
        result = []
        functions = [n for n in node.body if isinstance(n, ast.FunctionDef)]
        classes = [n for n in node.body if isinstance(n, ast.ClassDef)]

        for function in functions:
            process_element(result, function, 'function')
        for class_ in classes:
            process_element(result, class_, 'class')
            methods = [n for n in class_.body if isinstance(n, ast.FunctionDef)]
            for method in methods:
                process_element(result, method, 'method')

        return result


def list_files_recursive(path: str, display: bool,
                         ignored: list[str], level: int = 0):
    if level > 0:
        path_s = path.split(os.sep)
        curr_dir = os.sep.join(path_s[-level:])
    else:
        curr_dir = ""
    for entry in os.listdir(path):
        if entry not in ignored:
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                list_files_recursive(full_path, display, ignored, level + 1)
            elif str(entry).endswith('.py'):
                print(curr_dir + os.sep + entry + ': ', end='')
                result = get_docstrings_in_file(full_path)
                errors = []
                for e in result:
                    if e.doc is None:
                        errors.append((e.name,"Missing docstring"))
                    elif e.doc and len(e.doc) < 20:
                        errors.append((e.name,"Docstring too short"))
                if errors:
                    print("Error!")
                    for e in errors:
                        print(f"  {e[1]}:\t{e[0]}")
                else:
                    print("OK!.")


if __name__ == '__main__':
    args = arguments()
    ignored = ['.venv', '.git', '.mypy_cache', '__pycache__']
    list_files_recursive(args.e, args.display, ignored)


"""
# Source - https://stackoverflow.com/a/16974952
# Posted by Ajay, modified by community.
See post 'Timeline' for change history
# Retrieved 2026-12-02, License - CC BY-SA 3.0

# Source - https://stackoverflow.com/a/73239530
# Posted by Himanshu Poddar, modified by community.
See post 'Timeline' for change history
# Retrieved 2026-12-02, License - CC BY-SA 4.0

# Source - https://stackoverflow.com/a/66431213
# Posted by martineau, modified by community.
See post 'Timeline' for change history
# Retrieved 2026-12-02, License - CC BY-SA 4.0
"""
