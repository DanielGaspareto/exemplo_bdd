from utils.browser import get_browser
from pages.youtube_page import YouTubePage

def before_all(context):
    context.headless = False

def before_scenario(context, scenario):
    context.driver = get_browser(headless=context.headless)
    context.youtube = YouTubePage(context.driver)

def after_scenario(context, scenario):
    if hasattr(context, "driver"):
        context.driver.quit()
