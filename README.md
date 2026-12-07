# Scrapper Selenium SistemaCorban
![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/-Django-092E20?style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/-Django%20REST%20Framework-A30000?style=flat-square&logo=django&logoColor=white)
![Selenium](https://img.shields.io/badge/-Selenium-43B02A?style=flat-square&logo=selenium&logoColor=white)

API REST em Django que automatiza, via Selenium (Chrome), consultas de CPF no portal `gestao.sistemacorban.com.br` e devolve os dados em JSON.

## O que o projeto faz

- Expõe dois endpoints `POST` que recebem um CPF:
  - `/scrapper/` — consulta **INSS**: busca todos os benefícios (NB) ligados ao CPF e, para cada um, retorna dados do titular (nome, nascimento, situação, espécie, banco/agência/conta, endereço), margens (MR, base de cálculo, margem disponível) e empréstimos ativos (banco, parcela, saldo devedor, prazo, taxa, data de averbação, contrato).
  - `/scrapper-siape/` — consulta **SIAPE**: retorna dados do servidor (nome, matrícula, órgão, salário, idade, dados bancários), margens (35%, cartão, cartão benefício), situação funcional e empréstimos.
- Se o CPF for inválido ou não for encontrado, retorna a mensagem `"CPF inválido ou não localizado"`.
- Só usuários com a flag `search_allowed` podem fazer buscas (senão retorna `403`).
- As requisições entram em uma fila (`task_queue`) processada por um worker único, que reutiliza uma única instância do Chrome (as buscas são executadas uma por vez).

## Estrutura

```
app/        configuração do projeto Django (settings, urls)
accounts/   app de usuários (campo search_allowed)
scrapper/   views, rotas, driver do Selenium e funções de scraping (utils.py)
manage.py
requirements.txt
```

## Pré-requisitos

- Python 3.12+ (o projeto usa Django 6.0, que exige Python 3.12 ou superior)
- Google Chrome instalado (o ChromeDriver é baixado automaticamente via `webdriver-manager`)
- Credenciais de acesso ao portal consultado

## Como rodar localmente

1. Clone o repositório e entre na pasta:

   ```powershell
   git clone <url-do-repositorio>
   cd scrapper-selenium-vanguard
   ```

2. Crie e ative o ambiente virtual:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   No Linux/macOS: `source .venv/bin/activate`

3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Crie um arquivo `.env` na raiz com as credenciais do portal:

   ```env
   SYSTEM_CORBAN_USER=seu_usuario
   SYSTEM_CORBAN_PASSWORD=sua_senha
   ```

5. Configure o caminho do perfil do Chrome em `scrapper/config.py`, na constante `LOCAL_USER_PATH`. Ela é passada como argumento ao Chrome, por exemplo:

   ```python
   LOCAL_USER_PATH = r"--user-data-dir=C:\caminho\para\perfil-chrome"
   ```

   Usar um perfil dedicado mantém a sessão/login entre execuções.

6. Aplique as migrações e crie um superusuário:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

7. Inicie o servidor:

   ```bash
   python manage.py runserver
   ```

8. Acesse `http://127.0.0.1:8000/admin/`, abra o seu usuário e marque `search_allowed` para liberar as buscas.

## Uso da API

```bash
curl -X POST http://127.0.0.1:8000/scrapper/ \
  -H "Content-Type: application/json" \
  -d '{"cpf": "000.000.000-00"}'
```

Troque a URL por `/scrapper-siape/` para consultar SIAPE.

> Os endpoints exigem usuário autenticado (a view lê `request.user.search_allowed`). Faça a autenticação conforme o `REST_FRAMEWORK` configurado em `app/settings.py` (sessão ou token).

| Status | Significado |
| ------ | ----------- |
| 200 | Consulta concluída |
| 400 | CPF ausente ou inválido no corpo da requisição |
| 403 | Usuário sem permissão de busca |
| 500 | Erro durante o scraping |

## Observações

- A primeira requisição abre o Chrome (com `--remote-debugging-port=9222`) e faz login no portal; as seguintes reutilizam a mesma janela.
- Os seletores XPath dependem do HTML do portal e podem quebrar se ele mudar.
- Use somente com autorização para acessar esses dados e respeitando a LGPD.
