"""Report likely Persian copy errors on stdin. Preserve the original."""
import re
import sys

RULES = [
    (r'[يك]', 'ی و ک فارسی را در متن فارسی بررسی کنید'),
    (r'(?<!\w)ن?می +(?:روم|شود|کنم|رود|کنید|خواهیم)(?!\w)', 'می و نمی با نیم‌فاصله'),
    (r'(?<=\w) +ها(?:ی)?(?!\w)', 'نیم‌فاصلهٔ پسوند جمع را بررسی کنید'),
    (r' +[،؛؟!]', 'فاصلهٔ اضافی پیش از نشانه'),
    (r'(?<!\w)گزاشت(ه|ن|م|یم)?(?!\w)', 'احتمالاً گذاشت'),
    (r'(?<!\w)ظبط(?!\w)', 'احتمالاً ضبط'),
]


def findings(line):
    for pattern, note in RULES:
        for match in re.finditer(pattern, line):
            yield match.start() + 1, match.group(), note


if __name__ == '__main__':
    for index, line in enumerate(sys.stdin, 1):
        for column, token, hint in findings(line):
            print(f'{index}:{column} «{token}» — {hint}')
