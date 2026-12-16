"""Грамматика варианта 11 и подстановка констант."""

from decimal import Decimal

import pyparsing as pp


def grammar():
    """Создаёт правила разбора с отдельной таблицей имён для файла."""
    constants = {}
    name = pp.Regex(r"[_A-Z][_a-zA-Z0-9]*").set_name("имя")
    number = pp.Regex(r"[+-]?\d+\.\d+").set_parse_action(
        lambda t: Decimal(t[0])
    )
    value = pp.Forward().set_name("значение")
    array = pp.Suppress("array") - pp.Suppress("(")
    array += pp.Opt(pp.DelimitedList(value)) - pp.Suppress(")")
    array.set_parse_action(lambda t: [list(t)])
    pair = pp.Group(name - pp.Suppress("=") - value)
    mapping = pp.Suppress("{") - pp.Opt(pp.DelimitedList(pair))
    mapping += pp.Suppress("}")
    mapping.set_parse_action(make_mapping)
    ref = pp.Suppress("[") - name - pp.Suppress("]")
    ref.set_parse_action(lambda s, i, t: resolve(s, i, t, constants))
    value <<= number | array | mapping | ref
    definition = pp.Suppress("(") - pp.Keyword("def").suppress()
    definition += name - value - pp.Suppress(")")
    definition.set_parse_action(lambda s, i, t: define(s, i, t, constants))
    program = pp.ZeroOrMore(definition) + value + pp.StringEnd()
    program.ignore(pp.python_style_comment)
    program.ignore(pp.Regex(r"<!--[\s\S]*?-->"))
    return program


def make_mapping(source, offset, tokens):
    """Собирает словарь и проверяет уникальность ключей."""
    result = {}
    for key, value in tokens:
        if key in result:
            raise pp.ParseFatalException(source, offset, f"Повтор ключа {key}")
        result[key] = value
    return [result]


def define(source, offset, tokens, constants):
    """Запоминает объявленное значение, исключая объявление из вывода."""
    key, value = tokens
    if key in constants:
        msg = f"Повторное объявление константы {key}"
        raise pp.ParseFatalException(source, offset, msg)
    constants[key] = value
    return []


def resolve(source, offset, tokens, constants):
    """Возвращает ранее определённое значение как единый элемент."""
    key = tokens[0]
    if key not in constants:
        msg = f"Неизвестная константа {key}"
        raise pp.ParseFatalException(source, offset, msg)
    return [constants[key]]


def parse(source):
    """Проверяет документ целиком и возвращает корневое значение."""
    try:
        return grammar().parse_string(source)[0]
    except pp.ParseBaseException as error:
        pos = f"строка {error.lineno}, столбец {error.col}"
        raise ValueError(f"{pos}: {error.msg}") from None
