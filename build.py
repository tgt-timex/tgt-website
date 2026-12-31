#!/usr/bin/env python3
"""Static site builder for tgt.com.vn.

Reads YAML content (edited by people in /admin via Decap CMS, or by Claude),
renders Jinja templates and writes the site to ./dist. Netlify runs this on
every push:  pip install -r requirements.txt && python build.py
"""
import datetime as dt
import glob
import json
import os
import shutil

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist')
LANGS = ('vi', 'en')

T = {
    'vi': dict(
        lang_name='Tiếng Việt', other='en', other_label='EN',
        nav_products='Sản phẩm', nav_solutions='Giải pháp', nav_capability='Năng lực',
        nav_news='Thị trường', nav_stories='Chuyện nhà nông', nav_about='Về TGT',
        nav_contact='Liên hệ', nav_careers='Tuyển dụng', cta_quote='Nhận báo giá',
        tagline='Nhập khẩu & phân phối nông sản', home='Trang chủ',
        all_products='Tất cả sản phẩm', view_all='Xem tất cả', details='Quy cách chi tiết',
        quote='Báo giá', related_products='Sản phẩm liên quan', related_posts='Bài viết liên quan',
        latest_posts='Bài viết mới nhất', read_more='Đọc tiếp', specs='Quy cách tham khảo',
        specs_note='Chỉ tiêu tham khảo; thông số chính xác theo phiếu kiểm tra và hợp đồng từng lô.',
        episode='Tập', series='Loạt bài', products_title='Sản phẩm TGT TIMEX cung cấp',
        news_title='Thị trường & tin tức nông sản', stories_title='Chuyện nhà nông',
        stories_intro='Chuyện kể về hành trình của nông sản, mùa vụ và thời tiết – viết vui, đọc nhẹ, nhưng thông tin là thật.',
        solutions_title='Giải pháp cho từng nhóm khách hàng', not_found='Không tìm thấy trang',
        not_found_text='Trang bạn tìm không còn hoặc đã chuyển. Mời xem sản phẩm hoặc liên hệ với chúng tôi.',
        thanks_title='Đã nhận yêu cầu của anh/chị',
        thanks_text='Nhân viên kinh doanh TGT TIMEX sẽ liên hệ lại trong giờ làm việc. Cần gấp, vui lòng nhắn Zalo 0329 575 866.',
        back_home='Về trang chủ', en_note='',
        form_title='Nhận báo giá theo số lượng',
        form_intro='Gửi nhu cầu, nhân viên kinh doanh báo giá trong giờ làm việc. Cần gấp, nhắn Zalo trực tiếp.',
        f_name='Họ tên', f_company='Doanh nghiệp / cơ sở', f_phone='Điện thoại / Zalo', f_email='Email',
        f_product='Mặt hàng', f_type='Bạn là', f_time='Thời gian cần hàng',
        f_msg='Số lượng, quy cách, nơi giao', f_msg_ph='Ví dụ: 2 tấn đậu tương non-GMO, bao 50 kg, giao Đông Anh',
        f_send='Gửi yêu cầu báo giá', f_required='bắt buộc',
        f_types=['Cơ sở chế biến', 'Bếp ăn / nhà hàng', 'Đại lý / chợ đầu mối', 'Siêu thị / bán lẻ', 'Doanh nghiệp XNK', 'Khác'],
        f_times=['Trong tuần', 'Trong tháng', 'Hợp đồng dài hạn', 'Đang tham khảo giá'],
        f_other='Khác', f_note='* bắt buộc. Thông tin chỉ dùng để báo giá.',
        q_steps=['Gửi nhu cầu qua form hoặc Zalo', 'Nhân viên kinh doanh gọi lại xác nhận quy cách, số lượng', 'Gửi mẫu nếu cần, báo giá kèm hóa đơn VAT và lịch giao'], footer_products='Sản phẩm', footer_company='Công ty', tax='Mã số thuế',
    ),
    'en': dict(
        lang_name='English', other='vi', other_label='VI',
        nav_products='Products', nav_solutions='Solutions', nav_capability='Capabilities',
        nav_news='Market news', nav_stories='Farm stories', nav_about='About',
        nav_contact='Contact', nav_careers='Careers', cta_quote='Get a quote',
        tagline='Agricultural import & distribution', home='Home',
        all_products='All products', view_all='View all', details='Specifications',
        quote='Quote', related_products='Related products', related_posts='Related posts',
        latest_posts='Latest posts', read_more='Read more', specs='Reference specifications',
        specs_note='Reference values; exact specs follow the inspection sheet and contract of each lot.',
        episode='Episode', series='Series', products_title='Products supplied by TGT TIMEX',
        news_title='Agricultural market news', stories_title='Farm stories',
        stories_intro='Light-hearted stories about how produce travels, seasons and weather. Full stories are in Vietnamese.',
        solutions_title='Solutions by customer type', not_found='Page not found',
        not_found_text='The page you are looking for has moved. Browse our products or contact us.',
        thanks_title='We have received your request',
        thanks_text='Our sales team will contact you during business hours. For urgent requests, message us on Zalo +84 329 575 866.',
        back_home='Back to home', en_note='Detailed content is available in Vietnamese.',
        form_title='Request a quote',
        form_intro='Tell us what you need and our sales team will reply during business hours.',
        f_name='Full name', f_company='Company', f_phone='Phone / Zalo', f_email='Email',
        f_product='Product', f_type='You are', f_time='When do you need it',
        f_msg='Volume, specs, delivery place', f_msg_ph='e.g. 2 t non-GMO soybeans, 50 kg bags, delivered to Hanoi',
        f_send='Send request', f_required='required',
        f_types=['Food processor', 'Kitchen / restaurant', 'Distributor / wholesale market', 'Supermarket / retail', 'Import-export company', 'Other'],
        f_times=['This week', 'This month', 'Long-term contract', 'Just checking prices'],
        f_other='Other', f_note='* required. Used only to prepare your quote.',
        q_steps=['Send your request by form or Zalo', 'Our sales team calls back to confirm specs and volume', 'Samples if needed, then a quote with VAT invoice and delivery plan'], footer_products='Products', footer_company='Company', tax='Tax code',
    ),
}


def load(pattern):
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, pattern))):
        with open(f, encoding='utf-8') as fh:
            d = yaml.safe_load(fh) or {}
        if d.get('draft'):
            continue
        out.append(d)
    return out


def md(text):
    return markdown.markdown(text or '', extensions=['tables', 'sane_lists'])


def pick(d, key, lang):
    return d.get(f'{key}_{lang}') or d.get(f'{key}_vi') or ''


def main():
    site = yaml.safe_load(open(os.path.join(ROOT, 'data/site.yml'), encoding='utf-8'))
    products = sorted(load('content/products/*.yml'), key=lambda p: (p.get('order', 99), p['slug']))
    # Bài có ngày đăng trong tương lai (giờ Việt Nam) được ẩn cho đến đúng ngày
    from zoneinfo import ZoneInfo
    today_vn = dt.datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).date().isoformat()
    posts = [p for p in load('content/posts/*.yml') if str(p.get('date', ''))[:10] <= today_vn]
    posts = sorted(posts, key=lambda p: (str(p.get('date', '')), p.get('order', 0)), reverse=True)
    pages = {p['slug']: p for p in load('content/pages/*.yml')}
    banners = (yaml.safe_load(open(os.path.join(ROOT, 'data/banners.yml'), encoding='utf-8')) or {}).get('banners') or []

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')),
                      autoescape=select_autoescape(['html']))
    env.filters['md'] = md
    import hashlib
    asset_v = hashlib.md5((open(os.path.join(ROOT,'static/css/site.css'),'rb').read()+open(os.path.join(ROOT,'static/js/site.js'),'rb').read())).hexdigest()[:8]
    env.globals.update(asset_v=asset_v, site=site, now=dt.date.today(), pick=pick, banners=banners)

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, 'static'), DIST)

    urls = []

    def write(path, tpl, **ctx):
        full = os.path.join(DIST, path.strip('/'), 'index.html') if not path.endswith('.html') else os.path.join(DIST, path.strip('/'))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        html = env.get_template(tpl).render(**ctx)
        with open(full, 'w', encoding='utf-8') as fh:
            fh.write(html)
        if not path.endswith('.html'):
            urls.append(path)

    cat_name = {lang: {c['key']: c[lang] for c in site['product_categories']} for lang in LANGS}
    pcat_name = {lang: {c['key']: c[lang] for c in site['post_categories']} for lang in LANGS}

    for lang in LANGS:
        t = T[lang]
        P = f'/{lang}'

        def purl(p):
            return f"{P}/san-pham/{p['slug'] if lang == 'vi' else p.get('slug_en') or p['slug']}/"

        def burl(b):
            return f"{P}/tin-tuc/{b['slug'] if lang == 'vi' else b.get('slug_en') or b['slug']}/"

        def alt(path_vi, path_en):
            return {'vi': path_vi, 'en': path_en}

        base = dict(lang=lang, t=t, P=P, purl=purl, burl=burl, cat_name=cat_name[lang],
                    pcat_name=pcat_name[lang], products=products, nav_products=products)

        news = posts
        stories = [b for b in posts if b['category'] == 'chuyen-nha-nong']
        stories.sort(key=lambda b: b.get('episode', 0), reverse=True)

        write(f'{P}/', 'home.html', **base, page_alt=alt('/vi/', '/en/'),
              featured=[p for p in products if p.get('featured')],
              fresh=[p for p in products if p['category'] == 'nong-san-tuoi'],
              others=[p for p in products if p['category'] in ('nong-san-kho', 'che-bien', 'xuat-khau', 'tim-nguon')],
              latest=[b for b in posts if b['category'] in ('thi-truong', 'san-pham-chu-luc')][:4], stories=stories[:3],
              solutions=[b for b in posts if b['category'] == 'giai-phap'])

        groups = [(c, [p for p in products if p['category'] == c['key']]) for c in site['product_categories']]
        write(f'{P}/san-pham/', 'products.html', **base, groups=groups, page_alt=alt('/vi/san-pham/', '/en/san-pham/'))
        for p in products:
            rel = [q for q in products if q['category'] == p['category'] and q is not p][:3]
            if len(rel) < 3:
                rel += [q for q in products if q is not p and q not in rel and q['category'] == 'nong-san-tuoi'][:3 - len(rel)]
            write(purl(p), 'product.html', **base, p=p, related=rel,
                  page_alt=alt(f"/vi/san-pham/{p['slug']}/", f"/en/san-pham/{p.get('slug_en') or p['slug']}/"))

        write(f'{P}/tin-tuc/', 'posts.html', **base, items=news, title=t['news_title'], intro='',
              page_alt=alt('/vi/tin-tuc/', '/en/tin-tuc/'), tabs=True)
        write(f'{P}/chuyen-nha-nong/', 'posts.html', **base, items=stories, title=t['stories_title'],
              intro=t['stories_intro'], page_alt=alt('/vi/chuyen-nha-nong/', '/en/chuyen-nha-nong/'), tabs=False)
        write(f'{P}/giai-phap/', 'posts.html', **base, items=[b for b in posts if b['category'] == 'giai-phap'],
              title=t['solutions_title'], intro='', page_alt=alt('/vi/giai-phap/', '/en/giai-phap/'), tabs=False)
        for b in posts:
            same = [x for x in posts if x['category'] == b['category'] and x is not b][:3]
            nxt = None
            if b.get('series'):
                nxt = next((x for x in stories if x.get('episode') == b.get('episode', 0) + 1), None)
            write(burl(b), 'post.html', **base, b=b, related=same, next_ep=nxt,
                  page_alt=alt(f"/vi/tin-tuc/{b['slug']}/", f"/en/tin-tuc/{b.get('slug_en') or b['slug']}/"))

        write(f'{P}/gioi-thieu/', 'about.html', **base, pg=pages['gioi-thieu'],
              page_alt=alt('/vi/gioi-thieu/', '/en/gioi-thieu/'))
        for slug in ('tuyen-dung',):
            write(f'{P}/{slug}/', 'page.html', **base, pg=pages[slug], extra=[],
                  page_alt=alt(f'/vi/{slug}/', f'/en/{slug}/'))
        write(f'{P}/nang-luc/', 'page.html', **base, pg=pages['nang-luc'],
              extra=[b for b in posts if b['category'] == 'nang-luc'],
              page_alt=alt('/vi/nang-luc/', '/en/nang-luc/'))
        write(f'{P}/lien-he/', 'contact.html', **base, page_alt=alt('/vi/lien-he/', '/en/lien-he/'))
        write(f'{P}/cam-on/', 'thanks.html', **base, page_alt=alt('/vi/cam-on/', '/en/cam-on/'), noindex=True)

    write('404.html', '404.html', **dict(lang='vi', t=T['vi'], P='/vi', page_alt={'vi': '/vi/', 'en': '/en/'},
                                        products=products, nav_products=products, cat_name=cat_name['vi'],
                                        pcat_name=pcat_name['vi'], purl=lambda p: f"/vi/san-pham/{p['slug']}/",
                                        burl=lambda b: f"/vi/tin-tuc/{b['slug']}/"))

    # sitemap + robots
    today = dt.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        if '/cam-on/' in u:
            continue
        sm.append(f"<url><loc>{site['site_url']}{u}</loc><lastmod>{today}</lastmod></url>")
    sm.append('</urlset>')
    open(os.path.join(DIST, 'sitemap.xml'), 'w').write('\n'.join(sm))
    open(os.path.join(DIST, 'robots.txt'), 'w').write(
        f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {site['site_url']}/sitemap.xml\n")
    print(f'Built {len(urls)} pages, {len(products)} products, {len(posts)} posts -> dist/')


if __name__ == '__main__':
    main()
