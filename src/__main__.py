"""Командный интерфейс преобразователя."""

import argparse
import sys
from decimal import Decimal
from pathlib import Path

import yaml

from .parser import parse


class ConfigDumper(yaml.SafeDumper):
    """Настройки YAML для чисел учебного языка."""

    def ignore_aliases(self, data):
        """Выводит повторные числа без ссылок YAML."""
        return isinstance(data, Decimal) or super().ignore_aliases(data)


def represent_number(dumper, value):
    """Сохраняет десятичные цифры без округления через float."""
    digits = format(value, "f")
    return dumper.represent_scalar("tag:yaml.org,2002:float", digits)


ConfigDumper.add_representer(Decimal, represent_number)


def convert(source):
    """Преобразует конфигурацию в YAML с исходным порядком ключей."""
    return yaml.dump(parse(source), Dumper=ConfigDumper, sort_keys=False)


def main():
    """Читает файл и разделяет результат и сообщения об ошибках."""
    cli = argparse.ArgumentParser(description="Конвертер в YAML, вариант 11")
    cli.add_argument(
        "-i", "--input", type=Path, required=True, help="файл UTF-8"
    )
    args = cli.parse_args()
    try:
        source = args.input.read_text(encoding="utf-8-sig")
        sys.stdout.write(convert(source))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Ошибка: {args.input}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
