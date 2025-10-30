from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys
import time

class YouTubePage:
    URL = "https://www.youtube.com/?hl=pt-BR&gl=BR"

    SEARCH_INPUT_CANDIDATES = [
        (By.CSS_SELECTOR, "input[name='search_query']"),
        (By.CSS_SELECTOR, "input.yt-searchbox-input"),
        (By.CSS_SELECTOR, "input[role='combobox'][placeholder*='Pesquisar']"),
        (By.CSS_SELECTOR, "input#search"),  # legado
    ]

    SEARCH_BUTTON_CANDIDATES = [
        (By.CSS_SELECTOR, "button#search-icon-legacy"),
        (By.CSS_SELECTOR, "button[aria-label='Pesquisar']"),
        (By.CSS_SELECTOR, "button[aria-label='Search']"),
        (By.CSS_SELECTOR, "yt-icon-button[aria-label='Pesquisar'] button"),
        (By.CSS_SELECTOR, "yt-icon-button[aria-label='Search'] button"),
    ]

    VOICE_BUTTON_SELECTORS = [
        "button[aria-label*='voz']",
        "button[aria-label*='voice']",
        "yt-icon-button[aria-label*='voz'] button",
        "yt-icon-button[aria-label*='voice'] button",
    ]

    RESULT_VIDEO_RENDERER = (By.CSS_SELECTOR, "ytd-video-renderer")
    RESULT_VIDEO_LINK = (By.CSS_SELECTOR, "a#video-title")

    CONSENT_SELECTORS = [
        "form[action*='consent'] button[aria-label*='Aceitar']",
        "form[action*='consent'] button[aria-label*='Accept']",
        "form[action*='consent'] button[aria-label*='OK']",
        "tp-yt-paper-dialog button[aria-label*='Aceitar']",
        "tp-yt-paper-dialog button[aria-label*='Accept']",
        "tp-yt-paper-dialog button[aria-label*='Concordo']",
    ]
    OVERLAY_SELECTORS = [
        "ytd-consent-bump-v2-lightbox",
        "tp-yt-paper-dialog",
        "#dialog",
    ]

    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(self.URL)
        self._accept_consent_if_present()
        self._ensure_desktop_width()

    def _ensure_desktop_width(self):
        try:
            self.driver.set_window_size(1366, 900)
        except Exception:
            pass

    def _accept_consent_if_present(self):
        end_time = time.time() + 8
        while time.time() < end_time:
            dismissed = False
            for css in self.CONSENT_SELECTORS:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, css)
                    for btn in buttons:
                        if btn.is_displayed() and btn.is_enabled():
                            btn.click()
                            time.sleep(0.3)
                            dismissed = True
                            break
                    if dismissed:
                        break
                except Exception:
                    continue
            if dismissed:
                return
            try:
                self.driver.switch_to.active_element.send_keys(Keys.ESCAPE)
            except Exception:
                pass
            time.sleep(0.3)

    def _wait_overlay_gone(self, timeout=6):
        end_time = time.time() + timeout
        while time.time() < end_time:
            blocking = False
            for css in self.OVERLAY_SELECTORS:
                try:
                    elems = self.driver.find_elements(By.CSS_SELECTOR, css)
                    if any(e.is_displayed() for e in elems):
                        blocking = True
                        break
                except Exception:
                    continue
            if not blocking:
                return
            time.sleep(0.2)

    def _find_visible(self, candidates, timeout=8, filter_fn=None):
        end = time.time() + timeout
        last_exc = None
        while time.time() < end:
            for by, sel in candidates:
                try:
                    elems = self.driver.find_elements(by, sel)
                    for e in elems:
                        if e.is_displayed():
                            if filter_fn and not filter_fn(e):
                                continue
                            return e
                except Exception as exc:
                    last_exc = exc
            time.sleep(0.2)
        if last_exc:
            raise last_exc
        raise TimeoutException("Nenhum elemento visível encontrado para os seletores fornecidos.")

    def _is_voice_button(self, elem):
        try:
            label = (elem.get_attribute("aria-label") or "").lower()
            if "voz" in label or "voice" in label:
                return True
        except Exception:
            pass
        try:
            for css in self.VOICE_BUTTON_SELECTORS:
                try:
                    parent = elem
                    for _ in range(3):
                        if parent is None:
                            break
                        matches = parent.find_elements(By.CSS_SELECTOR, css)
                        if any(m == elem or m.is_displayed() for m in matches):
                            return True
                        parent = parent.find_element(By.XPATH, "..")
                except Exception:
                    continue
        except Exception:
            pass
        return False

    def type_search_query(self, query: str):
        self._wait_overlay_gone()
        search_input = self._find_visible(self.SEARCH_INPUT_CANDIDATES, timeout=12)

        try:
            self.driver.execute_script("arguments[0].focus();", search_input)
        except Exception:
            pass

        try:
            search_input.clear()
        except Exception:
            try:
                search_input.click()
            except Exception:
                pass

        search_input.send_keys(query)

    def submit_search(self):
        self._wait_overlay_gone()
        try:
            def not_voice(e):
                return not self._is_voice_button(e)

            btn = self._find_visible(self.SEARCH_BUTTON_CANDIDATES, timeout=6, filter_fn=not_voice)
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
            except Exception:
                pass
            btn.click()
        except Exception:
            try:
                search_input = self._find_visible(self.SEARCH_INPUT_CANDIDATES, timeout=3)
                search_input.send_keys(Keys.ENTER)
            except Exception:
                try:
                    self.driver.switch_to.active_element.send_keys(Keys.ENTER)
                except Exception:
                    raise TimeoutException("Não foi possível submeter a pesquisa (botão de lupa/ENTER falhou).")

    def wait_for_results(self):
        self.wait.until(EC.presence_of_element_located(self.RESULT_VIDEO_RENDERER))
        time.sleep(0.5)

    def click_nth_result_video(self, n: int = 1):
        self.wait_for_results()
        results = self.driver.find_elements(*self.RESULT_VIDEO_RENDERER)

        visible_links = []
        for item in results:
            try:
                link = item.find_element(*self.RESULT_VIDEO_LINK)
                if item.is_displayed() and link.is_displayed():
                    visible_links.append(link)
            except Exception:
                continue

        if len(visible_links) < n or n <= 0:
            raise AssertionError(f"Menos de {n} resultados de vídeo visíveis. Encontrados: {len(visible_links)}")

        target = visible_links[n - 1]
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target)
        except Exception:
            pass
        target.click()
