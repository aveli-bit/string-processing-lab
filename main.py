from time import perf_counter
from search import naive, kmp, boyer_moore


def letter(ch):
    return 'a' <= ch <= 'z' or 'A' <= ch <= 'Z'


def digit(ch):
    return '0' <= ch <= '9'


def lower(ch):
    return chr(ord(ch) + 32) if 'A' <= ch <= 'Z' else ch


def upper(ch):
    return chr(ord(ch) - 32) if 'a' <= ch <= 'z' else ch


def words_of(text):
    words, word = [], ''
    for ch in text:
        if letter(ch) or digit(ch):
            word += ch
        elif word:
            words.append(word)
            word = ''
    if word:
        words.append(word)
    return words


def contains(chars, target):
    for ch in chars:
        if ch == target:
            return True
    return False


def normalize(text):
    output = ''
    pending_space = False
    start_word = True
    i = 0
    punctuation = '.,!?;:…'
    while i < len(text):
        ch = text[i]
        if contains(' \t\r\n', ch):
            pending_space = bool(output)
            start_word = True
        elif contains(punctuation, ch):
            run_start = i
            while i + 1 < len(text) and contains(punctuation, text[i + 1]):
                i += 1
            if ch == '…' or (ch == '.' and i >= run_start + 2
                              and text[run_start + 1] == '.' and text[run_start + 2] == '.'):
                output += '...' if ch == '.' else '…'
            else:
                output += '.' if i == len(text) - 1 and text[i] == '.' else ch
            pending_space = False
            start_word = True
        else:
            if pending_space:
                output += ' '
            output += upper(ch) if start_word else lower(ch)
            pending_space = False
            start_word = False
        i += 1
    return output


def alphabetical(words):
    result = []
    for word in words:
        result.append(word)
        j = len(result) - 1
        while j and result[j - 1] > word:
            result[j] = result[j - 1]
            j -= 1
        result[j] = word
    return result


def repeat_letter(word):
    seen = ''
    for ch in word:
        if letter(ch):
            ch = lower(ch)
            if contains(seen, ch):
                return True
            seen += ch
    return False


def repeats_first_letter(word):
    first = ''
    for ch in word:
        if letter(ch):
            ch = lower(ch)
            if not first:
                first = ch
            elif first == ch:
                return True
    return False


def select(words):
    letters, digits, mixed = [], [], []
    for word in words:
        if all(letter(c) for c in word):
            letters.append(word)
        elif all(digit(c) for c in word):
            digits.append(word)
        else:
            mixed.append(word)
    return (
        [words[i] for i in range(len(words) - 1, -1, -1)],
        alphabetical(words), letters,
        [w for w in words if repeat_letter(w)],
        [w for w in words if repeats_first_letter(w)],
        letters + digits + mixed,
    )


def transform(word, removed):
    capitalized = ''
    filtered = ''
    mapped = ''
    letters, digits = '', ''
    first_letter = True
    for ch in word:
        if first_letter and letter(ch):
            capitalized += upper(ch)
            first_letter = False
        else:
            capitalized += ch
        if not contains(removed, ch):
            filtered += ch
        mapped += chr(ord('a') + ord(ch) - ord('1')) if '1' <= ch <= '9' else ch
        if digit(ch):
            digits += ch
        else:
            letters += ch
    return capitalized, len(word), filtered, mapped, letters + digits


def print_columns(words):
    columns = 2 if len(words) <= 10 else 3
    rows = (len(words) + columns - 1) // columns
    widths = [0] * columns
    for i, word in enumerate(words):
        column = i // rows
        widths[column] = max(widths[column], len(word))
    for row in range(rows):
        line = ''
        for column in range(columns):
            i = column * rows + row
            if i < len(words):
                line += ('  ' if column else '') + ' ' * (widths[column] - len(words[i])) + words[i]
        print(line)


def levenshtein(first, second):
    previous = list(range(len(second) + 1))
    for i, a in enumerate(first, 1):
        current = [i]
        for j, b in enumerate(second, 1):
            current.append(min(current[j - 1] + 1, previous[j] + 1,
                               previous[j - 1] + (a != b)))
        previous = current
    return previous[-1]


def compare(text, pattern, runs=1000):
    expected = None
    timings = []
    for algorithm in (naive, kmp, boyer_moore):
        start = perf_counter()
        for _ in range(runs):
            hits = algorithm(text, pattern)
        elapsed = (perf_counter() - start) * 1e6 / runs
        if expected is not None and hits != expected:
            raise RuntimeError('Результаты алгоритмов расходятся')
        expected = hits
        timings.append((algorithm.__name__, elapsed))
    return expected, timings


def benchmark():
    print('| Текст | Образец | Вхождений | Наивный, мкс | КМП, мкс | Бойер–Мур, мкс |')
    print('|---:|---:|---:|---:|---:|---:|')
    for repeats in (10, 200, 1000):
        text = 'ababa abcabc ' * repeats
        for pattern in ('aba', 'abcabc ababa'):
            hits, times = compare(text, pattern)
            print(f'| {len(text)} | {len(pattern)} | {len(hits)} | '
                  f'{times[0][1]:.2f} | {times[1][1]:.2f} | {times[2][1]:.2f} |')


def read_sequence(mode):
    if mode == '1':
        return input('Последовательность с точкой в конце\n')
    with open(input('Путь к файлу UTF-8\n'), encoding='utf-8-sig') as source:
        return source.read()


def valid_sequence(text, words):
    if not 1 <= len(words) <= 50:
        return False
    for word in words:
        if not 1 <= len(word) <= 10:
            return False
    end = len(text) - 1
    while end >= 0 and contains(' \t\r\n', text[end]):
        end -= 1
    return end >= 0 and text[end] == '.'


def main():
    text, words = '', []
    while True:
        try:
            print('\n1 Клавиатура | 2 Файл | 3 Редактирование | 4 Выборки | '
                  '5 Преобразования | 6 Поиск | 7 Замеры | 8 Левенштейн | 0 Выход')
            action = input('> ')
            if action == '0':
                return
            if action == '1' or action == '2':
                new_text = read_sequence(action)
                new_words = words_of(new_text)
                if valid_sequence(new_text, new_words):
                    text, words = new_text, new_words
                    print('Слов загружено', len(words))
                else:
                    print('Ожидается 1–50 слов длиной 1–10 символов и точка в конце.')
            elif action == '7':
                benchmark()
            elif action == '8':
                print('Расстояние', levenshtein(input('Первое слово\n'), input('Второе слово\n')))
            elif not words:
                print('Сначала загрузите текст.')
            elif action == '3':
                print(normalize(text))
            elif action == '4':
                labels = ('Обратный порядок', 'Алфавитный порядок', 'Без цифр',
                          'Повторяющиеся буквы', 'Первая буква повторяется', 'Буквы / цифры / смешанные')
                for i, group in enumerate(select(words)):
                    print(labels[i], *group)
            elif action == '5':
                removed = input('Какие символы удалить?\n')
                print('Слово | Первая прописная | Длина | Без заданных символов | Цифры в буквы | Цифры в конце')
                for word in words:
                    print(word, *transform(word, removed), sep=' | ')
                print('Вертикальный вывод')
                for word in words:
                    for ch in word:
                        print(ch)
                    print()
                print('Колонки')
                print_columns(words)
            elif action == '6':
                pattern = input('Образец для поиска в исходном тексте\n')
                if not pattern:
                    print('Введите непустой образец.')
                    continue
                hits, times = compare(text, pattern)
                for name, elapsed in times:
                    print(f'{name} — позиции {hits}, {elapsed:.3f} мкс')
            else:
                print('Выберите пункт меню.')
        except (OSError, UnicodeError) as error:
            print('Ошибка чтения.', error)
        except (EOFError, KeyboardInterrupt):
            return


if __name__ == '__main__':
    main()
