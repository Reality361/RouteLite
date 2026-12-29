"""Input validation shared by both classification modes."""


def task_text(value: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 6000 or '\x00' in value:
        raise ValueError('Enter a non-empty task of at most 6000 characters.')
    try:
        value.encode('utf-8')
    except UnicodeError:
        raise ValueError('Task must be valid UTF-8.') from None
    return value.strip()
