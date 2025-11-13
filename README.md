# Sistema de Gerenciamento de Biblioteca

API REST desenvolvida em Python com FastAPI para gerenciamento completo de uma biblioteca, incluindo controle de livros, usuários e empréstimos.

## Índice

- [Características](#características)
- [Tecnologias](#tecnologias)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Executando a API](#executando-a-api)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Documentação da API](#documentação-da-api)
- [Documentação do Código](#documentação-do-código)
- [Testes](#testes)
- [Exemplos de Uso](#exemplos-de-uso)

## Características

- **CRUD completo** para Livros, Usuários e Empréstimos
- **Validação de dados** com Pydantic
- **Regras de negócio** implementadas:
  - Limite de empréstimos por usuário
  - Controle de disponibilidade de livros
  - Cálculo automático de multas por atraso
  - Validação de CPF e email
  - Bloqueio de empréstimos para usuários com multas pendentes
- **Arquitetura em camadas** (Models, Repositories, Services, API)
- **Logging** configurável
- **Tratamento de exceções** personalizado
- **Documentação automática** com Swagger/OpenAPI
- **Testes abrangentes** (unitários, integração, funcionais, API, performance)

## Tecnologias

- **Python 3.11+**
- **FastAPI** - Framework web moderno e rápido
- **SQLAlchemy** - ORM para banco de dados
- **SQLite** - Banco de dados
- **Pydantic** - Validação de dados
- **Pytest** - Framework de testes
- **Uvicorn** - Servidor ASGI

## Instalação

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd projeto
```

2. Crie um ambiente virtual:
```bash
python -m venv env
source env/bin/activate  # Linux/Mac
# ou
env\Scripts\activate  # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Configuração

O sistema utiliza o arquivo `config.yaml` para configurações. Você pode também usar variáveis de ambiente:

```yaml
database:
  url: "sqlite:///./biblioteca.db"
  echo: false

logging:
  level: "INFO"
  file: "logs/biblioteca.log"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

biblioteca:
  max_emprestimos: 3
  dias_emprestimo: 14
  multa_dia: 1.5

api:
  title: "Sistema de Gerenciamento de Biblioteca"
  version: "1.0.0"
  description: "API REST para gerenciamento de biblioteca"
```

### Variáveis de Ambiente

Você pode sobrescrever configurações usando variáveis de ambiente:

- `DATABASE_URL` - URL do banco de dados
- `LOG_LEVEL` - Nível de log (DEBUG, INFO, WARNING, ERROR)
- `LOG_FILE` - Caminho do arquivo de log
- `MAX_EMPRESTIMOS` - Limite máximo de empréstimos por usuário
- `DIAS_EMPRESTIMO` - Dias padrão para empréstimo
- `MULTA_DIA` - Valor da multa por dia de atraso

## Executando a API

### Modo Desenvolvimento

```bash
python main.py
```

Ou usando uvicorn diretamente:

```bash
uvicorn biblioteca.api.main:app --reload --host 0.0.0.0 --port 8000
```

A API estará disponível em:
- **API**: http://localhost:8000
- **Documentação Swagger**: http://localhost:8000/docs
- **Documentação ReDoc**: http://localhost:8000/redoc

## Estrutura do Projeto

```
projeto/
├── biblioteca/
│   ├── api/
│   │   ├── main.py          # Endpoints da API
│   │   └── schemas.py        # Schemas Pydantic
│   ├── models/
│   │   ├── livro.py          # Modelo Livro
│   │   ├── usuario.py        # Modelo Usuario
│   │   └── emprestimo.py     # Modelo Emprestimo
│   ├── repositories/
│   │   ├── base_repository.py
│   │   ├── livro_repository.py
│   │   ├── usuario_repository.py
│   │   └── emprestimo_repository.py
│   ├── services/
│   │   ├── livro_service.py
│   │   ├── usuario_service.py
│   │   └── emprestimo_service.py
│   └── utils/
│       ├── database.py       # Configuração do banco
│       ├── config.py         # Gerenciamento de configurações
│       ├── logger.py         # Configuração de logging
│       ├── exceptions.py     # Exceções personalizadas
│       └── arquivo.py        # Utilitários de arquivo
├── tests/
│   ├── unit/                 # Testes unitários
│   ├── integration/          # Testes de integração
│   ├── functional/           # Testes funcionais
│   ├── api/                  # Testes de API
│   └── performance/          # Testes de performance
├── config.yaml              # Arquivo de configuração
├── requirements.txt          # Dependências
├── pytest.ini               # Configuração do pytest
└── main.py                  # Ponto de entrada
```

## Documentação da API

### Endpoints de Livros

#### `POST /livros`
Cria um novo livro no sistema.

**Request Body:**
```json
{
  "titulo": "Python Avançado",
  "autor": "João Silva",
  "isbn": "978-1234567890",
  "ano_publicacao": 2023
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "titulo": "Python Avançado",
  "autor": "João Silva",
  "isbn": "978-1234567890",
  "ano_publicacao": 2023,
  "disponivel": true,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00"
}
```

#### `GET /livros`
Lista livros com paginação.

**Query Parameters:**
- `skip` (int, padrão: 0) - Número de registros a pular
- `limit` (int, padrão: 100) - Número máximo de registros

#### `GET /livros/{livro_id}`
Busca um livro pelo ID.

#### `PUT /livros/{livro_id}`
Atualiza um livro existente.

#### `DELETE /livros/{livro_id}`
Deleta um livro do sistema.

#### `POST /livros/buscar`
Busca livros por título ou autor.

**Request Body:**
```json
{
  "termo": "Python"
}
```

### Endpoints de Usuários

#### `POST /usuarios`
Cria um novo usuário.

**Request Body:**
```json
{
  "nome": "Maria Santos",
  "email": "maria@example.com",
  "cpf": "12345678901"
}
```

#### `GET /usuarios`
Lista usuários com paginação.

#### `GET /usuarios/{usuario_id}`
Busca um usuário pelo ID.

#### `PUT /usuarios/{usuario_id}`
Atualiza um usuário existente.

#### `DELETE /usuarios/{usuario_id}`
Deleta um usuário do sistema.

### Endpoints de Empréstimos

#### `POST /emprestimos`
Cria um novo empréstimo.

**Request Body:**
```json
{
  "livro_id": 1,
  "usuario_id": 1,
  "data_emprestimo": "2023-01-01"
}
```

#### `GET /emprestimos`
Lista empréstimos com paginação e filtros.

**Query Parameters:**
- `skip` (int, padrão: 0)
- `limit` (int, padrão: 100)
- `devolvido` (bool, opcional) - Filtrar por status de devolução

#### `GET /emprestimos/{emprestimo_id}`
Busca um empréstimo pelo ID.

#### `POST /emprestimos/{emprestimo_id}/devolver`
Devolve um empréstimo e calcula multa se houver atraso.

**Request Body:**
```json
{
  "data_devolucao": "2023-01-15"
}
```

#### `GET /usuarios/{usuario_id}/emprestimos`
Lista empréstimos de um usuário específico.

**Query Parameters:**
- `apenas_ativos` (bool, padrão: false) - Retornar apenas empréstimos não devolvidos

#### `GET /emprestimos/vencidos`
Lista todos os empréstimos vencidos.

#### `GET /usuarios/{usuario_id}/multa`
Calcula o valor total da multa pendente de um usuário.

## 📖 Documentação do Código

### Services

#### `LivroService`
Serviço responsável pela lógica de negócio relacionada a livros.

**Métodos principais:**
- `criar_livro(titulo, autor, isbn, ano_publicacao)` - Cria um novo livro
- `buscar_livro(livro_id)` - Busca um livro pelo ID
- `listar_livros(skip, limit)` - Lista livros com paginação
- `atualizar_livro(livro_id, **kwargs)` - Atualiza um livro
- `deletar_livro(livro_id)` - Deleta um livro
- `buscar_por_titulo(titulo)` - Busca por título
- `buscar_por_autor(autor)` - Busca por autor
- `buscar_por_termo(termo)` - Busca por título ou autor
- `verificar_disponibilidade(livro_id)` - Verifica se está disponível
- `marcar_como_disponivel(livro_id)` - Marca como disponível
- `marcar_como_indisponivel(livro_id)` - Marca como indisponível

#### `UsuarioService`
Serviço responsável pela lógica de negócio relacionada a usuários.

**Métodos principais:**
- `criar_usuario(nome, email, cpf)` - Cria um novo usuário
- `buscar_usuario(usuario_id)` - Busca um usuário pelo ID
- `buscar_usuario_ativo(usuario_id)` - Busca um usuário ativo
- `listar_usuarios(skip, limit)` - Lista usuários com paginação
- `atualizar_usuario(usuario_id, **kwargs)` - Atualiza um usuário
- `deletar_usuario(usuario_id)` - Deleta um usuário
- `desativar_usuario(usuario_id)` - Desativa um usuário
- `ativar_usuario(usuario_id)` - Ativa um usuário
- `buscar_por_nome(nome)` - Busca por nome
- `buscar_por_email(email)` - Busca por email

**Métodos privados:**
- `_validar_cpf(cpf)` - Valida formato de CPF
- `_validar_email(email)` - Valida formato de email

#### `EmprestimoService`
Serviço responsável pela lógica de negócio relacionada a empréstimos.

**Métodos principais:**
- `criar_emprestimo(livro_id, usuario_id, data_emprestimo)` - Cria um novo empréstimo
- `devolver_emprestimo(emprestimo_id, data_devolucao)` - Devolve um empréstimo
- `buscar_emprestimo(emprestimo_id)` - Busca um empréstimo pelo ID
- `listar_emprestimos(skip, limit, devolvido)` - Lista empréstimos
- `buscar_emprestimos_usuario(usuario_id, apenas_ativos)` - Busca empréstimos de um usuário
- `buscar_emprestimos_vencidos()` - Busca empréstimos vencidos
- `calcular_multa_total_usuario(usuario_id)` - Calcula multa total
- `renovar_emprestimo(emprestimo_id, dias_adicionais)` - Renova um empréstimo

### Repositories

#### `BaseRepository`
Repositório base genérico que implementa operações CRUD básicas.

**Métodos:**
- `create(**kwargs)` - Cria uma nova entidade
- `get_by_id(id)` - Busca por ID
- `get_all(skip, limit)` - Lista todas com paginação
- `update(id, **kwargs)` - Atualiza uma entidade
- `delete(id)` - Deleta uma entidade
- `count()` - Conta total de entidades
- `find_by(**filters)` - Busca com filtros
- `find_one_by(**filters)` - Busca uma única entidade

#### Repositórios Específicos

- **LivroRepository**: Métodos específicos para busca por título, autor, ISBN e disponibilidade
- **UsuarioRepository**: Métodos específicos para busca por email, CPF e nome
- **EmprestimoRepository**: Métodos específicos para busca por usuário, livro, status e vencimento

### Models

#### `Livro`
Modelo que representa um livro na biblioteca.

**Atributos:**
- `id` - Identificador único
- `titulo` - Título do livro
- `autor` - Nome do autor
- `isbn` - Código ISBN único
- `ano_publicacao` - Ano de publicação
- `disponivel` - Indica se está disponível para empréstimo
- `created_at` - Data de criação
- `updated_at` - Data de atualização
- `emprestimos` - Relacionamento com empréstimos

#### `Usuario`
Modelo que representa um usuário da biblioteca.

**Atributos:**
- `id` - Identificador único
- `nome` - Nome completo
- `email` - Email único
- `cpf` - CPF único
- `ativo` - Indica se está ativo no sistema
- `created_at` - Data de criação
- `updated_at` - Data de atualização
- `emprestimos` - Relacionamento com empréstimos

#### `Emprestimo`
Modelo que representa um empréstimo de livro.

**Atributos:**
- `id` - Identificador único
- `livro_id` - ID do livro emprestado
- `usuario_id` - ID do usuário
- `data_emprestimo` - Data do empréstimo
- `data_prevista_devolucao` - Data prevista para devolução
- `data_devolucao` - Data de devolução (None se não devolvido)
- `multa` - Valor da multa por atraso
- `devolvido` - Indica se foi devolvido
- `created_at` - Data de criação
- `updated_at` - Data de atualização
- `livro` - Relacionamento com o livro
- `usuario` - Relacionamento com o usuário

### Utils

#### `database.py`
Configuração e sessão do banco de dados.

**Funções:**
- `get_db()` - Gera uma sessão de banco de dados para uso em dependências FastAPI
- `init_db()` - Inicializa o banco de dados criando todas as tabelas
- `drop_db()` - Remove todas as tabelas do banco de dados

#### `config.py`
Gerenciamento de configurações do sistema.

**Funções:**
- `get_config()` - Carrega configurações de arquivos YAML e variáveis de ambiente

#### `logger.py`
Configuração de logging do sistema.

**Funções:**
- `setup_logger(name, log_file)` - Configura um logger com handlers para arquivo e console

#### `exceptions.py`
Exceções personalizadas do sistema.

**Classes:**
- `BibliotecaException` - Exceção base
- `LivroNaoEncontradoException` - Livro não encontrado
- `LivroIndisponivelException` - Livro indisponível
- `UsuarioNaoEncontradoException` - Usuário não encontrado
- `UsuarioInativoException` - Usuário inativo
- `LimiteEmprestimosException` - Limite de empréstimos excedido
- `EmprestimoNaoEncontradoException` - Empréstimo não encontrado
- `EmprestimoJaDevolvidoException` - Empréstimo já devolvido
- `ValidacaoException` - Erro de validação
- `ArquivoException` - Erro na manipulação de arquivos

#### `arquivo.py`
Utilitários para manipulação de arquivos (JSON e CSV).

**Funções:**
- `exportar_livros_json(livros, caminho)` - Exporta livros para JSON
- `importar_livros_json(caminho)` - Importa livros de JSON
- `exportar_emprestimos_csv(emprestimos, caminho)` - Exporta empréstimos para CSV

## Testes

### Executando Testes

```bash
# Todos os testes
pytest

# Testes unitários
pytest -m unit

# Testes de integração
pytest -m integration

# Testes funcionais
pytest -m functional

# Testes de API
pytest -m api

# Testes de performance
pytest -m performance

# Com cobertura de código
pytest --cov=biblioteca --cov-report=html

# Testes de mutação
mutmut run
```

### Cobertura de Código

O projeto mantém cobertura de código acima de 80%, conforme configurado no `pytest.ini`.

## Exemplos de Uso

### Criar um livro

```python
from biblioteca.services.livro_service import LivroService
from biblioteca.utils.database import get_db

db = next(get_db())
service = LivroService(db)

livro = service.criar_livro(
    titulo="Python Avançado",
    autor="João Silva",
    isbn="978-1234567890",
    ano_publicacao=2023
)
```

### Criar um usuário

```python
from biblioteca.services.usuario_service import UsuarioService

service = UsuarioService(db)

usuario = service.criar_usuario(
    nome="Maria Santos",
    email="maria@example.com",
    cpf="12345678901"
)
```

### Criar um empréstimo

```python
from biblioteca.services.emprestimo_service import EmprestimoService

service = EmprestimoService(db)

emprestimo = service.criar_emprestimo(
    livro_id=1,
    usuario_id=1
)
```

### Devolver um empréstimo

```python
emprestimo = service.devolver_emprestimo(
    emprestimo_id=1
)
```

