#!/usr/bin/python

import os
import sys
import ast
import argparse


class DocObject:
    """An object that stores data related to an element and its docstring.

    Variables:
        type_s: the type of element: 'function', 'class' or 'method'.
        name:   the name of this element.
        parent: the parent of this element, e.g.: the class of a method.
        doc:    this element's docstring.
    """
    type_s: str
    name: str
    parent: str
    doc: str

    def __init__(self, t: str, n: str, d: str | None,
                 p: str | None = None) -> None:
        self.type_s = t
        self.name = n
        self.parent = p
        self.doc = d

    def display(self) -> None:
        print("+---------- ", end='')
        if self.parent:
            print(self.parent, "-> ", end='')
        print(self.name, " ----------+")
        print(self.doc)


def arguments() -> argparse.Namespace:
    """..."""
    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--path", default='.')
    parser.add_argument("-d", "--display", action=argparse.BooleanOptionalAction)
    parser.add_argument('-e', '--exclude', nargs='+')
    return parser.parse_args()


def process_element(result, element, type_str: str, parent: str | None = None):
    """..."""
    doc = ast.get_docstring(element)
    new_element = DocObject(type_str, element.name, doc, parent)
    result.append(new_element)


def get_docstrings_in_file(filepath: str) -> list[DocObject]:
    """..."""
    with open(filepath, 'r') as file:
        node = ast.parse(file.read())
        result: list[DocObject] = []
        functions = [n for n in node.body if isinstance(n, ast.FunctionDef)]
        classes = [n for n in node.body if isinstance(n, ast.ClassDef)]

        for function in functions:
            process_element(result, function, 'function')
        for class_ in classes:
            process_element(result, class_, 'class')
            methods = [n for n in class_.body if isinstance(n, ast.FunctionDef)]
            for method in methods:
                process_element(result, method, 'method', class_.name)

        return result


def display_file(curr_file: str, result: list[DocObject],
                 errors: list[tuple[DocObject, str]], display: bool) -> None:
    if display:
        print(f"========== {curr_file} ==========")
        print()
        for dc_obj in result:
            dc_obj.display()
            print("\n")
    else:
        print(curr_file + ': ', end='')
        if errors:
            print("Error!")
            for e in errors:
                print(f"  {e[1]}:\t", end='')
                if e[0].parent:
                    print(f"{e[0].parent} -> ", end='')
                print(f"{e[0].name}")
        else:
            print("OK!.")


def list_files_recursive(path: str, ignored: list[str], display: bool,
                         level: int = 0):
    """..."""
    if level > 0:
        path_s = path.split(os.sep)
        curr_dir = os.sep.join(path_s[-level:])
    else:
        curr_dir = ""
    for entry in os.listdir(path):
        if entry not in ignored:
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                list_files_recursive(full_path, ignored, display, level + 1)
            elif str(entry).endswith('.py'):
                result = get_docstrings_in_file(full_path)
                errors = []
                for e in result:
                    if e.doc is None:
                        errors.append((e, "Missing docstring"))
                    elif e.doc and len(e.doc) < 20:
                        errors.append((e, "Docstring too short"))
                curr_file = curr_dir + os.sep + entry
                display_file(curr_file, result, errors, display)


if __name__ == '__main__':
    args = arguments()
    ignore = ['.venv', '.git', '.mypy_cache', '__pycache__']
    if args.exclude:
        for ex in args.exclude:
            ignore.append(ex)
    list_files_recursive(args.path, ignore, args.display)
