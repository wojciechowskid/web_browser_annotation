import os
import asyncio
from playwright.async_api import async_playwright, Page

from ..db import async_session
from ..repositories.tasks import TaskRepository
from ..services import screenshots as screenshot_service
from ..settings import settings


async def _handle_cookies(page: Page):
    button_names = ["Accept", "Accept all", "Agree", "Allow all", "I agree", "OK"]
    for name in button_names:
        try:
            btn = page.get_by_role("button", name=name, exact=False)
            if await btn.is_visible(timeout=500):
                await btn.click()
                await asyncio.sleep(1)
                return
        except Exception:
            continue

    for selector in [
        "[id*='cookie'] button",
        "[class*='cookie'] button",
        "[id*='consent'] button",
        "[class*='consent'] button",
    ]:
        try:
            btn = page.locator(selector).first
            if await btn.is_visible(timeout=500):
                await btn.click()
                await asyncio.sleep(1)
                return
        except Exception:
            continue


async def _wait_for_content(page: Page):
    try:
        await page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    await asyncio.sleep(2)


async def _trigger_lazy_loading(page: Page):
    scroll_height = await page.evaluate("document.body.scrollHeight")
    position = 0
    while position < scroll_height:
        position += settings.viewport_height
        await page.evaluate(f"window.scrollTo(0, {position})")
        await asyncio.sleep(0.5)

    await page.evaluate("window.scrollTo(0, 0)")
    await asyncio.sleep(1)


async def take_screenshot(url: str, filename: str) -> int:
    """Take a full-page screenshot. Returns the screenshot height."""
    os.makedirs(settings.screenshots_dir, exist_ok=True)
    filepath = os.path.join(settings.screenshots_dir, filename)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={"width": settings.viewport_width, "height": settings.viewport_height})
        page = await context.new_page()

        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await _wait_for_content(page)
        await _handle_cookies(page)
        await _wait_for_content(page)
        await _trigger_lazy_loading(page)

        dimensions = await page.evaluate("() => ({height: document.body.scrollHeight})")
        await page.screenshot(path=filepath, full_page=True)
        await browser.close()

    return dimensions["height"]


async def do_screenshot(task_id: str, url: str):
    filename = f"{task_id}.png"

    async with async_session() as session:
        repo = TaskRepository(session)
        try:
            height = await take_screenshot(url, filename)
            await screenshot_service.finish_screenshot(repo, task_id, filename, height)
        except Exception:
            await screenshot_service.fail_screenshot(repo, task_id)
