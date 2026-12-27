"""Вывод результатов парсинга в терминал и csv-файл."""
import csv
import datetime as dt
import logging

from prettytable import PrettyTable

from constants import BASE_DIR, DATETIME_FORMAT, ENCODING, RESULTS_DIR_NAME


def default_output(results, cli_args):
    """Вывести результаты в терминал построчно."""
    for row in results:
        print(*row)


def pretty_output(results, cli_args):
    """Вывести результаты в терминал таблицей PrettyTable."""
    table = PrettyTable()
    table.field_names = results[0]
    table.align = 'l'
    table.add_rows(results[1:])
    print(table)


def file_output(results, cli_args):
    """Записать результаты в csv-файл в директорию results."""
    results_dir = BASE_DIR / RESULTS_DIR_NAME
    results_dir.mkdir(exist_ok=True)
    parser_mode = cli_args.mode
    now = dt.datetime.now()
    now_formatted = now.strftime(DATETIME_FORMAT)
    file_name = f'{parser_mode}_{now_formatted}.csv'
    file_path = results_dir / file_name
    with open(file_path, 'w', encoding=ENCODING) as file:
        writer = csv.writer(file, dialect='unix')
        writer.writerows(results)
    logging.info(f'Файл с результатами был сохранён: {file_path}')


OUTPUT_TO_FUNCTION = {
    'pretty': pretty_output,
    'file': file_output,
}


def control_output(results, cli_args):
    """Вывести результаты способом, указанным в аргументе --output."""
    output_function = OUTPUT_TO_FUNCTION.get(cli_args.output, default_output)
    output_function(results, cli_args)
