# Deadlock Guide (Flet)

Отдельная версия справочника по Deadlock на Python и Flet. Работает с локальными данными и изображениями. В справочнике 44 героя, 176 способностей, 173 обычных и легендарных предмета, а также 67 предметов зимнего ивента Брокера. Есть поиск, избранное, фильтры по категориям и тирам, советы по игре и контрпредметы.

## Запуск (Windows)

Установи Python 3.10, 3.11 или 3.12. Открой папку проекта в VS Code и терминал PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Если команды `py` нет, используй `python` для создания окружения. При следующем запуске достаточно последней команды. Терминал не закрывай, пока работаешь с приложением.

Можно запустить через браузер (первый запуск требует доступа к ресурсам веб-клиента Flet):

```powershell
.\.venv\Scripts\python.exe main.py --web
```

Откроется http://localhost:8550. Для сдачи лучше запускать обычное оконное приложение. Введи логин, не пароль. При нажатии «Выход» или закрытии окна в проекте сохранится `report.txt`. Избранное хранится в `favorites.json`.

## Интерфейс

![Каталог героев](screenshots/01_heroes.png)

![Профиль героя](screenshots/02_profile.png)

![Предметы Брокера](screenshots/03_broker.png)

## Структура

- `main.py`: запуск Flet, компоненты окна, поиск, навигация.
- `models.py`: классы героев, способностей, предметов и собственный маппинг `PairMap`.
- `session.py`: сохранение избранного и отчёта.
- `assets/`: данные JSON и изображения. В JSON нет выполняемого кода, при загрузке вместо стандартного словаря используется `PairMap`.
- `test_guide.py`: проверки данных, объектов, поиска, фильтров, отчёта и избранного.
- `RAZBOR_KODA.md`: пояснения к исходникам для изучения.

## Как выполнены требования

| Пункт | Где смотреть |
|---|---|
| Сущности описаны классами | `Hero`, `Ability`, `Item`, `Recommendation`, `Session` |
| Три переопределённых компонента | `SearchField(ft.TextField)`, `SectionButton(ft.TextButton)`, `CatalogRow(ft.Container)`; у каждого свой `build()` |
| Функциональность в методах | `GuideApp`, `Catalog`, `Favorites`, `Session`; точка входа `GuideApp.start` |
| Абстрактный класс | `AbstractEntity(ABC)` задаёт обязательное свойство `name`; модели наследуются через `Entity` |
| Специальные методы | В `Entity` определены `__getitem__`, `__setitem__`, `__len__`, `__iter__`, `__lt__`, `__le__`, `__gt__`, `__ge__`, `__eq__`, `__repr__`, `__str__`. Герои и предметы наследуют их. `PairMap` также имеет собственные специальные методы |
| Сравнение объектов | `__eq__` сравнивает тип и идентификатор, `__lt__` упорядочивает по имени и ID |
| Геттеры и сеттеры | `@property` и `.setter` в `Entity`, `PairMap`, `Catalog`, `Favorites`; остальные поля сущности читаются и меняются через `[]` |
| Без `dict` | `PairMap` хранит список пар. `json.load(..., object_pairs_hook=PairMap)` создаёт наши объекты вместо словарей. Индекс предметов также `PairMap` |
| Не менее 10 UI-компонентов | `Text`, `Image`, `Row`, `Column`, `Container`, `TextField`, `TextButton`, `IconButton`, `ElevatedButton`, `ListView`, `Chip`, `Divider`, `Icon` |
| Не менее 5 объектов | 44 объекта `Hero`, 176 `Ability`, 240 `Item` в списках |
| 2-3 скрина | Выше три снимка работающего приложения |
| Выравнивание | `Row`, `Column`, `ListView`, `alignment`, `vertical_alignment`, одинаковые отступы |
| Отчёт при закрытии | `Session.finish()`, `GuideApp.window_event()` и кнопка «Выход». Формат времени `%d.%m.%Y %H:%M:%S` |

Пример отчёта (даты условные):

```
+--------------------------+---------------------+---------------------+
| login                    | time_in             | time_out            |
+--------------------------+---------------------+---------------------+
| Student                  | 25.12.2026 10:00:00 | 25.12.2026 10:05:00 |
+--------------------------+---------------------+---------------------+
```

Проверка:

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

## Источники

Данные и графика из ранее сделанного [Deadlock Guide](https://github.com/ss0h/finestdeadlockguideforza4etik). Сведения и изображения из [Deadlock API](https://api.deadlock-api.com/docs/), [Deadlock Wiki](https://deadlock.wiki/Deadlock_heroes), кадры из [City Never Sleeps](https://www.playdeadlock.com/cityneversleeps). Ивент Брокера: [анонс Valve](https://store.steampowered.com/news/app/1422450/view/675140507765047883). Изображения и торговая марка Deadlock принадлежат Valve. Проект фанатский и не связан с Valve.
