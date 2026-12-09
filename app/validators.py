from datetime import date


def validate_registration(username: str, password: str, role: str):
    username = username.strip()
    if len(username) < 3 or len(username) > 30:
        return 'Длина ника не подходит (требуется от 3 до 30)'

    if role not in ('guest', 'captain'):
        return 'Роль не подходит (можно войти как гость или капитан)'

    if len(password) < 6:
        return 'Слишком короткий пароль (требуется от 6 символов)'

    return None

def validate_tournament(title: str, game: str, start_date: str, status: str):
    title = title.strip()
    if len(title) < 3 or len(title) > 50:
        return 'Длина названия турнира не подходит(требуется от 3 до 50)'

    game = game.strip()
    if len(game) < 2 or len(game) > 50:
        return 'Длина названия игры не подходит (требуется от 2 до 50)'

    try:
        date.fromisoformat(start_date)
    except ValueError:
        return 'Неправильная дата'

    if status not in ('open', 'ongoing', 'finished'):
        return 'Статусы могут быть только open, ongoing или finished'

    return None

def validate_team(name: str, tag: str):
    name = name.strip()
    if len(name) < 1 or len(name) > 50:
        return 'Длина имени должна быть от 1 до 50'

    tag = tag.strip()
    if len(tag) < 2 or len(tag) > 5:
        return 'Длина тега от 2 до 5 включительно обе границы'

    return None