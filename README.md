# Pernambuco Frotas

Sistema web para gerenciamento de equipamentos, veículos e manutenções de frota, desenvolvido com **Python e Flask**.

O projeto tem como objetivo centralizar o controle operacional da frota, facilitar o acompanhamento das manutenções e reduzir o risco de atrasos nos serviços preventivos.

## Sobre o projeto

O Pernambuco Frotas está sendo desenvolvido para atender às necessidades de controle de uma frota composta por máquinas, equipamentos de terraplenagem e caminhões.

A aplicação busca oferecer uma plataforma centralizada para registrar informações dos equipamentos, acompanhar leituras de horímetros e odômetros, organizar manutenções e consultar o histórico de cada veículo.

O sistema será utilizado inicialmente em ambiente interno, com acesso por computadores e dispositivos móveis conectados à rede da empresa.

## Objetivos

- Centralizar as informações da frota.
- Controlar as manutenções preventivas e corretivas.
- Acompanhar horímetros e odômetros.
- Identificar manutenções próximas do vencimento ou atrasadas.
- Manter o histórico de intervenções em cada equipamento.
- Organizar o acesso dos usuários conforme suas permissões.
- Facilitar a consulta e a gestão das informações operacionais.

## Funcionalidades previstas

- [x] Estrutura inicial da aplicação Flask.
- [x] Configuração inicial do banco de dados SQLite.
- [x] Estrutura inicial dos modelos de dados.
- [x] Configuração de migrações com Flask-Migrate.
- [x] Testes automatizados iniciais com Pytest.
- [ ] Autenticação e gerenciamento de usuários.
- [ ] Controle de permissões por perfil.
- [ ] Cadastro e gerenciamento de equipamentos.
- [ ] Registro de horímetros e odômetros.
- [ ] Controle de manutenções preventivas e corretivas.
- [ ] Gerenciamento de planos e ciclos preventivos.
- [ ] Alertas de manutenção próxima e atrasada.
- [ ] Histórico de manutenções por equipamento.
- [ ] Painel de acompanhamento da frota.
- [ ] Relatórios e filtros.
- [ ] Sistema de auditoria.
- [ ] Backup e restauração do banco de dados.

*Observação: a lista representa o estado conhecido do projeto até 01/12/2026. Confira o código atual antes de atualizar o status das funcionalidades.*

## Regras de manutenção

O sistema considera inicialmente os seguintes intervalos de manutenção preventiva:

| Tipo de equipamento | Intervalo inicial |
|---|---:|
| Máquinas e equipamentos | 500 horas |
| Caminhões | 10.000 km |

Também estão previstas as seguintes regras:

- Alerta de manutenção próxima ao atingir 90% do intervalo.
- Alerta de manutenção vencida ao atingir 100%.
- Alerta para equipamentos sem leitura há 7 dias.
- Manutenções corretivas não reiniciam o ciclo preventivo.
- A conclusão de uma manutenção preventiva inicia um novo ciclo a partir da leitura registrada na conclusão.

Os intervalos deverão ser configuráveis conforme os planos de manutenção cadastrados.

## Tecnologias utilizadas

| Tecnologia | Utilização |
|---|---|
| Python | Linguagem principal |
| Flask | Framework web |
| SQLAlchemy | ORM e gerenciamento de dados |
| SQLite | Banco de dados inicial |
| Flask-Migrate | Migrações do banco |
| HTML | Estrutura das páginas |
| CSS | Estilização |
| JavaScript | Interações da interface |
| Jinja2 | Templates dinâmicos |
| Pytest | Testes automatizados |

## Estrutura do projeto

```text
Pernambuco-frotas/
│
├── app/
│   ├── main/
│   │   ├── routes.py
│   │   └── __init__.py
│   │
│   ├── models/
│   │   ├── acesso.py
│   │   ├── base.py
│   │   ├── equipamentos.py
│   │   ├── manutencao.py
│   │   ├── sistema.py
│   │   └── __init__.py
│   │
│   ├── static/
│   │   └── css/
│   │       └── estilo.css
│   │
│   ├── templates/
│   │   ├── base.html
│   │   └── main/
│   │       └── inicio.html
│   │
│   ├── extensions.py
│   └── __init__.py
│
├── migrations/
├── tests/
│   ├── conftest.py
│   ├── test_basico.py
│   └── test_modelos.py
│
├── instance/
├── config.py
├── run.py
└── README.md
```

*A estrutura acima representa a organização observada durante o desenvolvimento. Novos módulos e arquivos poderão ser adicionados.*

## Como executar o projeto

### 1. Pré-requisitos

- Python instalado.
- Git (opcional, para clonar o repositório).
- Visual Studio Code (recomendado).

### 2. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
```

Entre na pasta do projeto:

```bash
cd Pernambuco-frotas
```

### 3. Criar o ambiente virtual

```bash
python -m venv venv
```

### 4. Ativar o ambiente virtual

No Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Instalar as dependências

Se o arquivo `requirements.txt` estiver disponível:

```bash
pip install -r requirements.txt
```

### 6. Configurar as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto, utilizando as variáveis exigidas pela configuração atual da aplicação.

Exemplo para desenvolvimento:

```env
APP_ENV=development
SECRET_KEY=coloque_uma_chave_aleatoria_aqui
FLASK_DEBUG=1
HOST=127.0.0.1
PORT=8000
```

Não compartilhe esse arquivo nem envie chaves secretas ao GitHub.

### 7. Executar as migrações

Como o projeto já possui migrações inicializadas, utilize:

```bash
flask db upgrade
```

Não execute `flask db init` novamente em uma cópia que já contenha a pasta `migrations/`.

### 8. Executar os testes

```bash
python -m pytest -v
```

### 9. Iniciar a aplicação

Utilize o ponto de entrada definido no projeto. Na configuração atual, o arquivo de referência é `run.py`.

```bash
python run.py
```

Acesse no navegador o endereço local configurado pela aplicação, normalmente:

```text
http://127.0.0.1:8000
```

## Banco de dados

O projeto utiliza SQLite como banco de dados inicial, com possibilidade de migração futura para PostgreSQL caso as necessidades de operação e concorrência justifiquem.

As alterações na estrutura do banco devem ser controladas por Flask-Migrate.

## Segurança e integridade dos dados

O desenvolvimento considera:

- Senhas armazenadas com hash seguro.
- Controle de acesso por perfil.
- Validação dos dados recebidos.
- Proteção contra requisições CSRF.
- Registro de ações importantes.
- Preservação do histórico de leituras e manutenções.
- Backups periódicos e procedimentos de restauração.

## Status do projeto

**Em desenvolvimento.**

A aplicação está em fase de construção e validação da estrutura inicial. As funcionalidades serão implementadas gradualmente, com testes automatizados e validação das regras operacionais.

## Licença

Licença ainda não definida.
