"""Three independent substring searches. Offsets are zero-based."""


def naive(text, pattern):
    hits = []
    m = len(pattern)
    for start in range(len(text) - m + 1):
        j = 0
        while j < m and text[start + j] == pattern[j]:
            j += 1
        if j == m:
            hits.append(start)
    return hits


def kmp(text, pattern):
    m = len(pattern)
    if not m:
        return list(range(len(text) + 1))
    prefix = [0] * m
    j = 0
    for i in range(1, m):
        while j and pattern[i] != pattern[j]:
            j = prefix[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
        prefix[i] = j
    hits = []
    j = 0
    for i, char in enumerate(text):
        while j and char != pattern[j]:
            j = prefix[j - 1]
        if char == pattern[j]:
            j += 1
        if j == m:
            hits.append(i - m + 1)
            j = prefix[j - 1]
    return hits


def good_suffix(pattern):
    m = len(pattern)
    shift, border = [0] * (m + 1), [0] * (m + 1)
    i, j = m, m + 1
    border[i] = j
    while i:
        while j <= m and pattern[i - 1] != pattern[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i
            j = border[j]
        i -= 1
        j -= 1
        border[i] = j
    j = border[0]
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = border[j]
    return shift


def boyer_moore(text, pattern):
    m = len(pattern)
    if not m:
        return list(range(len(text) + 1))
    last = {}
    for i, char in enumerate(pattern):
        last[char] = i
    shift = good_suffix(pattern)
    hits = []
    start = 0
    while start <= len(text) - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[start + j]:
            j -= 1
        if j < 0:
            hits.append(start)
            start += shift[0]
        else:
            bad = j - last.get(text[start + j], -1)
            start += max(1, bad, shift[j + 1])
    return hits
