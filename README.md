# PDF Split

Ferramenta em Python para processar PDFs em lote. O projeto le arquivos da
pasta `originais`, divide PDFs grandes em partes menores na pasta
`convertidos` e, opcionalmente, gera Markdown com Docling.

## Modos de Uso

| Modo | Entrada | Saida | O que faz |
| --- | --- | --- | --- |
| Padrao | `originais/*.pdf` | `convertidos/*_N.pdf` | Divide ou copia PDFs respeitando o limite configurado |
| `--docling` | `originais/*.pdf` | `convertidos/*_N.pdf` e `convertidos/*_N.md` | Divide os PDFs e gera Markdown de cada parte |
| `--docling-only` | `originais/*.pdf` | `convertidos/*.md` | Gera Markdown dos PDFs originais, sem dividir nem copiar PDFs |
| `--docling-converted` | `convertidos/*.pdf` | `convertidos/*.md` | Gera Markdown dos PDFs que ja estao em `convertidos` |

Os tres modos com Docling sao exclusivos. Use apenas um por execucao.

## Estrutura

- `originais/`: coloque aqui os PDFs de entrada.
- `convertidos/`: recebe os PDFs divididos e os arquivos `.md`.
- `split_pdfs.py`: ponto de entrada da linha de comando.
- `pdf_split/`: pacote da aplicacao.
- `executar_divisao.bat`: atalho para Windows usando `.venv`.
- `executar_divisao.sh`: atalho para Linux usando `.venv`.
- `.vendor/`: dependencias Python locais opcionais.
- `.hf_cache/`: cache local do Hugging Face usado pelo Docling.
- `.docling_models/`: modelos baixados localmente pelo Docling.

## Requisitos

- Python `3.12`
- `pypdf` para dividir PDFs
- `docling` para gerar Markdown
- Opcional: PyTorch com CUDA para acelerar Docling em GPU NVIDIA

## Preparar Ambiente

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

Linux:

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
```

## Instalar Dependencias

Para apenas dividir PDFs:

```powershell
.\.venv\Scripts\python.exe -m pip install pypdf
```

```bash
./.venv/bin/python -m pip install pypdf
```

Para usar Docling:

```powershell
.\.venv\Scripts\python.exe -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu130
.\.venv\Scripts\python.exe -m pip install pypdf docling
```

```bash
./.venv/bin/python -m pip install pypdf docling
```

No Linux, instale uma build do PyTorch compativel com sua maquina se quiser
usar GPU.

## Uso Rapido

Antes de rodar, coloque os PDFs em:

```text
originais/
```

Dividir PDFs com o limite padrao de `50MB`:

```powershell
.\executar_divisao.bat
```

```bash
chmod +x ./executar_divisao.sh
./executar_divisao.sh
```

Dividir com limite customizado:

```powershell
.\executar_divisao.bat --limit=100MB
```

```bash
./executar_divisao.sh --limit=1GB
```

Dividir e gerar Markdown:

```powershell
.\executar_divisao.bat --docling
```

```bash
./executar_divisao.sh --docling
```

Gerar Markdown direto dos PDFs em `originais`:

```powershell
.\executar_divisao.bat --docling-only
```

```bash
./executar_divisao.sh --docling-only
```

Gerar Markdown dos PDFs ja existentes em `convertidos`:

```powershell
.\executar_divisao.bat --docling-converted
```

```bash
./executar_divisao.sh --docling-converted
```

Tambem e possivel chamar o ponto de entrada diretamente:

```powershell
.\.venv\Scripts\python.exe .\split_pdfs.py --help
```

```bash
./.venv/bin/python ./split_pdfs.py --help
```

## Opcoes

- `--limit=50MB`: define o limite maximo de cada parte. Aceita `MB` ou `GB`,
  incluindo decimais como `1.5GB`.
- `--docling`: divide os PDFs e gera Markdown para cada PDF dividido.
- `--docling-only`: gera Markdown dos PDFs em `originais`, sem dividir.
- `--docling-converted`: gera Markdown dos PDFs em `convertidos`, sem ler
  `originais`.
- `--docling-device auto`: escolhe o dispositivo do Docling. Aceita `auto`,
  `cpu`, `cuda`, `cuda:N`, `mps` e `xpu`.
- `--docling-ocr`: mantem OCR ligado. Este e o padrao.
- `--no-docling-ocr`: desliga OCR e prioriza o texto embutido do PDF.

Exemplos:

```powershell
.\executar_divisao.bat --docling --limit=50MB
.\executar_divisao.bat --docling-converted --docling-device cpu
.\executar_divisao.bat --docling-only --no-docling-ocr
```

## Saida

Todos os arquivos gerados ficam em:

```text
convertidos/
```

Exemplos:

- `processo_1.pdf`
- `processo_2.pdf`
- `processo_1.md`
- `processo_2.md`
- `processo.md`, quando usado `--docling-only`

Os arquivos de saida usam o nome base do PDF original. Se um arquivo com o
mesmo nome ja existir em `convertidos`, ele pode ser sobrescrito.

## Docling, Cache e GPU

Na primeira execucao com Docling, o projeto baixa os modelos necessarios para
`.docling_models/` e usa `.hf_cache/` como cache local do Hugging Face.

Para verificar se o PyTorch esta enxergando CUDA:

```powershell
.\.venv\Scripts\python.exe -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'sem gpu')"
```

```bash
./.venv/bin/python -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'sem gpu')"
```

Se aparecer `True` e o nome da GPU NVIDIA, use:

```powershell
.\executar_divisao.bat --docling --docling-device cuda
```

Se CUDA nao estiver disponivel, use `--docling-device cpu` ou deixe `auto`.

## Variaveis de Ambiente

- `PDF_SPLIT_DOCLING_DEVICE`: define o dispositivo padrao do Docling. Exemplo:
  `cuda`, `cuda:0` ou `cpu`.
- `PDF_SPLIT_USE_VENDOR`: controla o carregamento de `.vendor/`.

No Windows, `.vendor/` e carregado automaticamente quando existe. Em Linux e
outros ambientes, esse carregamento fica desligado por padrao. Para forcar:

```bash
PDF_SPLIT_USE_VENDOR=1 ./.venv/bin/python ./split_pdfs.py --docling
```

## Observacoes

- O limite padrao por parte e `50MB`.
- A busca por cortes tenta encontrar o maior intervalo de paginas dentro do
  limite configurado.
- Se o PDF inteiro ja estiver abaixo do limite, ele e copiado para
  `convertidos` como `nome_1.pdf`.
- Se uma pagina sozinha ultrapassar o limite, ela sera salva acima do limite,
  porque nao ha como dividir uma pagina no meio.
- A busca por PDFs nao e recursiva: apenas arquivos diretamente dentro de
  `originais/` ou `convertidos/` sao considerados.
- Modos com Docling costumam ser bem mais lentos que a divisao simples.
- Para PDFs escaneados, mantenha OCR ligado.
- Para PDFs com texto selecionavel, `--no-docling-ocr` costuma ser mais rapido
  e consumir menos memoria.
- O script mostra logs com horario e barra de progresso durante a divisao.
