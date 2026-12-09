"""기능 중심 테스트의 공통 도구.

- 테스트 DB에 원본 서버와 같은 예제 데이터(bakerydemo/base/fixtures)를 넣는다.
- 화면을 「유저가 보는 글 · 순서 · 링크」로 읽는다. HTML의 세부 구조는 보지 않는다.
- 기대값은 tests/expected/ 의 파일이다. 원본(Wagtail 2.16)이 실제로 낸 출력이다.

이 파일은 원본 판과 목표 판 양쪽에서 고치지 않고 돌아야 한다. 그래서 Wagtail의
모듈 경로를 직접 불러오지 않고 django.apps 로 모델을 찾는다.
"""
import json
import os
import re
import shutil
import tempfile

from bs4 import BeautifulSoup

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

import wagtail

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expected')
FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')

# 예제 데이터에서 테스트 DB에 넣지 않는 것. 관리 화면의 권한과 검색어 집계라
# 유저가 쓰는 기능이 아니고, 판마다 표의 꼴이 다르다.
SKIP_MODELS = (
    'auth.group',
    'wagtailcore.grouppagepermission',
    'wagtailsearch.query',
    'wagtailsearch.querydailyhits',
)

# 기대값을 새로 쓰는 것은 원본 판에서만 된다(아래 check 참고).
CAPTURE = os.environ.get('BAKERY_CAPTURE_EXPECTED') == '1'


def model(app_label, name):
    return apps.get_model(app_label, name)


def clean(text):
    """글자만 남긴다: 줄바꿈 · 들여쓰기 · 줄바꿈 없는 공백을 한 칸으로."""
    return re.sub(r'\s+', ' ', text.replace('\xa0', ' ')).strip()


def text_of(element):
    return clean(element.get_text(' '))


def load_site():
    """원본의 load_initial_data 명령이 하는 일을 테스트 DB에 한다."""
    Site = model('wagtailcore', 'Site')
    Page = model('wagtailcore', 'Page')
    Locale = model('wagtailcore', 'Locale')

    # Wagtail이 설치 때 만드는 기본 사이트와 환영 페이지를 지운다(원본 명령과 같다).
    Site.objects.filter(hostname='localhost').delete()
    for page in Page.objects.filter(title='Welcome to your new Wagtail site!'):
        page.delete()

    with open(os.path.join(FIXTURES_DIR, 'bakerydemo.json'), encoding='utf-8') as f:
        objects = json.load(f)

    default_locale = Locale.get_default().pk
    kept = []
    for obj in objects:
        if obj['model'] in SKIP_MODELS:
            continue
        # 예제 데이터에는 언어 값이 없다. 원본 판은 넣을 때 기본 언어로 채웠다.
        # 같은 결과가 되게 여기서 기본 언어를 적어 넣는다.
        cls = apps.get_model(obj['model'])
        field_names = {f.name for f in cls._meta.get_fields()}
        if 'locale' in field_names and 'locale' not in obj['fields']:
            obj['fields']['locale'] = default_locale
        kept.append(obj)

    handle, path = tempfile.mkstemp(suffix='.json')
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as f:
            json.dump(kept, f)
        call_command('loaddata', path, verbosity=0, ignorenonexistent=True)
    finally:
        os.remove(path)

    call_command('update_index', verbosity=0)


class SiteTestCase(TestCase):
    """예제 데이터가 든 사이트에서 도는 테스트의 바탕."""

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        # 그림 파일은 임시 폴더에 둔다. 실제 media 폴더를 건드리지 않는다.
        cls._media_root = tempfile.mkdtemp(prefix='bakerydemo-test-media-')
        shutil.copytree(
            os.path.join(FIXTURES_DIR, 'media'), cls._media_root, dirs_exist_ok=True
        )
        cls._settings = override_settings(MEDIA_ROOT=cls._media_root)
        cls._settings.enable()
        cache.clear()
        try:
            super().setUpClass()
        except Exception:
            cls._settings.disable()
            shutil.rmtree(cls._media_root, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._settings.disable()
        shutil.rmtree(cls._media_root, ignore_errors=True)
        cache.clear()

    @classmethod
    def setUpTestData(cls):
        load_site()

    def setUp(self):
        cache.clear()

    # ---- 화면 읽기 -------------------------------------------------------

    def get(self, path, **kwargs):
        return self.client.get(path, **kwargs)

    def page(self, path, status=200, follow=False):
        """화면을 열어 (응답, 읽은 문서)를 돌려준다."""
        response = self.client.get(path, follow=follow)
        self.assertEqual(response.status_code, status, '%s 의 응답 코드' % path)
        return response, BeautifulSoup(response.content.decode('utf-8'), 'html.parser')

    def main_text(self, soup):
        """본문 영역에서 유저가 읽는 글."""
        main = soup.find('main')
        for hidden in main.find_all(['script', 'style']):
            hidden.decompose()
        return text_of(main)

    def body_text(self, soup):
        body = soup.find('body')
        for hidden in body.find_all(['script', 'style']):
            hidden.decompose()
        return text_of(body)

    def links(self, element, prefix):
        """주소가 prefix로 시작하는 링크를 화면 순서대로: [글, 주소]."""
        return [
            [text_of(a), a['href']]
            for a in element.find_all('a', href=True)
            if a['href'].startswith(prefix)
        ]

    def top_menu(self, soup):
        """위 메뉴: 빵 목록으로 가는 링크가 든 첫 nav의 링크들."""
        for nav in soup.find_all('nav'):
            if nav.find('a', href='/breads/'):
                return nav
        self.fail('위 메뉴를 찾지 못했다')

    def stylesheet_text(self, soup):
        """화면이 불러오는 저장소 안의 CSS를 모두 이어 붙인 글."""
        chunks = []
        for link in soup.find_all('link', href=True):
            rel = link.get('rel') or []
            href = link['href']
            if 'stylesheet' in rel and href.startswith(settings.STATIC_URL):
                found = finders.find(href[len(settings.STATIC_URL):].split('?')[0])
                self.assertTrue(found, 'CSS 파일이 없다: %s' % href)
                with open(found, encoding='utf-8', errors='replace') as f:
                    chunks.append(f.read())
        return '\n'.join(chunks)

    def api(self, path, status=200):
        response = self.client.get(path)
        self.assertEqual(response.status_code, status, '%s 의 응답 코드' % path)
        return json.loads(response.content.decode('utf-8'))

    def api_all(self, path):
        """목록 API를 끝까지 읽는다(한 번에 20개)."""
        items, offset, total = [], 0, None
        joiner = '&' if '?' in path else '?'
        while total is None or offset < total:
            data = self.api('%s%slimit=20&offset=%d' % (path, joiner, offset))
            total = data['meta']['total_count']
            items.extend(data['items'])
            offset += 20
        return {'total_count': total, 'items': items}

    # ---- 기대값과 견주기 -------------------------------------------------

    def check(self, name, observed):
        """본 것을 tests/expected/<name>.json 과 견준다.

        BAKERY_CAPTURE_EXPECTED=1 이면 견주지 않고 파일을 쓴다. 기대값은 원본이
        낸 출력이어야 하므로, 쓰기는 원본 판(Wagtail 2.x)에서만 된다.
        """
        path = os.path.join(EXPECTED_DIR, name + '.json')
        # JSON으로 한 번 돌려서 튜플 · 리스트 차이를 없앤다.
        observed = json.loads(json.dumps(observed, ensure_ascii=False))
        if CAPTURE:
            if wagtail.VERSION[0] >= 3:
                self.fail('기대값은 원본 판(Wagtail 2.16)에서만 쓴다. 지금 판: %s'
                          % wagtail.__version__)
            os.makedirs(EXPECTED_DIR, exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(observed, f, ensure_ascii=False, indent=2, sort_keys=True)
                f.write('\n')
            return
        self.assertTrue(os.path.exists(path), '기대값 파일이 없다: %s' % path)
        with open(path, encoding='utf-8') as f:
            expected = json.load(f)
        self.assertEqual(expected, observed, '기대값(원본의 출력) %s.json 과 다르다' % name)
