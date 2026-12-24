"""Deadlock Guide: отдельная версия на Python и Flet."""
import atexit
import getpass
import sys
from pathlib import Path
import flet as ft
from models import Catalog
from session import Session, Favorites

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
BG = '#171B17'
PANEL = '#20261F'
LINE = '#41483B'
INK = '#F2EDDB'
MUTED = '#B7BCAA'
GOLD = '#EBBD72'
RED = '#E6A19A'
SOUL = '#A4EFDA'


# Три собственных компонента наследуются от стандартных Flet-контролов.
class SearchField(ft.TextField):
    def __init__(self, value, on_change):
        super().__init__(value=value, on_change=on_change)

    def build(self):
        self.hint_text = 'Поиск по имени'
        self.prefix_icon = ft.Icons.SEARCH
        self.bgcolor = PANEL
        self.border_color = LINE
        self.focused_border_color = GOLD
        self.border_radius = 4
        self.height = 46
        self.text_size = 15


class SectionButton(ft.TextButton):
    def __init__(self, text, selected, action, accent=GOLD):
        super().__init__(text=text, on_click=action)
        self.style = ft.ButtonStyle(
            color=accent if selected else MUTED,
            bgcolor='#39362B' if selected else PANEL,
            shape=ft.RoundedRectangleBorder(radius=3),
            side=ft.BorderSide(1, accent if selected else LINE),
        )

    def build(self):
        self.height = 38


class CatalogRow(ft.Container):
    def __init__(self, content, action):
        super().__init__(content=content, on_click=action, ink=True, expand=True)

    def build(self):
        self.padding = ft.padding.symmetric(vertical=7, horizontal=4)
        self.border = ft.border.only(bottom=ft.BorderSide(1, LINE))


class Portrait(ft.Container):
    def __init__(self, hero, width=70, height=76):
        self.hero = hero
        self.original = hero['portrait'].removeprefix('assets/')
        self.photo = ft.Image(src=self.original, width=width, height=height,
                              fit=ft.ImageFit.COVER)
        super().__init__(content=self.photo, width=width, height=height,
                         on_hover=self.hover if hero.name == 'Vyper' else None)

    def hover(self, event):
        self.photo.src = ('ui/vyper_easter.png' if event.data == 'true'
                          else self.original)
        self.photo.update()


class GuideApp:
    def __init__(self, page):
        self.page = page
        self.catalog = Catalog(ASSETS)
        self.favorites = Favorites(ROOT / 'favorites.json')
        self.session = None
        self.section = 'heroes'
        self.event_shop = False
        self.category = ''
        self.tier = 0
        self.query = ''
        self.back_stack = []
        self.screen = 'login'
        self.page.title = 'Deadlock Guide | Flet'
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.theme = ft.Theme(color_scheme_seed=GOLD, font_family='Roboto')
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.spacing = 0
        self.page.on_resized = self.resize
        self.page.on_disconnect = self.disconnect
        self.page.on_close = self.disconnect
        if not self.page.web:
            self.page.window.width = 1100
            self.page.window.height = 850
            self.page.window.min_width = 360
            self.page.window.min_height = 520
            self.page.window.prevent_close = True
            self.page.window.on_event = self.window_event
        self.show_login()

    @staticmethod
    def start(page):
        GuideApp(page)

    @staticmethod
    def asset(path):
        return path.removeprefix('assets/')

    @staticmethod
    def text(value, size=15, color=INK, bold=False):
        return ft.Text(value, size=size, color=color,
                       weight=ft.FontWeight.BOLD if bold else ft.FontWeight.NORMAL)

    def header(self):
        controls = [ft.Image(src='ui/deadlock_logo.png', width=26, height=26),
                    self.text('DEADLOCK GUIDE', 14, INK, True),
                    ft.Container(expand=True)]
        if self.session is not None:
            controls.append(ft.TextButton('Выход', icon=ft.Icons.LOGOUT,
                                           on_click=self.exit_app))
        return ft.Container(
            content=ft.Row(controls, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            height=56, bgcolor=BG, padding=ft.padding.symmetric(horizontal=20),
            border=ft.border.only(bottom=ft.BorderSide(1, LINE)))

    def render(self, body, scene):
        # Вся страница собирается из шапки и содержимого с игровым фоном.
        self.body = ft.Container(content=body, width=self.content_width(),
                                 padding=ft.padding.symmetric(horizontal=18, vertical=20))
        frame = ft.Container(
            expand=True, bgcolor=BG,
            image=ft.DecorationImage(src=scene, fit=ft.ImageFit.COVER, opacity=0.36),
            content=ft.Row([self.body], alignment=ft.MainAxisAlignment.CENTER,
                           vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        self.page.clean()
        self.page.add(ft.Column([self.header(), frame], expand=True, spacing=0))

    def content_width(self):
        return min(self.page.width or 1100, 960)

    def resize(self, event):
        self.body.width = self.content_width()
        if self.screen == 'catalog':
            self.fill_results()
        self.page.update()

    def show_login(self):
        self.screen = 'login'
        self.login = ft.TextField(label='Логин', value=getpass.getuser(),
                                  max_length=24, autofocus=True,
                                  on_submit=self.enter)
        self.render(ft.Column([
            ft.Container(height=30),
            self.text('Deadlock Guide', 36, INK, True),
            self.text('Справочник героев и предметов. Введи имя для отчёта о работе.', 15, MUTED),
            ft.Container(width=360, content=self.login),
            ft.ElevatedButton('Войти', icon=ft.Icons.LOGIN, on_click=self.enter),
        ], spacing=16, alignment=ft.MainAxisAlignment.CENTER,
           horizontal_alignment=ft.CrossAxisAlignment.CENTER), 'scene/greenwich.webp')

    def enter(self, event):
        login = (self.login.value or '').strip()
        if not login or '|' in login or '\n' in login:
            self.login.error_text = 'Введи обычное имя без символа |'
            self.login.update()
            return
        self.session = Session(login, ROOT / 'report.txt')
        atexit.register(self.session.finish)
        self.select_section('heroes')

    def save_report(self):
        if self.session is not None:
            self.session.finish()

    def disconnect(self, event):
        self.save_report()

    def window_event(self, event):
        if event.data == 'close' or getattr(event, 'type', None) == ft.WindowEventType.CLOSE:
            self.save_report()
            self.page.window.destroy()

    def exit_app(self, event):
        self.save_report()
        self.session = None
        if self.page.web:
            self.show_login()
        else:
            self.page.window.destroy()

    def select_section(self, section):
        self.section = section
        self.event_shop = False
        self.category = ''
        self.tier = 0
        self.query = ''
        self.back_stack.clear()
        self.show_catalog()

    def select_shop(self, events):
        self.event_shop = events
        self.category = ''
        self.tier = 0
        self.query = ''
        self.show_catalog()

    def select_filter(self, category='', tier=0):
        self.category = category
        self.tier = tier
        self.show_catalog()

    def search_changed(self, event):
        self.query = event.control.value or ''
        self.fill_results()
        self.page.update()

    def show_catalog(self):
        self.screen = 'catalog'
        shop = self.section == 'items'
        title = 'Предметы' if shop else ('Избранное' if self.section == 'favorites' else 'Герои Deadlock')
        subtitle = 'Что брать, когда в кармане души.' if shop else 'Кого пикнуть и что прожимать.'
        if self.event_shop:
            subtitle = 'Подарки с подвохом, без траты душ.'
        nav = ft.Row([
            SectionButton('Герои', self.section == 'heroes', lambda e: self.select_section('heroes')),
            SectionButton('Предметы', shop, lambda e: self.select_section('items')),
            SectionButton('Избранное', self.section == 'favorites', lambda e: self.select_section('favorites')),
        ], wrap=True, spacing=8)
        controls = [self.text(title, 34, INK, True), self.text(subtitle, 15, MUTED), nav,
                    ft.Divider(height=1, color=LINE)]
        if shop:
            controls.append(ft.Row([
                SectionButton('Магазин', not self.event_shop, lambda e: self.select_shop(False)),
                SectionButton('Ивент · Брокер', self.event_shop, lambda e: self.select_shop(True), RED),
            ], wrap=True))
            if self.event_shop:
                controls.append(ft.Container(
                    content=ft.Column([self.text('Зимний Брокер · 22.12.2026', 15, RED, True),
                                      self.text('Временные предметы. В рейтинге подарки на 7, 14, 21 и 28-й минутах. В Brawl каждый раунд.', 13)],
                                      spacing=4), bgcolor='#352723', padding=10))
        controls.append(SearchField(self.query, self.search_changed))
        if shop:
            controls.append(self.filters())
        self.count = self.text('', 13, MUTED)
        self.results = ft.ListView(expand=True, spacing=0)
        controls.extend([self.count, self.results])
        self.fill_results()
        scene = 'scene/courtyard.webp' if shop else 'scene/greenwich.webp'
        self.render(ft.Column(controls, spacing=10, expand=True), scene)

    def filters(self):
        chips = []
        if self.event_shop:
            for tier in range(5):
                text = 'Все тиры' if tier == 0 else f'Тир {tier}'
                chips.append(ft.Chip(label=self.text(text, 13), selected=self.tier == tier,
                                     selected_color='#593936', bgcolor=PANEL,
                                     show_checkmark=False,
                                     on_select=lambda e, t=tier: self.select_filter(tier=t)))
        else:
            for label, category, tier in [('Все', '', 0), ('Оружие', 'weapon', 0),
                                          ('Здоровье', 'vitality', 0), ('Спиритизм', 'spirit', 0),
                                          ('Street Brawl', '', 5)]:
                chips.append(ft.Chip(label=self.text(label, 13),
                                     selected=self.category == category and self.tier == tier,
                                     selected_color='#51452E', bgcolor=PANEL,
                                     show_checkmark=False,
                                     on_select=lambda e, c=category, t=tier: self.select_filter(c, t)))
        return ft.Row(chips, wrap=True, spacing=6)

    def fill_results(self):
        if self.section == 'items':
            entities = self.catalog.find_items(self.query, self.category, self.tier, self.event_shop)
            if not self.event_shop and self.category:
                entities = [item for item in entities if item['tier'] < 5]
            rows = [self.item_row(item) for item in entities]
        else:
            favorites = self.favorites.names if self.section == 'favorites' else None
            entities = self.catalog.find_heroes(self.query, favorites)
            rows = [self.hero_row(hero) for hero in entities]
        self.count.value = f'Найдено: {len(entities)}'
        if not rows:
            self.results.controls = [self.text('Ничего не найдено. Попробуй другое имя.', 16, MUTED)]
        elif self.content_width() >= 760:
            # На широком экране помещаются по два элемента в ряд.
            self.results.controls = [ft.Row(rows[i:i + 2], spacing=18,
                                             vertical_alignment=ft.CrossAxisAlignment.START)
                                     for i in range(0, len(rows), 2)]
        else:
            self.results.controls = rows

    def star(self, hero):
        selected = hero.id in self.favorites.names
        return ft.IconButton(icon=ft.Icons.STAR if selected else ft.Icons.STAR_BORDER,
                             icon_color=GOLD if selected else MUTED,
                             tooltip='Избранное', on_click=lambda e: self.toggle_favorite(hero))

    def toggle_favorite(self, hero):
        self.favorites.toggle(hero.id)
        if self.screen == 'catalog':
            self.fill_results()
            self.page.update()
        else:
            self.show_hero(hero)

    def hero_row(self, hero):
        text = ft.Column([self.text(hero.name, 18, INK, True), self.text(hero['role'], 13, MUTED)],
                         spacing=4, expand=True)
        return CatalogRow(ft.Row([Portrait(hero), text, self.star(hero)],
                                 vertical_alignment=ft.CrossAxisAlignment.CENTER),
                          lambda e: self.open_hero(hero))

    def price(self, item):
        if item['tier'] == 5:
            return self.text('Street Brawl', 13, GOLD)
        prefix = f'Тир {item["tier"]} · ' if item.get('event', False) else ''
        return ft.Row([self.text(prefix, 13, RED),
                       ft.Image(src='ui/soul.png', width=12, height=17, color=SOUL,
                                color_blend_mode=ft.BlendMode.SRC_IN),
                       self.text(str(item['cost']), 13, SOUL, True)], spacing=4, tight=True)

    def item_row(self, item, reason=''):
        lines = [self.text(item.name, 17, INK, True), self.price(item)]
        if reason:
            lines.append(self.text(reason, 13, MUTED))
        content = ft.Row([ft.Image(src=self.asset(item['icon']), width=65, height=65,
                                   fit=ft.ImageFit.CONTAIN),
                          ft.Column(lines, expand=True, spacing=4),
                          ft.Icon(ft.Icons.CHEVRON_RIGHT, color=MUTED)],
                         vertical_alignment=ft.CrossAxisAlignment.CENTER)
        return CatalogRow(content, lambda e: self.open_item(item))

    def open_hero(self, hero):
        self.back_stack = []
        self.show_hero(hero)

    def back(self, event):
        if self.back_stack:
            self.show_hero(self.back_stack.pop())
        else:
            self.show_catalog()

    def open_item(self, item):
        if self.screen == 'hero':
            self.back_stack.append(self.current_hero)
        self.show_item(item)

    def show_hero(self, hero):
        self.screen = 'hero'
        self.current_hero = hero
        controls = [ft.TextButton('Назад', icon=ft.Icons.ARROW_BACK, on_click=self.back),
                    ft.Row([Portrait(hero, 112, 145),
                            ft.Column([self.text(hero.name, 30, INK, True),
                                       self.text(hero['ru'], 15, MUTED), self.text(hero['role'], 15, GOLD)],
                                      expand=True, spacing=5), self.star(hero)]),
                    self.text('Как играть', 21, GOLD, True), self.text(hero['tip']),
                    ft.Divider(color=LINE), self.text('Способности', 23, INK, True)]
        for ability in hero['skills']:
            controls.append(ft.Row([ft.Image(src=self.asset(ability['icon']), width=64, height=64),
                                    ft.Column([self.text(ability.name, 18, INK, True),
                                               self.text(ability['ru'], 13, MUTED),
                                               self.text(ability['description'])], expand=True, spacing=3)],
                                   vertical_alignment=ft.CrossAxisAlignment.START))
            controls.append(ft.Divider(height=1, color=LINE))
        for label, recommendations in [('Что купить', hero['build']), ('Что контрит', hero['counter'])]:
            controls.append(self.text(label, 22, GOLD, True))
            for recommendation in recommendations:
                item = self.catalog.item_by_id(recommendation['itemId'])
                if item is not None:
                    controls.append(self.item_row(item, recommendation['reason']))
        self.render(ft.ListView(controls, expand=True, spacing=12), 'scene/central_park.webp')

    def show_item(self, item):
        self.screen = 'item'
        tier = 'Легендарный' if item['tier'] == 5 else f'Тир {item["tier"]}'
        active = 'Активный' if item['active'] else 'Пассивный'
        controls = [ft.TextButton('Назад', icon=ft.Icons.ARROW_BACK, on_click=self.back),
                    ft.Row([ft.Image(src=self.asset(item['icon']), width=100, height=100),
                            ft.Column([self.text(item.name, 28, INK, True), self.text(item['ru'], 15, MUTED),
                                       self.price(item)], spacing=4, expand=True)]),
                    self.text(f'{item.category_name} · {tier} · {active}', 14, GOLD),
                    ft.Divider(color=LINE), self.text('Что даёт', 23, INK, True),
                    self.text(item['description'], 16)]
        if item.get('event', False):
            brawl = 'Может выпасть в Street Brawl.' if item['brawlAvailable'] else 'Не выпадает в Street Brawl.'
            controls.extend([ft.Divider(color=LINE), self.text(f'Ивент · Брокер · с {item["tier"] * 7}:00', 16, RED, True),
                             self.text(brawl, 14, MUTED), self.text(item.get('eventNote', ''), 14, MUTED),
                             self.text('Подарок в отдельном слоте, со случайным штрафом.', 14, MUTED)])
        elif item['tier'] == 5:
            controls.append(self.text('Только в Street Brawl. В обычном магазине не продаётся.', 14, MUTED))
        self.render(ft.ListView(controls, spacing=12, expand=True), 'scene/courtyard.webp')


if __name__ == '__main__':
    if '--web' in sys.argv:
        ft.app(target=GuideApp.start, assets_dir=str(ASSETS), view=ft.AppView.WEB_BROWSER, port=8550)
    else:
        ft.app(target=GuideApp.start, assets_dir=str(ASSETS))
