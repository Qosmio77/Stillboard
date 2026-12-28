"""Exercise the photo clock without contacting weather or other external services."""
import os
import re
from pathlib import Path
from playwright.sync_api import expect
from daylight import solar_page


def check_photo_times(browser, base):
    # The mock Observatory clock has sunrise at 06:41 and sunset at 17:47.
    page, errors = solar_page(browser, base, 'Asia/Hong_Kong', '2026-12-18T06:10:59+08:00', observatory=True)
    expect(page.get_by_role('button', name='夜間模式')).to_have_attribute('title', re.compile('日出 06:41'))
    page.get_by_role('button', name='天氣鐘', exact=True).click()
    photo = page.locator('#clock-photo')
    expect(photo).to_have_attribute('src', 'assets/twilight-photo.jpg')
    for time, scene in [
        ('06:11:00', 'dawn'), ('06:41:00', 'sunrise'), ('07:41:00', 'harbour'),
        ('12:14:00', 'midday'), ('14:30:00', 'afternoon'), ('16:17:00', 'golden'),
        ('17:27:00', 'sundown'), ('17:47:00', 'dusk'), ('18:27:00', 'twilight'),
    ]:
        page.clock.set_fixed_time(f'2026-12-18T{time}+08:00')
        if scene != 'dawn':  # Verify both normal ticking and waking up after a boundary.
            page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        expect(photo).to_have_attribute('src', f'assets/{scene}-photo.jpg')
        photo.evaluate('img => img.decode()')
        assert photo.evaluate('img => img.naturalWidth >= 1920')
        assert scene + '-photo.jpg' in page.locator('body').evaluate(
            "body => getComputedStyle(body).getPropertyValue('--photo')"
        )

    def select_photo(label):
        page.get_by_role('button', name='主題與字體').click()
        page.get_by_role('button', name=label, exact=True).click()
        page.get_by_role('button', name='套用', exact=True).click()

    select_photo('富士倒影')
    page.clock.set_fixed_time('2026-12-19T12:00:00+08:00')
    page.reload()
    expect(photo).to_have_attribute('src', 'assets/fuji-photo.jpg')
    select_photo('維港一日')
    expect(photo).to_have_attribute('src', 'assets/midday-photo.jpg')
    assert not errors, errors
    page.context.close()
    print('Timed photos passed: all nine scenes, automatic changes, resume and fixed photos.')


def check_minute_display(browser, base):
    page, errors = solar_page(browser, base, 'Asia/Hong_Kong', '2026-12-18T11:59:59+08:00')
    digits = page.locator('.digits')
    expect(digits).to_have_text('11:59')
    expect(digits).to_have_attribute('data-typeface', 'modern')
    expect(page.locator('#clock')).to_have_css('font-family', re.compile('^Manrope'))
    expect(page.locator('#ap')).to_be_hidden()
    page.get_by_role('button', name='切換純時鐘模式').click()
    expect(digits).to_have_text('11:59')
    # Old installations saved seconds by default, including when no font was selected.
    page.evaluate("""localStorage.setItem('still.settings', JSON.stringify({seconds:true,layout:'weather'}))""")
    page.reload()
    expect(digits).to_have_text('11:59')
    expect(digits).to_have_attribute('data-typeface', 'modern')
    page.get_by_role('button', name='設定', exact=True).click()
    expect(page.get_by_role('combobox', name='秒數')).to_have_count(0)
    page.get_by_role('combobox', name='時間格式').select_option('12')
    page.get_by_role('button', name='儲存設定').click()
    expect(digits).to_have_text(re.compile(r'^\s*11:59\s*AM\s*$'))
    page.clock.set_fixed_time('2026-12-18T12:00:00+08:00')
    expect(digits).to_have_text(re.compile(r'^\s*12:00\s*PM\s*$'))
    page.set_viewport_size(dict(width=320, height=568))
    expect(digits).to_be_in_viewport(ratio=0.99)
    expect(page.locator('#ap')).to_be_visible()
    assert not errors, errors
    page.context.close()
    print('Minute display passed across all modes, saved settings, 12-hour noon and 24-hour display.')


def check_weather_clock(browser, base):
    check_minute_display(browser, base)
    check_photo_times(browser, base)
    ctx = browser.new_context(timezone_id='Asia/Hong_Kong', locale='zh-HK', service_workers='block')
    report = {
        'temperature': {'data': [{'place': '香港天文台', 'unit': 'C', 'value': 24}]},
        'humidity': {'data': [{'place': '香港天文台', 'unit': 'percent', 'value': 73}]},
        'icon': [51], 'updateTime': '2026-04-08T10:00:00+08:00',
    }

    def respond(route):
        url = route.request.url
        if url.startswith(base):
            route.continue_()
        elif report and 'dataType=rhrread' in url:
            route.fulfill(json=report)
        else:
            route.abort()

    ctx.route('**/*', respond)
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.clock.set_fixed_time('2026-04-08T10:08:32+08:00')
    page.goto(base)
    launch = page.get_by_role('button', name='天氣鐘', exact=True)
    weather = page.get_by_role('region', name='香港即時天氣')
    refresh = page.get_by_role('button', name=re.compile('香港天文台'))
    expect(launch).to_be_visible()
    expect(weather).to_be_hidden()
    launch.click()
    expect(weather).to_contain_text('24°')
    expect(weather).to_contain_text('濕度 73%')
    expect(weather).to_contain_text('10:00 更新')
    expect(page.get_by_text('10:08', exact=True)).to_be_visible()
    expect(page.locator('#clock-photo')).to_have_attribute('src', 'assets/harbour-photo.jpg')
    expect(page.get_by_role('group', name='切換資訊頁')).to_be_hidden()

    def check_sizes(label):
        page.locator('#clock-photo').evaluate('img => img.decode()')
        for width, height in [
            (320, 568), (390, 844), (768, 1024), (480, 320), (844, 390),
            (875, 811), (1024, 768), (1440, 900), (1920, 1080),
        ]:
            page.set_viewport_size(dict(width=width, height=height))
            page.evaluate('document.fonts.ready')
            expect(page.locator('.digits')).to_be_in_viewport(ratio=0.99)
            size = page.locator('#clock').evaluate('el => parseFloat(getComputedStyle(el).fontSize)')
            previous = min(width * 0.27, height * 0.26)
            if height < width and height <= 540:
                previous = min(width * 0.23, height * (0.22 if width <= 540 else 0.26))
            assert abs(size - 2 * previous) < 1, (width, height, size)
            digits = page.locator('.digits').bounding_box()
            assert digits['y'] + digits['height'] < page.locator('#clock-conditions').bounding_box()['y']
            assert page.locator('#clock-photo').evaluate('img => img.naturalWidth >= 1920')
            assert page.locator('html').evaluate(
                'el => el.scrollWidth <= innerWidth && el.scrollHeight <= innerHeight + 1'
            ), (label, width, height)
            for selector in ['.digits', '.date', '#clock-conditions', '#clock-refresh', '#clock-toggle', 'header nav']:
                box = page.locator(selector).bounding_box()
                assert box and box['x'] >= 0 and box['x'] + box['width'] <= width + 1, (selector, box)
                assert box['y'] >= 0 and box['y'] + box['height'] <= height + 1, (selector, box)
            if folder := os.getenv('CLOCK_CAPTURE'):
                page.screenshot(path=Path(folder) / f'{label}-{width}.png')

    check_sizes('day')
    check_clock_fonts(page)
    report.update(icon=[63], updateTime='2026-04-08T23:50:00+08:00')
    page.clock.set_fixed_time('2026-04-08T23:58:55+08:00')
    refresh.click()
    expect(weather).to_contain_text('有雨')
    expect(weather).to_contain_text('23:50 更新')
    expect(page.locator('#clock-photo')).to_have_attribute('src', 'assets/twilight-photo.jpg')
    expect(page.get_by_text('23:58', exact=True)).to_be_visible()
    check_sizes('night')
    report.clear()
    page.reload()
    expect(weather).to_contain_text('上次紀錄')
    expect(weather).to_contain_text('24°')
    page.keyboard.press('Escape')
    expect(launch).to_be_visible()
    if folder := os.getenv('CLOCK_CAPTURE'):
        page.screenshot(path=Path(folder) / 'board.png')
    page.get_by_role('button', name='切換純時鐘模式').click()
    expect(weather).to_be_hidden()
    page.get_by_role('button', name='返回資訊板').click()
    page.get_by_role('button', name='更多功能').click()
    page.get_by_role('button', name=re.compile('全頁天氣鐘')).click()
    expect(weather).to_be_visible()
    page.get_by_role('button', name='返回資訊板').click()
    page.goto(base + '#weather-clock')
    expect(weather).to_be_visible()
    assert not errors, errors
    ctx.close()
    print('Weather clock passed: full-page layout, day/night, updates, cache and navigation.')


def check_clock_fonts(page):
    def button(label):
        return page.get_by_role('button', name=label, exact=True)

    def assert_font(family):
        page.evaluate('document.fonts.ready')
        expect(page.locator('#clock')).to_have_css('font-family', re.compile(re.escape(family)))
        assert page.evaluate('family => [...document.fonts].some(f => f.family === family && f.status === "loaded")', family)

    quick = button('時鐘字體')
    quick.click()
    choices = page.get_by_role('group', name='時鐘字體')
    expect(choices.get_by_role('button')).to_have_count(6)
    expect(button('簡約')).to_have_attribute('aria-pressed', 'true')
    assert_font('Manrope')
    for label, family in [
        ('簡約', 'Manrope'), ('圓體', 'Nunito'), ('典雅', 'Bodoni Moda'),
        ('競速', 'Barlow Condensed'), ('電子鐘', 'DSEG7 Classic'), ('像素', 'VT323'),
    ]:
        button(label).click()
        expect(button(label)).to_have_attribute('aria-pressed', 'true')
        assert_font(family)
        for w, h in [(320, 568), (480, 320), (768, 1024), (1024, 768), (1440, 900)]:
            page.set_viewport_size(dict(width=w, height=h))
            expect(page.locator('.digits')).to_be_in_viewport(ratio=0.99)
            expect(choices).to_be_in_viewport(ratio=0.99)
            expect(button('套用')).to_be_in_viewport(ratio=0.99)
    page.keyboard.press('Escape')
    expect(quick).to_be_focused()
    assert_font('Manrope')
    quick.press('Enter')
    button('電子鐘').press('Space')
    button('套用').press('Enter')
    page.reload()
    assert_font('DSEG7 Classic')
    button('主題與字體').click()
    expect(button('電子鐘')).to_have_attribute('aria-pressed', 'true')
    button('圓體').click()
    button('取消').click()
    assert_font('DSEG7 Classic')
    button('主題與字體').click()
    button('簡約').click()
    button('套用').click()
    assert_font('Manrope')
    print('Clock fonts passed: six faces, keyboard preview, cancel, apply, reload and palette.')
