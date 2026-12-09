"""기능 중심 테스트 — notes/keep.md 의 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 기대값(tests/expected/)은
2022년 원본(태그 legacy-start, Wagtail 2.16.3 · Django 4.0.10)이 실제로 낸 출력이다.
테스트 이름은 notes/keep.md 의 번호로 시작한다.
"""
import datetime
from unittest import mock

from django.conf import settings
from django.contrib.staticfiles import finders

from .support import SiteTestCase, model, text_of

BLOG_POST = '/blog/icelandic-baking/'
BREAD = '/breads/bolani/'
LOCATIONS = [
    '/locations/akranes/',
    '/locations/new-york/',
    '/locations/hofn/',
    '/locations/reykjavik/',
    '/locations/wellington/',
    '/locations/london/',
]
OPEN_TEXT = 'This location is currently open'
CLOSED_TEXT = 'Sorry, this location is currently closed'
CONTACT = {
    'subject': 'Hello',
    'your_name': 'Test Baker',
    'your_email': 'baker@example.com',
    'purpose': 'Question',
    'body': 'Do you deliver?',
}


def at(year, month, day, hour, minute):
    """매장의 영업 상태가 보는 「지금」을 고정한다."""
    fixed = datetime.datetime(year, month, day, hour, minute)
    patcher = mock.patch('bakerydemo.locations.models.datetime')
    mocked = patcher.start()
    mocked.now.return_value = fixed
    return patcher


class FeatureTests(SiteTestCase):

    # ---- A. 요청의 여덟 줄 -----------------------------------------------

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다
    def test_a1_home_and_top_menu_reach_every_screen(self):
        _, soup = self.page('/')
        menu = [[text_of(a), a['href']]
                for a in self.top_menu(soup).find_all('a', href=True) if text_of(a)]
        statuses = [[href, self.get(href).status_code] for _, href in menu]
        self.check('a1_menu', {
            'home_heading': text_of(soup.find('h1')),
            'logo_link': self.links(soup, '/')[0],
            'menu': menu,
            'menu_statuses': statuses,
        })

    # 메뉴(좁은 화면): ☰ 단추로 메뉴가 열린다 — 단추가 메뉴를 가리키고 JS 파일이 있는 데까지
    def test_a2_mobile_menu_button_controls_the_menu(self):
        _, soup = self.page('/')
        nav = self.top_menu(soup)
        button = None
        for candidate in soup.find_all('button'):
            target = (candidate.get('data-target') or candidate.get('data-bs-target')
                      or candidate.get('aria-controls') or '')
            if target.lstrip('#') == nav.get('id'):
                button = candidate
        self.assertIsNotNone(button, '위 메뉴를 여닫는 단추가 없다')
        scripts = [s['src'] for s in soup.find_all('script', src=True)
                   if s['src'].startswith(settings.STATIC_URL)]
        self.assertTrue(scripts, '화면이 불러오는 JS 파일이 없다')
        for src in scripts:
            self.assertTrue(
                finders.find(src[len(settings.STATIC_URL):].split('?')[0]),
                'JS 파일이 없다: %s' % src)
        self.check('a2_mobile_menu', {
            'button_label': button.get('aria-label'),
            'menu_items': [text_of(a) for a in nav.find_all('a', href=True) if text_of(a)],
        })

    # 블로그: 글 목록의 순서가 그대로다
    def test_a3_blog_index_lists_posts_in_order(self):
        _, soup = self.page('/blog/')
        posts = [link for link in self.links(soup.find('main'), '/blog/')
                 if not link[1].startswith('/blog/tags/')]
        self.check('a3_blog_order', posts)

    # 블로그: 태그를 누르면 그 태그의 글만 남는다
    def test_a4_blog_tag_shows_only_tagged_posts(self):
        _, soup = self.page('/blog/')
        tags = self.links(soup.find('main'), '/blog/tags/')
        observed = {'tags': tags, 'posts_by_tag': {}}
        for name, href in tags:
            _, tag_soup = self.page(href, follow=True)
            main = tag_soup.find('main')
            observed['posts_by_tag'][name] = {
                'heading_line': 'Viewing all blog posts by %s' % name in self.main_text(tag_soup),
                'posts': [link[1] for link in self.links(main, '/blog/')
                          if not link[1].startswith('/blog/tags/')],
            }
        self.check('a4_blog_tags', observed)

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_a5_breads_index_shows_origin_and_type(self):
        _, soup = self.page('/breads/')
        self.check('a5_breads', self.links(soup.find('main'), '/breads/'))

    # 매장: 영업시간과 영업 상태 문구가 보인다 (시각을 고정한다)
    def test_a6_location_shows_hours_and_open_status(self):
        observed = {'hours': {}, 'status': {}}
        # 수요일 낮 12시 — 매장 여섯 곳의 영업시간과 문구
        patcher = at(2019, 3, 6, 12, 0)
        try:
            for path in LOCATIONS:
                _, soup = self.page(path)
                observed['hours'][path] = [text_of(t) for t in soup.find_all('time')]
        finally:
            patcher.stop()
        # 결과가 바뀌는 바로 그 시각과 한 칸 넘은 시각.
        # 화요일 · 목요일은 영업시간 안인데도 닫혔다고 나온다 — 원본의 버그로 보임
        # (요일 이름 TUE/THU 와 데이터의 TUES/THUR 가 어긋난다). 지금 동작이라 그대로 지킨다.
        moments = [
            ('mon 08:59', (2019, 3, 4, 8, 59)),
            ('mon 09:00', (2019, 3, 4, 9, 0)),
            ('mon 18:00', (2019, 3, 4, 18, 0)),
            ('mon 18:01', (2019, 3, 4, 18, 1)),
            ('tue 12:00', (2019, 3, 5, 12, 0)),
            ('wed 12:00', (2019, 3, 6, 12, 0)),
            ('thu 12:00', (2019, 3, 7, 12, 0)),
            ('fri 12:00', (2019, 3, 8, 12, 0)),
            ('sat 12:00', (2019, 3, 9, 12, 0)),
            ('sun 12:00', (2019, 3, 10, 12, 0)),
        ]
        for label, moment in moments:
            patcher = at(*moment)
            try:
                row = {}
                for path in LOCATIONS:
                    _, soup = self.page(path)
                    text = self.main_text(soup)
                    is_open, is_closed = OPEN_TEXT in text, CLOSED_TEXT in text
                    self.assertNotEqual(is_open, is_closed, '%s 의 영업 상태 문구' % path)
                    row[path] = OPEN_TEXT if is_open else CLOSED_TEXT
                observed['status'][label] = row
            finally:
                patcher.stop()
        self.check('a6_locations', observed)

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_a7_search_finds_posts_breads_and_locations(self):
        observed = {}
        for query in ['bread', 'reykjavik', 'yeast', 'bagel']:
            _, soup = self.page('/search/?q=%s' % query)
            main = soup.find('main')
            observed[query] = sorted(
                [text_of(a.parent), a['href']] for a in main.find_all('a', href=True))
        # 위 검색 칸이 보내는 주소(/search)도 검색 화면에 닿는다
        _, soup = self.page('/search?q=bread', follow=True)
        observed['header_form'] = sorted(
            a['href'] for a in soup.find('main').find_all('a', href=True))
        self.check('a7_search', observed)

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_a8_contact_form_shows_thanks(self):
        _, soup = self.page('/contact-us/')
        form = soup.find('main').find('form')
        fields = [f['name'] for f in form.find_all(['input', 'select', 'textarea'])
                  if f.get('name') and f['name'] != 'csrfmiddlewaretoken']
        response = self.client.post('/contact-us/', CONTACT)
        self.assertEqual(response.status_code, 200)
        from bs4 import BeautifulSoup
        thanks = BeautifulSoup(response.content.decode('utf-8'), 'html.parser')
        self.check('a8_contact', {
            'labels': [text_of(label) for label in form.find_all('label')],
            'fields': fields,
            'purpose_choices': [o.get('value') for o in form.find_all('option')],
            'thanks_screen': self.main_text(thanks),
        })

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_a9_api_pages_list_is_unchanged(self):
        first = self.api('/api/v2/pages/')
        self.check('a9_api_pages', {
            'first_page': first,
            'all_pages': self.api_all('/api/v2/pages/'),
        })

    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_a10_pages_and_images_are_all_there(self):
        Page = model('wagtailcore', 'Page')
        Image = model('wagtailimages', 'Image')
        self.check('a10_data', {
            'page_count': Page.objects.count(),
            'live_page_count': Page.objects.filter(live=True).count(),
            'image_count': Image.objects.count(),
            'pages': [[p.pk, p.url_path, p.title] for p in Page.objects.order_by('pk')],
            'images': [[i.pk, i.title, i.width, i.height] for i in Image.objects.order_by('pk')],
        })

    # ---- B. 둘러보며 더한 기능 -------------------------------------------

    # 홈 추천 구역: Breads · Locations · Blog 세 구역에 하위 페이지가 보인다
    def test_b1_home_shows_featured_sections(self):
        _, soup = self.page('/')
        main = soup.find('main')
        self.check('b1_home', {
            'text': self.main_text(soup),
            'links': [link for prefix in ('/breads/', '/locations/', '/blog/', '/about/')
                      for link in self.links(main, prefix)],
            'image_count': len(main.find_all('img')),
        })

    # 바닥글: 문구와 아이콘 링크 셋
    def test_b2_footer_shows_text_and_icon_links(self):
        _, soup = self.page('/')
        footer = soup.find('footer')
        icons = sorted({c for i in footer.find_all('i') for c in i.get('class', [])
                        if c.startswith('fa-') and c not in (
                            'fa-stack-1x', 'fa-stack-2x', 'fa-inverse', 'fa-lg')})
        css = self.stylesheet_text(soup)
        for icon in icons:
            self.assertIn('.%s:before' % icon, css.replace('::before', ':before'),
                          '아이콘 %s 을 그릴 CSS가 없다' % icon)
        self.check('b2_footer', {
            'text': text_of(footer),
            'links': [a['href'] for a in footer.find_all('a', href=True)],
            'icons': icons,
        })

    # 경로 표시: Home(집 아이콘) › 구역 › 제목
    def test_b3_breadcrumbs_show_the_path(self):
        _, soup = self.page(BLOG_POST)
        crumbs = soup.find('nav', attrs={'aria-label': 'breadcrumb'})
        home_icon = crumbs.find('i')
        css = self.stylesheet_text(soup)
        self.assertIn('.fa-home:before', css.replace('::before', ':before'),
                      '집 아이콘을 그릴 CSS가 없다')
        _, home = self.page('/')
        home_crumbs = home.find('nav', attrs={'aria-label': 'breadcrumb'})
        self.check('b3_breadcrumbs', {
            'items': [text_of(li) for li in crumbs.find_all('li')],
            'links': [a['href'] for a in crumbs.find_all('a', href=True)],
            'home_icon': sorted(home_icon.get('class', [])),
            'on_home_page': [text_of(li) for li in home_crumbs.find_all('li')] if home_crumbs else [],
        })

    # 블로그 글: 글쓴이 · 발행일 · 본문 · 태그
    def test_b4_blog_post_shows_author_date_body_and_tags(self):
        observed = {}
        for path in [BLOG_POST, '/blog/joy-baking-soda/']:
            _, soup = self.page(path)
            main = soup.find('main')
            observed[path] = {
                'text': self.main_text(soup),
                'tags': self.links(main, '/blog/tags/'),
                'image_count': len(main.find_all('img')),
            }
        self.check('b4_blog_post', observed)

    # 없는 태그: 블로그 목록으로 돌아가 알림을 보인다
    def test_b5_unknown_tag_goes_back_with_a_notice(self):
        response, soup = self.page('/blog/tags/nosuchtag/', follow=True)
        _, bare = self.page('/blog/tags/', follow=True)
        self.check('b5_unknown_tag', {
            'lands_on': response.request['PATH_INFO'],
            'notice_shown': 'There are no blog posts tagged with "nosuchtag"' in self.body_text(soup),
            'post_count': len([link for link in self.links(soup.find('main'), '/blog/')
                               if not link[1].startswith('/blog/tags/')]),
            'tags_without_name_lands_on_post_count': len(
                [link for link in self.links(bare.find('main'), '/blog/')
                 if not link[1].startswith('/blog/tags/')]),
        })

    # 빵 상세: 원산지 · 종류 · 재료
    def test_b6_bread_page_shows_origin_type_and_ingredients(self):
        observed = {}
        for path in [BREAD, '/breads/anadama-bread/', '/breads/bagel/']:
            _, soup = self.page(path)
            observed[path] = self.main_text(soup)
        # 예제 데이터의 빵에는 재료가 하나도 없다. 재료 줄도 지키도록 하나에 넣어 본다.
        BreadPage = model('breads', 'BreadPage')
        BreadIngredient = model('breads', 'BreadIngredient')
        bagel = BreadPage.objects.get(slug='bagel')
        bagel.ingredients.set(BreadIngredient.objects.filter(name__in=['Flour', 'Water', 'Salt']))
        bagel.save()
        _, soup = self.page('/breads/bagel/')
        observed['/breads/bagel/ with ingredients'] = self.main_text(soup)
        self.check('b6_bread_page', observed)

    # 빵 쪽 나눔: previous 1 next, 범위를 넘으면 마지막 쪽
    def test_b7_breads_pagination(self):
        _, soup = self.page('/breads/')
        pagination = soup.find('main').find('ul', class_='pagination')
        _, beyond = self.page('/breads/?page=2')
        _, not_a_number = self.page('/breads/?page=abc')
        self.check('b7_breads_pagination', {
            'pagination': text_of(pagination),
            'beyond_last_page': [l[1] for l in self.links(beyond.find('main'), '/breads/')],
            'not_a_number': [l[1] for l in self.links(not_a_number.find('main'), '/breads/')],
        })

    # 매장 목록: 이름순, 주소와 Map 단추
    def test_b8_locations_index_lists_by_name(self):
        _, soup = self.page('/locations/')
        main = soup.find('main')
        self.check('b8_locations', {
            'locations': self.links(main, '/locations/'),
            'addresses': [text_of(a) for a in main.find_all('address')],
            'map_links': self.links(main, 'https://google.com/maps/'),
        })

    # 매장 지도 · 주소
    def test_b9_location_shows_address_and_map(self):
        observed = {}
        patcher = at(2019, 3, 6, 12, 0)
        try:
            for path in LOCATIONS:
                response, soup = self.page(path)
                html = response.content.decode('utf-8')
                address = soup.find('main').find('address')
                LocationPage = model('locations', 'LocationPage')
                location = LocationPage.objects.get(slug=path.strip('/').split('/')[-1])
                lat, lng = location.lat_long.split(',')
                observed[path] = {
                    'address': text_of(address),
                    'text': self.main_text(soup),
                    'map_centre_on_page': ('lat: %s' % lat) in html and ('lng: %s' % lng) in html,
                    'map_script': any(
                        s['src'].startswith('https://maps.googleapis.com/maps/api/js?key=')
                        for s in soup.find_all('script', src=True)),
                }
        finally:
            patcher.stop()
        self.check('b9_location_map', observed)

    # 검색(없는 말 · 빈 칸)
    def test_b10_search_with_no_match_or_no_query(self):
        _, none = self.page('/search/?q=zzzzqq')
        _, empty = self.page('/search/?q=')
        _, missing = self.page('/search/')
        self.check('b10_search_messages', {
            'no_match': self.main_text(none),
            'empty_query': self.main_text(empty),
            'no_query': self.main_text(missing),
        })

    # 문의(빠뜨림): 감사 화면 없이 폼이 다시 보인다
    def test_b11_incomplete_contact_form_is_shown_again(self):
        FormSubmission = model('wagtailforms', 'FormSubmission')
        before = FormSubmission.objects.count()
        response = self.client.post('/contact-us/', {'your_email': 'not-an-email'})
        self.assertEqual(response.status_code, 200)
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.content.decode('utf-8'), 'html.parser')
        form = soup.find('main').find('form')
        self.check('b11_contact_incomplete', {
            'thanks_shown': "Thanks! We've received your message" in self.main_text(soup),
            'form_shown_again': form is not None,
            'fields': [f['name'] for f in form.find_all(['input', 'select', 'textarea'])
                       if f.get('name') and f['name'] != 'csrfmiddlewaretoken'],
            'new_submissions': FormSubmission.objects.count() - before,
        })

    # 문의 저장: 보낸 문의가 DB에 쌓인다
    def test_b12_contact_form_is_saved(self):
        import json
        FormSubmission = model('wagtailforms', 'FormSubmission')
        before = FormSubmission.objects.count()
        self.client.post('/contact-us/', CONTACT)
        self.assertEqual(FormSubmission.objects.count(), before + 1)
        saved = FormSubmission.objects.order_by('-pk').first().form_data
        if isinstance(saved, str):
            saved = json.loads(saved)
        self.check('b12_contact_saved', {
            'new_submissions': FormSubmission.objects.count() - before,
            'saved': saved,
        })

    # 갤러리: 그림 11장이 제목과 함께
    def test_b13_gallery_shows_images_with_titles(self):
        _, soup = self.page('/gallery/')
        main = soup.find('main')
        self.check('b13_gallery', {
            'captions': [text_of(c) for c in main.find_all('figcaption')],
            'image_count': len(main.find_all('img')),
            'text': self.main_text(soup),
        })

    # 소개: 제목과 본문
    def test_b14_about_page_shows_title_and_body(self):
        _, soup = self.page('/about/')
        self.check('b14_about', {
            'text': self.main_text(soup),
            'image_count': len(soup.find('main').find_all('img')),
        })

    # 없는 주소는 404다
    def test_b15_unknown_address_is_404(self):
        self.check('b15_not_found', {
            path: self.get(path).status_code
            for path in ['/nosuchpage/', '/blog/nosuchpost/', '/breads/nosuchbread/']
        })

    # 사이트맵: 주소 30개
    def test_b16_sitemap_lists_every_page(self):
        import re
        response = self.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        locs = re.findall(r'<loc>(.*?)</loc>', response.content.decode('utf-8'))
        self.check('b16_sitemap', {'count': len(locs), 'addresses': sorted(locs)})

    # API 한 건: 종류마다 한 페이지씩
    def test_b17_api_page_detail_is_unchanged(self):
        Page = model('wagtailcore', 'Page')
        paths = ['/home/', '/home/blog/', '/home/blog/icelandic-baking/', '/home/breads/',
                 '/home/breads/bolani/', '/home/locations/', '/home/locations/reykjavik/',
                 '/home/gallery/', '/home/contact-us/', '/home/about/']
        observed = {}
        for path in paths:
            page = Page.objects.get(url_path=path)
            observed[path] = self.api('/api/v2/pages/%d/' % page.pk)
        self.check('b17_api_page_detail', observed)

    # API 그림: 37건
    def test_b18_api_images_list_is_unchanged(self):
        self.check('b18_api_images', {
            'all_images': self.api_all('/api/v2/images/'),
            'documents': self.api('/api/v2/documents/'),
        })

    # API 걸러 읽기: 종류 · 검색어, 한도를 넘으면 400
    def test_b19_api_filters(self):
        def ids(path):
            return sorted(item['id'] for item in self.api(path)['items'])
        self.check('b19_api_filters', {
            'type_blog': ids('/api/v2/pages/?type=blog.BlogPage'),
            'type_bread': ids('/api/v2/pages/?type=breads.BreadPage'),
            'type_location': ids('/api/v2/pages/?type=locations.LocationPage'),
            'search_bread': ids('/api/v2/pages/?search=bread'),
            'child_of_blog': ids('/api/v2/pages/?child_of=61'),
            'limit_too_high': self.api('/api/v2/pages/?limit=100', status=400),
        })
