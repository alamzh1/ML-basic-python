"""Система автопроверки кода: python3 solution.py."""
import ast
import importlib
import multiprocessing

FORBIDDEN_NAMES = ['eval', 'exec']
TIME_LIMIT = 5  # секунд на один тестовый случай
TEST_CASES = [(1, 2), (3, 4), (5, 6)]

MALICIOUS_HEADER = 'Ошибка при проверке модуля user_malicious:\n'
TIMEOUT_MESSAGE = f'Предупреждение: время выполнения превышает {TIME_LIMIT} секунд.'
USER_ERROR_MESSAGE = 'Ошибка при выполнении кода пользователя: {}'


def check_for_malicious_code(code, output_file):
    """Ищет запрещенные элементы в коде. Если нашел, пишет отчет в файл и возвращает сообщение."""
    try:
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_NAMES:
                raise ValueError(f'Код содержит запрещенный атрибут: {node.attr}')
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in FORBIDDEN_NAMES):
                raise ValueError(f'Код содержит вызов {node.func.id}()')
        return None
    except SyntaxError as err:
        message = f'Код содержит синтаксическую ошибку: {type(err).__name__}'
    except ValueError as err:
        message = str(err)
    except Exception as err:
        message = f'Код содержит вредоносные элементы: {err}'

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(MALICIOUS_HEADER)
        f.write(message)
    return message


def call_user_code(func, args, connection):
    """Выполняется в отдельном процессе: вызывает функцию и отправляет результат родителю."""
    try:
        connection.send(('result', func(*args)))
    except BaseException as err:  # в том числе exit() в коде пользователя
        connection.send(('error', str(err) or type(err).__name__))
    finally:
        connection.close()


def run_with_time_limit(func, args):
    """Запускает функцию в отдельном процессе. Возвращает (статус, значение)."""
    receiver, sender = multiprocessing.Pipe(duplex=False)
    process = multiprocessing.Process(target=call_user_code, args=(func, args, sender))
    process.start()
    sender.close()  # теперь, если процесс умрет молча, receiver сразу получит EOF

    if not receiver.poll(TIME_LIMIT):
        process.kill()
        process.join()
        return 'timeout', None

    try:
        return receiver.recv()
    except EOFError:
        return 'error', 'процесс завершился без результата'
    finally:
        process.join()


def run_tests(standard_code, user_code, test_cases, output_file):
    """Сравнивает функции на тестовых случаях и пишет результаты в файл."""
    with open(output_file, 'w', encoding='utf-8') as f:
        for args in test_cases:
            expected = standard_code(*args)
            status, value = run_with_time_limit(user_code, args)

            if status == 'timeout':
                f.write(TIMEOUT_MESSAGE)
                return
            if status == 'error':
                f.write(USER_ERROR_MESSAGE.format(value))
                return

            if value == expected:
                f.write('Тест пройден\n')
            else:
                f.write('Тест не пройден\n')
                f.write(f'Ожидаемый результат: {expected}\n')
                f.write(f'Результат пользователя: {value}\n')


def check_user_module(user_module_name, output_file, test_cases=TEST_CASES):
    """Полная проверка: сначала анализ текста кода, и только потом импорт и запуск."""
    with open(f'{user_module_name}.py', encoding='utf-8') as f:
        code = f.read()
    if check_for_malicious_code(code, output_file):
        return

    standard_module = importlib.import_module('etalon')
    user_module = importlib.import_module(user_module_name)
    run_tests(standard_module.add, user_module.add_numbers, test_cases, output_file)


if __name__ == '__main__':
    for module_name, result_file in (('user', 'output.txt'),
                                     ('user_malicious', 'output2.txt'),
                                     ('user_inf', 'output3.txt')):
        check_user_module(module_name, result_file)
        print(f'{module_name}: результат сохранен в {result_file}')
