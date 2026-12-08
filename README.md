# Automação Mobile — YouTube Music (Appium + Python)

Projeto de automação de testes para o app **YouTube Music** em um device Android físico,
usando **Appium** com o driver **UiAutomator2** e o padrão **Page Object Model (POM)** em Python.

## Pré-requisitos

| Ferramenta | Versão usada |
| --- | --- |
| Node.js / npm | 22 / 10 |
| Appium | 4.x |
| Driver `uiautomator2` | 10.x |
| Python | 3.11 |
| Appium-Python-Client | 6.7 |
| pytest | 9.2 |
| pytest-html | 4.2 |
| Android SDK (`adb`) | platform-tools 35 |
| Java | 17+ |

> O projeto foi validado em um Galaxy A55 (Android 17), mas funciona em qualquer
> device físico/emulador com o app `com.google.android.apps.youtube.music` instalado
> e logado.

## 1. Configurar o Android SDK

Garanta que o `adb` está no PATH e o `ANDROID_HOME` aponta para o SDK:

```bash
export ANDROID_HOME=$HOME/Library/Android/sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME
export PATH=$PATH:$ANDROID_HOME/platform-tools
```

Valide:

```bash
adb devices
```

## 2. Conectar o device

1. Ative **Opções do desenvolvedor** → **Depuração USB**.
2. Conecte o cabo e autorize a depuração (RSA) no celular.
3. Confirme que aparece `device` (e não `unauthorized`):

```bash
adb devices -l
# SEU_DEVICE_ID    device usb:... model:...
```

## 3. Instalar Appium e o driver

```bash
npm install -g appium
appium driver install uiautomator2
appium driver doctor uiautomator2   # checagem do ambiente
```

## 4. Ambiente Python

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 5. Subir o servidor Appium

Em um terminal dedicado:

```bash
appium
```

O servidor fica em `http://127.0.0.1:4723`. Confira:

```bash
curl -s http://127.0.0.1:4723/status
```

## 6. Executar os testes

Com o Appium rodando e o device conectado, configure o `.env` (detalhes em
"Configuração local (.env)"):

```bash
cp .env.example .env
# edite DEVICE_NAME com o ID retornado por: adb devices -l
```

Em seguida:

```bash
source .venv/bin/activate

# suíte completa
pytest tests/ -v

# um arquivo específico
pytest tests/test_search.py -v

# um teste específico
pytest tests/test_search.py::test_search_returns_results -v
```

> Os testes mutáveis alteram a conta e ficam **desabilitados por padrão**. São eles:
>
> - `test_remove_saved_album_from_library` — **remove um álbum salvo** da conta (destrutivo).
> - `test_create_playlist` — cria uma playlist temporária e a remove ao final.
> - `test_add_song_to_playlist` — cria uma playlist temporária, adiciona uma música e a remove ao final.
>
> Habilite conscientemente com a flag:
>
> ```bash
> ALLOW_LIBRARY_MUTATION=1 pytest tests/test_library.py -v
> ```
>
> Os testes de playlist fazem a limpeza automaticamente (inclusive reiniciando o app
> para refletir a exclusão, já que a Library mantém cache). O teste de álbum **não**
> restaura o álbum removido.

### Relatório HTML

```bash
mkdir -p reports
pytest tests/ -v --html=reports/report.html --self-contained-html
```

O relatório já sai com um tema customizado (cards, tipografia e pill de status),
título próprio e metadados do ambiente (device, app, automação e servidor Appium):

- **Tema**: `assets/report.css` é aplicado automaticamente via hook
  `pytest_configure` no `conftest.py` (funciona de qualquer diretório).
- **Título**: definido no hook `pytest_html_report_title`.
- **Metadados**: definidos no hook `pytest_metadata` (inclui `DEVICE_NAME`,
  `APP_PACKAGE`, `AUTOMATION_NAME` e `APPIUM_SERVER_URL`).
- Com `--self-contained-html`, o CSS é embutido no HTML (arquivo único e portátil).

## Estrutura do projeto

```
.
├── conftest.py            # fixtures: driver Appium + páginas + reset entre testes
├── pytest.ini             # configuração do pytest
├── requirements.txt       # dependências Python
├── .env.example           # exemplo de variáveis locais (copie para .env)
├── assets/
│   └── report.css         # tema customizado do relatório pytest-html
├── pages/
│   ├── base_page.py       # helpers comuns, navegação inferior e reset
│   ├── home_page.py       # tela inicial
│   ├── search_page.py     # tela de busca
│   ├── library_page.py    # aba Library (itens, filtros e criação/exclusão de playlists)
│   └── playlist_page.py   # página de uma playlist (adicionar música, snackbar)
└── tests/
    ├── test_home.py       # app abre na Home + abas presentes
    ├── test_search.py     # abre busca, resultados, espaços em branco ignorados e busca numérica
    └── test_library.py    # Library, filtros, criação de playlist, adicionar música e validações
```

## Configuração via variáveis de ambiente

As variáveis podem vir do `.env` (recomendado) ou do ambiente do shell. O shell tem
precedência sobre o `.env`, que por sua vez tem precedência sobre os defaults neutros
do código:

| Variável | Padrão |
| --- | --- |
| `APPIUM_SERVER_URL` | `http://127.0.0.1:4723` |
| `PLATFORM_NAME` | `Android` |
| `DEVICE_NAME` | valor do `.env` (fallback: `Android`) |
| `AUTOMATION_NAME` | `UiAutomator2` |
| `APP_PACKAGE` | `com.google.android.apps.youtube.music` |
| `APP_ACTIVITY` | `.activities.MusicActivity` |

### Configuração local (`.env`)

Os dados do seu ambiente (como o ID do device) ficam em um arquivo `.env` local,
**ignorado pelo git**. Copie o exemplo e preencha:

```bash
cp .env.example .env
# edite DEVICE_NAME com o ID retornado por: adb devices -l
```

O `conftest.py` carrega o `.env` automaticamente (sem dependências extras) e lê o
device de `DEVICE_NAME`. Não há serial fixo no código — o fallback neutro é `Android`
(funciona quando há um único device conectado).

### Rodar com outro dispositivo

Não é preciso alterar código: defina `DEVICE_NAME` no `.env` ou pontualmente na
linha de comando (que tem precedência sobre o `.env`):

```bash
DEVICE_NAME=emulator-5554 pytest tests/ -v
```

Pontos de atenção:

- O ID do device vem de `adb devices -l` — ex.: `emulator-5554` (emulador) ou o
  serial do seu aparelho físico.
- O app `com.google.android.apps.youtube.music` precisa estar **instalado e logado**
  nesse device.
- Se o app/activity for diferente, ajuste também `APP_PACKAGE` e `APP_ACTIVITY`.
- Rode apenas **uma sessão Appium por vez**; o device precisa estar disponível e destravado.

### Dados locais e segurança

Nada de identificável deve ser versionado:

- `.env` (ID do device e demais variáveis) e `reports/` (HTML com metadados do ambiente)
  estão no `.gitignore` — não comite esses arquivos.
- Use o `.env.example` com placeholders para documentar as variáveis esperadas.
- Evite commitar capturas de tela, logs e o serial do device.
- Se for compartilhar um relatório HTML, lembre-se de que ele inclui metadados locais
  (device, servidor Appium); os arquivos em `reports/` são para uso local.

## Como o Page Object Model está organizado

- **`BasePage`**: localizadores por `id`/texto, esperas explícitas, ações genéricas
  (`tap`, `find`, `exists`, `texts`), navegação inferior (`go_home`/`go_search`/`go_library`),
  `reset_to_home` (garante app em foreground e fecha teclado/overlays) e `restart_app`.
- **Páginas** (`HomePage`, `SearchPage`, `LibraryPage`, `PlaylistPage`): encapsulam os
  elementos e ações de cada tela. Os testes não usam localizadores diretamente.
- **Testes**: descrevem o comportamento esperado, chamando apenas métodos das páginas.

### Playlists

- **Criar** (`LibraryPage.create_playlist`): FAB **New** → primeira opção do bottom sheet
  (Playlist) → digita o nome → **Create**. O botão `Create` só habilita com nome válido
  (vazio ou apenas espaços mantém desabilitado).
- **Adicionar música** (`PlaylistPage`): na página da playlist, **Add a song** → busca →
  tocar no primeiro resultado. A confirmação é a snackbar `Saved to <nome da playlist>`.
- **Excluir** (`LibraryPage.delete_playlist`): menu de ações da playlist → **Edit playlist**
  (ícone de lápis) → última opção do sheet (**Delete**) → confirmar.
  A exclusão só aparece na Library após reiniciar o app; o teardown dos testes já chama
  `restart_app` por isso.

### Adicionar um novo teste

1. Crie/estenda uma página em `pages/` com os localizadores da tela.
2. Exponha métodos com intenção de negócio (ex.: `open_account_menu`).
3. Crie `tests/test_<fluxo>.py` consumindo a página via fixture.

Exemplo:

```python
def test_abre_menu_conta(home_page):
    home_page.open_account_menu()
```

## Troubleshooting

- **`adb devices` mostra `unauthorized`**: reautorize a depuração USB no celular.
- **Tela bloqueada / AOD**: o fixture `reset_to_home` reativa o app, mas garanta o
  device desbloqueado antes da sessão.
- **Notification shade cobrindo a tela**: já tratado no reset; se persistir, feche
  manualmente a gaveta de notificações.
- **Appium não inicia**: verifique se a porta `4723` está livre (`lsof -ti tcp:4723`).
- **Driver ausente**: rode `appium driver install uiautomator2` novamente.
- **Sessão travada**: aumente `new_command_timeout` no `conftest.py` ou reinicie o Appium.
