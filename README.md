# PDF Split

Ferramenta em Python para processar PDFs e HTMLs em lote. Lê arquivos da pasta
`originais/`, divide PDFs grandes em partes menores na pasta `convertidos/`
e, opcionalmente, gera Markdown com Docling — a partir de PDFs ou de HTMLs.

---

## Índice

- [Modos de Uso](#modos-de-uso)
- [Estrutura de Pastas](#estrutura-de-pastas)
- [Requisitos](#requisitos)
- [Preparar Ambiente](#preparar-ambiente)
- [Instalar Dependências](#instalar-dependências)
- [Uso Rápido](#uso-rápido)
- [Opções da CLI](#opções-da-cli)
- [Saída](#saída)
- [Docling, Cache e GPU](#docling-cache-e-gpu)
- [Variáveis de Ambiente](#variáveis-de-ambiente)
- [Observações](#observações)

---

## Modos de Uso

Usa `originais/` como entrada e `convertidos/` como saída.

| Modo | Como executar | Entrada | Saída | O que faz |
| --- | --- | --- | --- | --- |
| Padrão | sem flags de Docling | `originais/*.pdf` | `convertidos/*_N.pdf` | Divide PDFs grandes ou copia PDFs pequenos respeitando o limite configurado |
| `--docling` | `split_pdfs.py --docling` | `originais/*.pdf` | `convertidos/*_N.pdf` e `convertidos/*_N.md` | Divide os PDFs e gera Markdown para cada parte |
| `--docling-only` | `split_pdfs.py --docling-only` | `originais/*.pdf` | `convertidos/*.md` | Gera apenas Markdown dos PDFs originais, sem dividir |
| `--docling-converted` | `split_pdfs.py --docling-converted` | `convertidos/*.pdf` | `convertidos/*.md` | Gera apenas Markdown dos PDFs que já estão em `convertidos/` |
| `--docling-html` | `split_pdfs.py --docling-html` | `originais/*.html` | `convertidos/*.md` | Gera Markdown dos HTMLs em `originais/` usando Docling |
| `--html-to-pdf` | `split_pdfs.py --html-to-pdf` | `originais/*.html` | `convertidos/*.pdf` | Converte os HTMLs em `originais/` para PDF |
| `--merge-converted` | `split_pdfs.py --merge-converted` | `convertidos/*.md` | `convertidos/merged.md` | Combina os `.md` existentes em `convertidos/` em um único arquivo |

**Regras:**

- Os modos `--docling`, `--docling-only`, `--docling-converted`, `--docling-html`, `--html-to-pdf` e `--merge-converted` são mutuamente exclusivos.
- Se nenhum modo Docling for informado, o projeto executa no modo padrão.
- A busca por arquivos não é recursiva; somente arquivos diretamente dentro de `originais/` ou `convertidos/` são considerados.

**Quando usar `--merge`:**

Use `--merge` junto com qualquer modo Docling quando quiser um único arquivo
`merged.md` no lugar de vários `.md` separados. Os arquivos individuais são
removidos após a combinação.

```
--merge-converted        →  convertidos/*.md  →  convertidos/merged.md
--docling-html --merge   →  originais/*.html  →  convertidos/merged.md
--docling-only --merge   →  originais/*.pdf   →  convertidos/merged.md
--docling --merge        →  originais/*.pdf   →  convertidos/*.pdf + merged.md
```

**Quando usar cada modo:**

- **Padrão** — quando só é necessário quebrar PDFs grandes em partes menores.
- **`--docling`** — quando são necessários os PDFs divididos e também o Markdown de cada parte.
- **`--docling-only`** — quando o objetivo é extrair Markdown dos PDFs originais sem gerar novos PDFs.
- **`--docling-converted`** — quando os PDFs já estão prontos em `convertidos/` e só falta rodar o Docling.
- **`--docling-html`** — quando a entrada são arquivos `.html` em `originais/` e o objetivo é gerar Markdown de cada um.
- **`--html-to-pdf`** — quando a entrada são arquivos `.html` em `originais/` e o objetivo é gerar um PDF de cada um.
- **`--merge-converted`** — quando os `.md` já estão prontos em `convertidos/` e o objetivo é combiná-los em um único `merged.md`.

---

## Estrutura de Pastas

```
pdf-split-docling/
├── originais/              # PDFs e HTMLs de entrada
├── convertidos/            # PDFs divididos e arquivos .md gerados
├── split_pdfs.py           # Ponto de entrada da CLI
├── pdf_split/              # Pacote da aplicação
├── executar.bat            # Atalho para Windows (usa .venv)
├── executar.sh             # Atalho para Linux (usa .venv)
├── .vendor/                # Dependências Python locais opcionais
├── .hf_cache/              # Cache local do Hugging Face (Docling)
└── .docling_models/        # Modelos baixados localmente pelo Docling
```

---

## Requisitos

- Python `3.12`
- `pypdf` — divide PDFs
- `docling` — gera Markdown *(opcional)*
- `weasyprint` ou `xhtml2pdf` — converte HTML em PDF *(opcional, necessário para `--html-to-pdf`)*
- PyTorch com CUDA — acelera o Docling em GPU NVIDIA *(opcional)*

---

## Preparar Ambiente

A pasta `.venv` não faz parte do repositório e precisa ser criada antes do
primeiro uso.

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

**Linux:**

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
```

> Se aparecer `zsh: arquivo ou diretório inexistente: ./.venv/bin/python`,
> a `.venv` ainda não foi criada. Execute o comando acima primeiro.

---

## Instalar Dependências

**Apenas divisão de PDFs:**

```powershell
# Windows
.\.venv\Scripts\python.exe -m pip install pypdf
```

```bash
# Linux
./.venv/bin/python -m pip install pypdf
```

**Divisão + Docling (com GPU no Windows):**

```powershell
.\.venv\Scripts\python.exe -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
.\.venv\Scripts\python.exe -m pip install pypdf docling
```

**Divisão + Docling (Linux / sem GPU):**

```bash
./.venv/bin/python -m pip install pypdf docling
```

> No Linux, instale uma build do PyTorch compatível com sua máquina se quiser
> usar GPU.

**Conversão HTML → PDF (`--html-to-pdf`):**

```powershell
# Windows
.\.venv\Scripts\python.exe -m pip install weasyprint
```

```bash
# Linux
./.venv/bin/python -m pip install weasyprint
```

Como alternativa ao `weasyprint`, instale `xhtml2pdf`. O projeto tenta usar
`weasyprint` primeiro e faz fallback para `xhtml2pdf` se ele não estiver
disponível.

---

## Uso Rápido

Coloque os PDFs ou HTMLs em `originais/` antes de rodar.

**Dividir com o limite padrão de 50 MB:**

```powershell
.\executar.bat
```

```bash
chmod +x ./executar.sh
./executar.sh
```

**Dividir com limite customizado:**

```powershell
.\executar.bat --limit=100MB
```

```bash
./executar.sh --limit=1GB
```

**Dividir e gerar Markdown:**

```powershell
.\executar.bat --docling
```

```bash
./executar.sh --docling
```

**Gerar Markdown dos PDFs em `originais/`:**

```powershell
.\executar.bat --docling-only
```

```bash
./executar.sh --docling-only
```

**Gerar Markdown dos PDFs já em `convertidos/`:**

```powershell
.\executar.bat --docling-converted
```

```bash
./executar.sh --docling-converted
```

**Gerar Markdown dos HTMLs em `originais/`:**

```powershell
.\executar.bat --docling-html
```

```bash
./executar.sh --docling-html
```

**Converter HTMLs em `originais/` para PDF:**

```powershell
.\executar.bat --html-to-pdf
```

```bash
./executar.sh --html-to-pdf
```

**Combinar os `.md` já existentes em `convertidos/` em um único arquivo:**

```powershell
.\executar.bat --merge-converted
```

```bash
./executar.sh --merge-converted
```

**Gerar um único Markdown de todos os HTMLs em `originais/`:**

```powershell
.\executar.bat --docling-html --merge
```

```bash
./executar.sh --docling-html --merge
```

**Gerar um único Markdown de todos os PDFs em `originais/`:**

```powershell
.\executar.bat --docling-only --merge
```

```bash
./executar.sh --docling-only --merge
```

**Chamar o script diretamente:**

```powershell
.\.venv\Scripts\python.exe .\split_pdfs.py --help
```

```bash
./.venv/bin/python ./split_pdfs.py --help
```

---

## Opções da CLI

| Opção | Descrição |
| --- | --- |
| `--limit=50MB` | Limite máximo por parte. Aceita `MB` ou `GB`, incluindo decimais como `1.5GB`. |
| `--docling` | Divide os PDFs e gera Markdown para cada parte. |
| `--docling-only` | Gera Markdown dos PDFs em `originais/`, sem dividir. |
| `--docling-converted` | Gera Markdown dos PDFs em `convertidos/`, sem ler `originais/`. |
| `--docling-html` | Gera Markdown dos HTMLs em `originais/`, sem processar PDFs. Não usa OCR nem GPU. |
| `--html-to-pdf` | Converte os HTMLs em `originais/` para PDF em `convertidos/`. Requer `weasyprint` ou `xhtml2pdf`. |
| `--merge-converted` | Combina os `.md` existentes em `convertidos/` em `merged.md` e remove os individuais. Não requer Docling. |
| `--merge` | Combina todos os `.md` gerados em um único `merged.md` e remove os individuais. Funciona com qualquer modo Docling. |
| `--docling-device auto` | Dispositivo do Docling para PDFs: `auto`, `cpu`, `cuda`, `cuda:N`, `mps`, `xpu`. Ignorado com `--docling-html`. |
| `--docling-ocr` | Mantém OCR ligado *(padrão)*. Ignorado com `--docling-html`. |
| `--no-docling-ocr` | Desliga OCR e prioriza o texto embutido do PDF. Ignorado com `--docling-html`. |

**Exemplos combinados:**

```powershell
.\executar.bat --docling --limit=50MB
.\executar.bat --docling-converted --docling-device cpu
.\executar.bat --docling-only --no-docling-ocr
.\executar.bat --docling-only --merge
.\executar.bat --docling-html --merge
```

---

## Saída

Todos os arquivos gerados ficam em `convertidos/`.

**Exemplos de nomes gerados:**

- `processo_1.pdf`, `processo_2.pdf` — partes do PDF dividido
- `processo_1.md`, `processo_2.md` — Markdown de cada parte (com `--docling`)
- `processo.md` — Markdown do original (com `--docling-only`)
- `relatorio.md` — Markdown gerado a partir de `originais/relatorio.html` (com `--docling-html`)
- `relatorio.pdf` — PDF gerado a partir de `originais/relatorio.html` (com `--html-to-pdf`)
- `merged.md` — todos os `.md` combinados em um único arquivo (com `--merge`)

Se um arquivo com o mesmo nome já existir em `convertidos/`, ele será sobrescrito.

---

## Docling, Cache e GPU

Na primeira execução com Docling em modo PDF (`--docling`, `--docling-only`,
`--docling-converted`), o projeto baixa os modelos necessários para
`.docling_models/` e usa `.hf_cache/` como cache local do Hugging Face.

O modo `--docling-html` usa o pipeline de HTML do Docling, que não depende
desses modelos nem de GPU.

**Verificar se o PyTorch enxerga CUDA:**

```powershell
.\.venv\Scripts\python.exe -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'sem gpu')"
```

```bash
./.venv/bin/python -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'sem gpu')"
```

Se retornar `True` e o nome da GPU NVIDIA:

```powershell
.\executar.bat --docling --docling-device cuda
```

Se CUDA não estiver disponível, use `--docling-device cpu` ou deixe `auto`.

---

## Variáveis de Ambiente

| Variável | Descrição |
| --- | --- |
| `PDF_SPLIT_DOCLING_DEVICE` | Dispositivo padrão do Docling: `cuda`, `cuda:0`, `cpu`. |
| `PDF_SPLIT_USE_VENDOR` | Controla o carregamento de `.vendor/`. |

No Windows, `.vendor/` é carregado automaticamente quando existe. No Linux,
esse carregamento fica desligado por padrão. Para forçar:

```bash
PDF_SPLIT_USE_VENDOR=1 ./.venv/bin/python ./split_pdfs.py --docling
```

---

## Observações

- O limite padrão por parte é `50 MB`.
- A busca por cortes tenta encontrar o maior intervalo de páginas dentro do limite configurado.
- Se o PDF inteiro já estiver abaixo do limite, ele é copiado para `convertidos/` como `nome_1.pdf`.
- Se uma única página ultrapassar o limite, ela será salva acima do limite — não é possível dividir uma página no meio.
- A busca por PDFs não é recursiva: apenas arquivos diretamente em `originais/` ou `convertidos/` são considerados.
- Modos com Docling são significativamente mais lentos que a divisão simples.
- Para PDFs escaneados, mantenha o OCR ligado.
- Para PDFs com texto selecionável, `--no-docling-ocr` costuma ser mais rápido e consumir menos memória.
- O script exibe logs com horário e barra de progresso durante a divisão.
- `--docling-html` gera Markdown a partir de HTMLs em `originais/`; não processa PDFs.
