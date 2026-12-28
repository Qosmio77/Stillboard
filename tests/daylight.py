"""Solar mode checks for the desktop/mobile smoke runner, with no live API dependencies."""
import re
from playwright.sync_api import expect


def solar_page(browser, base, zone, instant, *, observatory=False):
    context = browser.new_context(timezone_id=zone, locale='zh-HK', service_workers='block')
    errors = []

    def respond(route):
        url = route.request.url
        if url.startswith(base):
            route.continue_()
        elif observatory and 'dataType=SRS' in url and 'day=18&' in url:
            # Use deliberately distinct times and fail the station report independently.
            route.fulfill(json={'data': [['2026-12-18', '06:41', '12:04', '17:47']]})
        else:
            route.abort()

    context.route('**/*', respond)
    page = context.new_page()
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.clock.set_fixed_time(instant)
    page.goto(base)
    return page, errors


def expect_night(page, active):
    button = page.get_by_role('button', name='夜間模式')
    expect(button).to_have_attribute('aria-pressed', str(active).lower())
    body = expect(page.locator('body'))
    if active:
        body.to_have_class(re.compile(r'\bnight\b'))
    else:
        body.not_to_have_class(re.compile(r'\bnight\b'))


def check_hong_kong(browser, base):
    page, errors = solar_page(browser, base, 'Asia/Hong_Kong', '2026-12-18T06:40:59+08:00', observatory=True)
    button = page.get_by_role('button', name='夜間模式')
    expect(button).to_have_attribute('title', re.compile('日出 06:41.*日落 17:47'))
    expect_night(page, True)
    page.clock.set_fixed_time('2026-12-18T06:41:00+08:00')
    expect_night(page, False)
    page.clock.set_fixed_time('2026-12-18T17:46:59+08:00')
    expect(page.get_by_text('17:46', exact=True)).to_be_visible()
    expect_night(page, False)
    page.clock.set_fixed_time('2026-12-18T17:47:00+08:00')
    expect_night(page, True)
    button.click()
    expect_night(page, False)
    button.click()
    expect_night(page, True)
    button.click()
    expect_night(page, False)
    # Skip both the sunrise and sunset while asleep. A one-off override has already expired.
    page.clock.set_fixed_time('2026-12-19T17:45:00+08:00')
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect(button).not_to_have_attribute('title', re.compile('恢復自動切換'))
    expect_night(page, True)
    # Resume after midnight with no new weather data. Never reuse yesterday's official times.
    page.clock.set_fixed_time('2026-12-20T00:01:00+08:00')
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect(button).to_have_attribute('title', re.compile('香港今日.*估算'))
    expect_night(page, True)
    page.clock.set_fixed_time('2026-12-20T12:00:00+08:00')
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect_night(page, False)
    assert not errors, errors
    page.context.close()


def check_local_and_clock(browser, base):
    # The device is in British Summer Time, while the primary clock reads 01:00 tomorrow in HK.
    page, errors = solar_page(browser, base, 'Europe/London', '2026-06-21T17:00:00Z')
    expect_night(page, False)
    # The photo follows the visible Hong Kong clock even when the interface follows London.
    expect(page.locator('#clock-photo')).to_have_attribute('src', 'assets/twilight-photo.jpg')
    settings = page.get_by_role('button', name='設定', exact=True)
    mode = page.get_by_role('combobox', name='日夜模式')
    save = page.get_by_role('button', name='儲存設定')
    settings.click()
    expect(mode).to_have_value('local')
    expect(page.get_by_text(re.compile('倫敦今日.*日落 21:.*估算'))).to_be_visible()
    mode.select_option('auto')
    expect(page.get_by_text(re.compile('香港今日.*日落 19:'))).to_be_visible()
    save.click()
    expect_night(page, True)
    page.reload()
    expect_night(page, True)
    settings.click()
    page.get_by_role('combobox', name='時鐘地區').select_option('ny')
    expect(page.get_by_text(re.compile('紐約今日.*日落 20:'))).to_be_visible()
    save.click()
    expect_night(page, False)
    expect(page.locator('#clock-photo')).to_have_attribute('src', 'assets/midday-photo.jpg')
    settings.click()
    mode.select_option('night')
    save.click()
    page.reload()
    expect_night(page, True)
    expect(page.locator('#clock-photo')).to_have_attribute('src', 'assets/midday-photo.jpg')
    settings.click()
    mode.select_option('fixed')
    save.click()
    expect_night(page, False)
    page.clock.set_fixed_time('2026-06-22T03:00:00Z')  # 23:00 in New York
    expect_night(page, True)
    settings.click()
    mode.select_option('light')
    save.click()
    expect_night(page, False)
    assert not errors, errors
    page.context.close()


def check_late_sunset(browser, base):
    # Around midsummer the previous solar day's sunset is just after local midnight.
    page, errors = solar_page(browser, base, 'Atlantic/Reykjavik', '2026-06-21T00:01:00Z')
    expect_night(page, False)
    page.clock.set_fixed_time('2026-06-21T00:15:00Z')
    expect_night(page, True)
    assert not errors, errors
    page.context.close()


def check_daylight(browser, base):
    check_hong_kong(browser, base)
    check_local_and_clock(browser, base)
    check_late_sunset(browser, base)
    print('Solar mode passed: sunrise, sunset, resume, local time, clock region, offline estimates and manual settings.')
