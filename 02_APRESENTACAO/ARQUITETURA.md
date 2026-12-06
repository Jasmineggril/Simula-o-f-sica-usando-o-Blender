# Arquitetura do site

## 1. Visão geral

O site é uma apresentação de slides em página única (*single-page presentation*). Cada slide é uma seção HTML; o JavaScript deixa visível apenas a seção ativa. Não há React, bibliotecas de interface, bundler ou dependências de runtime.

A estrutura tem três camadas:

1. **Conteúdo e semântica — `index.html`:** define os slides, os textos, os links, os controles e os pontos de inserção de mídia.
2. **Apresentação visual — `css/style.css`:** define aparência, dimensões, hierarquia visual e adaptação a telas menores.
3. **Comportamento — `js/main.js`:** controla qual slide está ativo e mantém navegação, progresso e URL sincronizados.

A regra central é: **conteúdo pode mudar sem reescrever o comportamento; aparência pode mudar sem duplicar conteúdo; comportamento não deve depender do texto visível.**

## 2. Estrutura atual do documento

### Cabeçalho (`.topbar`)

- `.brand`: marca no canto esquerdo, com símbolo do Blender e identificação da apresentação.
- `.page-nav`: navegação principal.
- Os botões do menu são gerados por `js/main.js` a partir do vetor `labels` (um rótulo por slide); cada botão recebe `data-go` com o índice do slide, começando em zero.
- `.topbar-meta`: pequeno indicador de estado visual.

### Área dos slides (`.presentation`)

Cada página é um elemento `section.slide`. O JavaScript coleta todos os elementos com essa classe.

| Slide | ID | Finalidade |
|---|---|---|
| Capa | `slide-1` | Abertura, disciplina, turma, integrantes e professor. |
| O que é? | `slide-2` | Apresentação do Blender e GIF do boliche. |
| Diferenciais | `slide-3` | Características do Blender. |
| Animações | `slide-4` | Filmes produzidos com Blender. |
| Física | `slide-5` | Recursos físicos nativos e automação com Python. |
| Gravidade | `slide-6` | Gravidade e corpos rígidos. |
| Fluidos | `slide-7` | Fluidos, tecido e campos de força. |
| Leis de Newton | `slide-8` | Três leis com exemplos. |
| Queda livre | `slide-9` | Modelo ideal de queda livre. |
| Lançamento | `slide-10` | Lançamento oblíquo. |
| Colisões | `slide-11` | Momento linear, impulso e restituição. |
| Energia | `slide-12` | Energia e dissipação. |
| Métodos | `slide-13` | Integração numérica (Euler). |
| Código | `slide-14` | As implementações e os links para o código. |
| Resultados | `slide-15` | Gráfico e tabela da simulação numérica. |
| Validação | `slide-16` | O que uma simulação prova e não prova. |
| Parque | `slide-17` | Movimento circular no carrossel. |
| Fontes | `slide-18` | Referências (1/2). |
| Fontes 2 | `slide-19` | Referências (2/2) e repositório. |

As páginas `simulador.html` e `parque.html` são independentes e usam `js/simulador.js` e `js/parque.js`.

O slide inicial não tem o atributo `hidden`. Os demais começam com `hidden`. Durante a execução, `main.js` alterna esse atributo e a classe `.is-active`.

### Controles inferiores (`.controls`)

- `.progress-track` e `.progress-value`: barra de progresso.
- `.current-page`: número da página atual.
- `#previous` e `#next`: botões anterior/próximo.
- `.keyboard-hint`: dica visual dos atalhos.

## 3. JavaScript: funcionamento da navegação

O arquivo `js/main.js` é executado dentro de uma função autoexecutável. Ele:

1. Localiza todos os slides e controles no DOM.
2. Mantém o índice ativo em `activeIndex`, começando em zero.
3. Usa `showSlide(index)` para limitar o índice ao intervalo válido.
4. Mostra o slide ativo e oculta os demais com a propriedade `hidden`.
5. Atualiza `.is-active`, `aria-current`, o contador, a barra de progresso e o estado `disabled` dos botões.
6. Atualiza o fragmento da URL para `#slide-N`.
7. Lê o fragmento inicial para abrir um slide específico quando a página é carregada.

Atalhos implementados:

| Tecla | Ação |
|---|---|
| Seta direita, PageDown ou espaço | Avançar |
| Seta esquerda ou PageUp | Voltar |
| Home | Ir ao primeiro slide |
| End | Ir ao último slide |

A quantidade de slides é obtida dinamicamente por `slides.length`. Porém, os botões do menu superior, a numeração escrita no HTML, a largura inicial da barra de progresso e os textos de rodapé não são gerados automaticamente: devem ser atualizados manualmente se a quantidade de slides mudar.

## 4. CSS: identidade visual e layout

### Variáveis de tema

As variáveis no início de `css/style.css` são a fonte principal das cores:

| Variável | Valor atual | Uso |
|---|---|---|
| `--canvas` | `#0d1117` | Fundo externo da página. |
| `--surface` | `#161b22` | Fundo dos slides e controles. |
| `--surface-raised` | `#1c2128` | Superfície elevada/reservada. |
| `--border` | `#30363d` | Bordas e divisórias. |
| `--muted` | `#8b949e` | Texto secundário. |
| `--text` | `#e6edf3` | Texto principal. |
| `--blue` | `#58a6ff` | Destaques e navegação ativa. |
| `--green` | `#3fb950` | Indicador de estado. |

A tipografia principal é Inter; a tipografia monoespaçada é DM Mono. Ambas são carregadas pelo Google Fonts, com fontes alternativas locais definidas.

### Dimensões e responsividade

- O cabeçalho tem altura de 68 px no desktop.
- A área de apresentação ocupa a altura restante entre cabeçalho e controles.
- O contêiner externo dos slides define o espaçamento das margens; o próprio slide ocupa toda a área interna.
- Em telas de até 700 px, o cabeçalho e a área de controles mudam de altura, a navegação passa para a parte inferior e os espaçamentos são reduzidos.
- Há uma regra para respeitar a preferência do sistema por movimento reduzido.

Ao alterar margens, alturas ou breakpoints, confira se a soma das alturas continua cabendo na viewport e se o conteúdo não fica cortado.

## 5. Convenções para o conteúdo dos slides

### Editar texto sem alterar a estrutura

Para preencher o slide de conteúdo, mantenha o elemento externo:

```html
<section class="slide slide-content" id="slide-2" aria-label="Conteúdo" hidden>
  <!-- O conteúdo acadêmico pode ser desenvolvido aqui. -->
</section>
```

O comentário acima é apenas ilustrativo: preserve o `section`, as classes, o ID e o atributo `hidden`. O conteúdo interno pode receber títulos, parágrafos, listas, tabelas, imagens, vídeos e blocos explicativos, desde que mantenha hierarquia semântica e caiba no slide.

### Classes existentes que podem ser reutilizadas

- `.section-heading`: faixa de identificação no topo de slides internos.
- `.section-index`: índice do slide.
- `.section-kicker`: rótulo auxiliar.
- `.slide-footer`: rodapé interno do slide.
- `.references-body`: coluna principal da página de referências.
- `.reference-entry`: item bibliográfico.
- `.reference-number`, `.reference-author`, `.reference-note`: partes de uma referência.

Não atribua essas classes a elementos com outra função apenas para obter uma aparência semelhante. Se um padrão novo for necessário, ele deve ser documentado e estilizado deliberadamente.

### Referências

A página final usa uma lista de artigos `.reference-entry`. Para cada fonte, registrar autor ou instituição, título, URL e, quando útil, nota explicativa. Conferir se a fonte realmente sustenta o conteúdo citado. Não inventar autoria, data, edição ou endereço.

### Mídia

Os diretórios `assets/images/` e `assets/videos/` são reservados para arquivos locais. Prefira caminhos relativos, por exemplo:

- `assets/images/nome-da-imagem.png`
- `assets/videos/nome-da-simulacao.mp4`

Imagens devem ter texto alternativo significativo quando informativas; imagens puramente decorativas devem usar `alt=""`. Vídeos usados como demonstração devem ter controles e não iniciar áudio automaticamente.

## 6. Acessibilidade e qualidade

- Manter `lang="pt-BR"`, estrutura semântica e rótulos acessíveis.
- Manter `aria-label` nos controles sem texto visível.
- Não remover `aria-current` da navegação ativa.
- Não remover o estado `disabled` dos botões nos limites da apresentação.
- Manter contraste legível e foco de teclado perceptível.
- Evitar texto excessivo em um único slide; dividir conteúdo quando a leitura ficar densa.
- Conferir o site em desktop e em viewport estreita após mudanças estruturais.

## 7. Fluxo recomendado de trabalho

1. Definir o assunto e a ordem lógica dos slides.
2. Produzir e verificar o conteúdo acadêmico.
3. Inserir o conteúdo nos pontos existentes do HTML.
4. Só então ajustar a estrutura ou criar componentes visuais quando o conteúdo exigir.
5. Conferir navegação, legibilidade, referências, links e responsividade.

## 8. Limitações conhecidas

- Não há sistema automático de geração de slides a partir de dados.
- A numeração dos slides (“NN / 18”) fica no HTML e os rótulos do menu ficam no vetor `labels` de `js/main.js`; ao adicionar um slide, atualize os dois.
- Fontes e símbolo do Blender dependem de recursos externos.
- Não há armazenamento de progresso nem modo de edição no navegador.
- A apresentação depende de JavaScript para alternar os slides.
