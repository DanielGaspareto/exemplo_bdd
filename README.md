# Testes BDD com Python + Selenium + Behave: Pesquisa no YouTube e clique no 2º vídeo

Este projeto demonstra um cenário de automação de testes de UI usando Python, Selenium WebDriver e Behave (BDD).
O fluxo testado é:
1. Abrir a página inicial do YouTube
2. Realizar uma pesquisa por um termo
3. Clicar no botão de pesquisar (lupa) — evitando o botão de “pesquisa por voz”
4. Aguardar a página de resultados
5. Clicar no segundo vídeo listado
6. Validar que o player do YouTube foi exibido

Observação: O YouTube altera o layout com frequência e testa variações por região/usuário. Os seletores incluídos contemplam tanto o layout “antigo” quanto variações recentes (sem `id="search"` e com `name="search_query"`). Há fallbacks para envio da busca por Enter e tolerância a overlays de consentimento.

## Estrutura do projeto
project-root/
├─ features/
│ ├─ youtube.feature
│ ├─ steps/
│ │ └─ youtube_steps.py
│ └─ environment.py
├─ pages/
│ └─ youtube_page.py
├─ utils/
│ └─ browser.py
├─ behave.ini
├─ requirements.txt
└─ README.md


- features: arquivos Gherkin (.feature) e steps do Behave.
- pages: Page Object com seletores e ações da UI (YouTube).
- utils: utilitários (ex.: inicialização do navegador).
- behave.ini: configurações do Behave.
- requirements.txt: dependências do projeto.

## Tecnologias e versões recomendadas

- Python: 3.9+ (testado com 3.10/3.11)
- Selenium: 4.24.x
- Behave: 1.2.6
- webdriver-manager: 4.0.x
- Navegador: Google Chrome (versão estável mais recente)
- ChromeDriver: gerenciado automaticamente pelo webdriver-manager

Caso use Firefox:
- Você pode adaptar `utils/browser.py` para `GeckoDriverManager` e `webdriver.Firefox`.

## Instalação

1) Clone o repositório (ou crie a estrutura acima).

2) Crie um ambiente virtual (opcional, recomendado):
- Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1

- macOS/Linux:
python3 -m venv venv
source venv/bin/activate


3) Instale as dependências:
pip install -r requirements.txt


## Configuração do Behave

Arquivo `behave.ini` (opcional, já incluso):

[behave]
show_skipped=false
stderr_capture=false
stdout_capture=false
log_capture=false


Você pode executar o Behave com diferentes formatadores, por exemplo: `-f pretty`.

## Como executar

Na raiz do projeto (onde está a pasta `features`):

- Windows:
.\venv\Scripts\activate
behave -f pretty


- macOS/Linux:
source venv/bin/activate
behave -f pretty


Para rodar em modo headless (sem abrir janela do navegador):
- PowerShell:
$env:HEADLESS="true"; behave -f pretty

- CMD:
set HEADLESS=true && behave -f pretty

- macOS/Linux:
HEADLESS=true behave -f pretty


## Detalhes do cenário

Arquivo `features/youtube.feature`:
- Usa `# language: pt` para permitir palavras‑chave em português (Cenário, Dado, Quando, Então).
- Primeiro valida a navegação à home, realiza a pesquisa, aguarda resultados e clica no segundo vídeo.

Arquivo `features/steps/youtube_steps.py`:
- Implementa os steps chamando métodos do Page Object.

Arquivo `pages/youtube_page.py`:
- Implementa o Page Object do YouTube.
- Lida com variações do campo de busca:
- `input[name='search_query']` (novo)
- `input.yt-searchbox-input` (novo)
- `input#search` (legado)
- Botão de pesquisar:
- Tenta encontrar o botão da lupa por `id`/`aria-label`
- Evita clicar no botão de “pesquisa por voz” (filtrando por `aria-label`)
- Fallback: envia Enter no input
- Lida com overlays de consentimento e diálogos comuns.
- Garante largura de janela suficiente para layout desktop.

Arquivo `utils/browser.py`:
- Configura o Chrome com `webdriver-manager` (baixa/atualiza o driver automaticamente).
- Opção `HEADLESS=true` habilita execução sem interface gráfica em CI.
- Define `--window-size=1366,900` para evitar layout compacto.

## Extensões/Customizações

- Rodar em Firefox:
- Substituir Chrome por Firefox no `utils/browser.py` e usar `GeckoDriverManager`.
- Aumentar resiliente a consentimento:
- Adicionar seletores/estratégias específicas do seu banner regional.
- Relatórios:
- Use `behave -f json -o report.json` ou integradores (Allure Behave, por ex., exigirá dependências extras).
