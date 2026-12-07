def validate_registration(username: str, password: str, role: str):
    username = username.strip()
    if len(username) < 3 or len(username) > 30:
        return 'Длина ника не подходит (требуется от 3 до 30)'

    if role not in ('guest', 'captain'):
        return 'Роль не подходит (можно войти как гость или капитан)'

    if len(password) < 6:
        return 'Слишком короткий пароль (требуется от 6 символов)'

    return None