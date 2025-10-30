# language: pt
Funcionalidade: Pesquisar no YouTube e abrir o segundo vídeo
  Como usuário
  Quero pesquisar por um termo no YouTube
  Para abrir o segundo vídeo da lista de resultados

  Cenário: Pesquisar e abrir o segundo vídeo
    Dado que eu estou na página inicial do YouTube
    Quando eu pesquiso por "selenium tutorial"
    E eu clico no botão de pesquisar
    Então a lista de resultados deve ser exibida
    Quando eu clico no segundo vídeo dos resultados
    Então o player do YouTube deve ser exibido
