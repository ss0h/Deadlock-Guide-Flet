"""Избранное и отчёт о работе приложения."""
import json
from datetime import datetime
from pathlib import Path
from models import Entity, PairMap


class Session(Entity):
    FORMAT = '%d.%m.%Y %H:%M:%S'

    def __init__(self, login, report_path):
        # Логин и оба времени доступны через тот же класс Entity.
        super().__init__(PairMap((('name', login),
                                  ('time_in', datetime.now()),
                                  ('time_out', None),
                                  ('report_path', Path(report_path)))))

    def finish(self):
        if self['time_out'] is not None:
            return
        now = datetime.now()
        path = self['report_path']
        login = self.name[:24].replace('|', '/').replace('\n', ' ')
        time_in = self['time_in'].strftime(self.FORMAT)
        time_out = now.strftime(self.FORMAT)
        border = '+' + '-' * 26 + '+' + '-' * 21 + '+' + '-' * 21 + '+'
        header = f'| {"login":24} | {"time_in":19} | {"time_out":19} |'
        row = f'| {login:24} | {time_in:19} | {time_out:19} |'
        if path.exists():
            lines = path.read_text(encoding='utf-8').splitlines()
            if len(lines) >= 3 and lines[-1] == border:
                lines.pop()
            else:
                lines = [border, header, border]
        else:
            lines = [border, header, border]
        lines.extend([row, border])
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        self['time_out'] = now


class Favorites(Entity):
    def __init__(self, path):
        super().__init__(PairMap((('name', 'Избранное'),)))
        self.path = Path(path)
        self.names = []
        self.load()

    @property
    def path(self):
        return self['path']

    @path.setter
    def path(self, value):
        self['path'] = Path(value)

    @property
    def names(self):
        return self['names']

    @names.setter
    def names(self, value):
        self['names'] = list(value)

    def load(self):
        if self.path.exists():
            try:
                with self.path.open(encoding='utf-8') as file:
                    values = json.load(file, object_pairs_hook=PairMap)
                if isinstance(values, list):
                    self.names = [name for name in values if isinstance(name, str)]
            except (OSError, ValueError):
                self.names = []

    def toggle(self, name):
        if name in self.names:
            self.names.remove(name)
        else:
            self.names.append(name)
        with self.path.open('w', encoding='utf-8') as file:
            json.dump(self.names, file, ensure_ascii=False)
