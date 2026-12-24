"""Данные приложения и простые классы для работы с ними."""
from abc import ABC, abstractmethod
import json
from pathlib import Path


class AbstractEntity(ABC):
    """Общий абстрактный класс. У каждой сущности есть название."""

    @property
    @abstractmethod
    def name(self):
        pass


class PairMap(AbstractEntity):
    """Вместо dict хранит список пар (ключ, значение)."""

    def __init__(self, pairs=()):
        self.pairs = pairs

    @property
    def name(self):
        return "PairMap"

    @property
    def pairs(self):
        return self._pairs

    @pairs.setter
    def pairs(self, value):
        self._pairs = list(value)

    def __getitem__(self, key):
        for name, value in self.pairs:
            if name == key:
                return value
        raise KeyError(key)

    def __setitem__(self, key, value):
        for i, pair in enumerate(self.pairs):
            if pair[0] == key:
                self.pairs[i] = (key, value)
                return
        self.pairs.append((key, value))

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def __len__(self):
        return len(self.pairs)

    def __iter__(self):
        return iter(self.pairs)

    def __eq__(self, other):
        return isinstance(other, PairMap) and self.pairs == other.pairs

    def __lt__(self, other):
        return len(self) < len(other)

    def __str__(self):
        return str(self.pairs)

    def __repr__(self):
        return f'PairMap({self.pairs!r})'


class Entity(AbstractEntity):
    """Общие свойства и специальные методы героев, умений и предметов."""

    def __init__(self, data):
        self.data = data

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, value):
        self._data = value

    @property
    def name(self):
        return self.data.get('name', self.data.get('itemId', ''))

    @name.setter
    def name(self, value):
        self.data['name'] = value

    @property
    def id(self):
        return self.data.get('id', self.name)

    @id.setter
    def id(self, value):
        self.data['id'] = value

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    def get(self, key, default=None):
        return self.data.get(key, default)

    def __len__(self):
        return len(self.data)

    def __iter__(self):
        return iter(self.data)

    def __eq__(self, other):
        return type(self) == type(other) and self.id == other.id

    def __lt__(self, other):
        return (self.name.lower(), self.id) < (other.name.lower(), other.id)

    def __le__(self, other):
        return self == other or self < other

    def __gt__(self, other):
        return other < self

    def __ge__(self, other):
        return self == other or self > other

    def __str__(self):
        return self.name

    def __repr__(self):
        return f'{type(self).__name__}({self.id!r}, {self.name!r})'

    @staticmethod
    def normalize(text):
        return str(text).lower().replace('ё', 'е').strip()

    def matches(self, query):
        text = f'{self.name} {self.get("ru", "")} {self.get("aliases", "")}'
        return self.normalize(query) in self.normalize(text)


class Ability(Entity):
    pass


class Recommendation(Entity):
    pass


class Hero(Entity):
    def __init__(self, data):
        super().__init__(data)
        self['skills'] = [Ability(skill) for skill in data['skills']]
        self['build'] = [Recommendation(item) for item in data['build']]
        self['counter'] = [Recommendation(item) for item in data['counter']]


class Item(Entity):
    @property
    def category_name(self):
        if self['category'] == 'weapon':
            return 'Оружие'
        if self['category'] == 'vitality':
            return 'Здоровье'
        return 'Спиритизм'


class Catalog(Entity):
    """Загрузка файлов и поиск. Хранит объекты в обычных списках."""

    def __init__(self, assets_dir):
        super().__init__(PairMap((('name', 'Каталог'),)))
        self.assets_dir = Path(assets_dir)
        self.heroes = [Hero(row) for row in self.read('heroes.json')]
        self.items = [Item(row) for row in self.read('items.json')]
        self.events = [Item(row) for row in self.read('event_items.json')]
        self.item_index = PairMap((item.id, item) for item in self.items)

    @property
    def assets_dir(self):
        return self['assets_dir']

    @assets_dir.setter
    def assets_dir(self, value):
        self['assets_dir'] = Path(value)

    @property
    def heroes(self):
        return self['heroes']

    @heroes.setter
    def heroes(self, value):
        self['heroes'] = value

    @property
    def items(self):
        return self['items']

    @items.setter
    def items(self, value):
        self['items'] = value

    @property
    def events(self):
        return self['events']

    @events.setter
    def events(self, value):
        self['events'] = value

    @property
    def item_index(self):
        return self['item_index']

    @item_index.setter
    def item_index(self, value):
        self['item_index'] = value

    def read(self, filename):
        with (self.assets_dir / filename).open(encoding='utf-8') as file:
            return json.load(file, object_pairs_hook=PairMap)

    def item_by_id(self, item_id):
        return self.item_index.get(item_id)

    def find_heroes(self, query='', favorites=None):
        return [hero for hero in self.heroes if hero.matches(query)
                and (favorites is None or hero.id in favorites)]

    def find_items(self, query='', category='', tier=0, event=False):
        source = self.events if event else self.items
        return [item for item in source if item.matches(query)
                and (not category or item['category'] == category)
                and (not tier or item['tier'] == tier)]
