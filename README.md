# ODAs de Arquitetura de Software

Objetos Digitais de Aprendizagem (ODAs) da disciplina Arquitetura de Backend, do curso de Arquitetura de Software Distribuído do IEC/PUC Minas. Cada ODA dura 25 minutos, está dividida em quatro etapas e aponta para as seções correspondentes do [material oficial da disciplina](https://marco-mendes.github.io/arquitetura-software/).

Portal publicado: <https://aulas-marco.github.io/odas-arquitetura-software/>

## Para alunos

1. Concluir o [Módulo 0](https://aulas-marco.github.io/odas-arquitetura-software/modulo-0/), que prepara o ambiente e clona este repositório.
2. Atualizar o repositório com `git pull` no início de cada aula.
3. Abrir a ODA da aula pelo portal e executar os programas da pasta `codigo/` indicados no Laboratório.

## Estrutura

| Caminho | Conteúdo |
| --- | --- |
| `codigo/` | Programas Python executados nos Laboratórios. Os das ODAs 01, 02, 05, 06, 07 e 09 usam só a biblioteca padrão. Os das ODAs 03 e 04 declaram as bibliotecas em `requirements.txt`. As ODAs 11 e 12 usam o Moto, que simula as APIs da AWS dentro do Python sem conta na nuvem. As ODAs 08, 10 e 13 usam Docker, com saída emulada para quem não tem Docker, e a ODA 13 usa também kind e kubectl |
| `odas/<oda>/oda.yml` | Conteúdo de cada ODA, organizado em quatro abas de blocos |
| `odas/<oda>/figuras/` | Figuras de arquitetura em SVG, cada uma gerada por um roteiro Python com `scripts/figuras_svg.py`. O bloco `diagrama` aceita `svg: figuras/<nome>.svg` com `leitura` no lugar de `mermaid` |
| `catalogo/odas.yml` | Catálogo das ODAs, com módulo, tempo, fontes no material oficial e commit de referência do código |
| `docs/` | Página mestre, Módulo 0 e página de rastreabilidade, publicadas com MkDocs Material |
| `motor/` | Aplicação em JavaScript, sem dependências, que monta cada ODA a partir dos dados |
| `scripts/gerar_odas.py` | Valida cada `oda.yml` e gera `site/<oda>/index.html` |

## Trabalhar localmente

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    npm ci
    .venv/bin/mkdocs build --strict
    .venv/bin/python scripts/gerar_odas.py --destino site
    python3 scripts/servidor_estatico.py 8000 site

## Portões de qualidade

    .venv/bin/python -m unittest discover -s tests -v
    node --test "tests/js/*.test.mjs"
    npx playwright test

Os testes em Python conferem que cada trecho de código exibido numa ODA é idêntico ao arquivo do repositório, e que cada saída de terminal simulado é igual à saída real do programa.
