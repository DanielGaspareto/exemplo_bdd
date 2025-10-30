from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@given("que eu estou na página inicial do YouTube")
def step_impl_open(context):
    context.youtube.open()

@when('eu pesquiso por "{termo}"')
def step_impl_search_term(context, termo):
    context.youtube.type_search_query(termo)

@when("eu clico no botão de pesquisar")
def step_impl_click_search_button(context):
    context.youtube.submit_search()

@then("a lista de resultados deve ser exibida")
def step_impl_results_displayed(context):
    context.youtube.wait_for_results()

@when("eu clico no segundo vídeo dos resultados")
def step_impl_click_second_result(context):
    context.youtube.click_nth_result_video(n=2)

@then("o player do YouTube deve ser exibido")
def step_impl_player_displayed(context):
    wait = WebDriverWait(context.driver, 25)
    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "ytd-player, video.html5-main-video")))
    except Exception:
        current = context.driver.current_url
        assert "watch" in current or "shorts" in current, f"Player não encontrado e URL inesperada: {current}"
