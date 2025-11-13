"""API REST para gerenciamento de biblioteca."""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
from biblioteca.utils.database import get_db, init_db
from biblioteca.utils.config import get_config
from biblioteca.utils.logger import setup_logger
from biblioteca.utils.exceptions import (
    BibliotecaException,
    LivroNaoEncontradoException,
    LivroIndisponivelException,
    UsuarioNaoEncontradoException,
    UsuarioInativoException,
    LimiteEmprestimosException,
    EmprestimoNaoEncontradoException,
    EmprestimoJaDevolvidoException,
    ValidacaoException,
)
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.api.schemas import (
    LivroCreate,
    LivroUpdate,
    LivroResponse,
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse,
    EmprestimoCreate,
    EmprestimoResponse,
    EmprestimoDevolucao,
    BuscaLivro,
    ErroResponse,
)

config = get_config()
logger = setup_logger(__name__)

app = FastAPI(
    title=config.get("api", {}).get("title", "Sistema de Gerenciamento de Biblioteca"),
    version=config.get("api", {}).get("version", "1.0.0"),
    description=config.get("api", {}).get("description", "API REST para gerenciamento de biblioteca"),
)

@app.exception_handler(BibliotecaException)
async def biblioteca_exception_handler(request, exc: BibliotecaException):
    """Handler global para exceções do sistema de biblioteca.
    
    Converte exceções personalizadas em respostas HTTP 400 com mensagem de erro.
    
    Args:
        request: Objeto de requisição FastAPI.
        exc: Exceção do tipo BibliotecaException.
    
    Returns:
        JSONResponse: Resposta HTTP 400 com mensagem de erro.
    """
    logger.error(f"Erro: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"mensagem": exc.message},
    )

@app.on_event("startup")
async def startup_event():
    """Evento de inicialização da aplicação.
    
    Inicializa o banco de dados criando todas as tabelas necessárias
    quando a aplicação é iniciada.
    """
    logger.info("Inicializando banco de dados...")
    try:
        init_db()
        logger.info("Banco de dados inicializado")
    except Exception as e:
        logger.warning(f"Banco de dados já existe ou erro na inicialização: {e}")


@app.post("/livros", response_model=LivroResponse, status_code=status.HTTP_201_CREATED)
def criar_livro(livro: LivroCreate, db: Session = Depends(get_db)):
    """Cria um novo livro no sistema.
    
    Args:
        livro: Dados do livro a ser criado.
        db: Sessão do banco de dados.
    
    Returns:
        LivroResponse: Dados do livro criado.
    """
    service = LivroService(db)
    return service.criar_livro(
        titulo=livro.titulo,
        autor=livro.autor,
        isbn=livro.isbn,
        ano_publicacao=livro.ano_publicacao,
    )

@app.get("/livros", response_model=List[LivroResponse])
def listar_livros(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Lista livros com paginação.
    
    Args:
        skip: Número de registros a pular (padrão: 0).
        limit: Número máximo de registros a retornar (padrão: 100).
        db: Sessão do banco de dados.
    
    Returns:
        List[LivroResponse]: Lista de livros encontrados.
    """
    service = LivroService(db)
    return service.listar_livros(skip=skip, limit=limit)

@app.get("/livros/{livro_id}", response_model=LivroResponse)
def buscar_livro(livro_id: int, db: Session = Depends(get_db)):
    """Busca um livro pelo seu ID.
    
    Args:
        livro_id: ID do livro a ser buscado.
        db: Sessão do banco de dados.
    
    Returns:
        LivroResponse: Dados do livro encontrado.
    """
    service = LivroService(db)
    return service.buscar_livro(livro_id)

@app.put("/livros/{livro_id}", response_model=LivroResponse)
def atualizar_livro(
    livro_id: int,
    livro: LivroUpdate,
    db: Session = Depends(get_db),
):
    """Atualiza os dados de um livro existente.
    
    Args:
        livro_id: ID do livro a ser atualizado.
        livro: Dados parciais do livro a serem atualizados.
        db: Sessão do banco de dados.
    
    Returns:
        LivroResponse: Dados do livro atualizado.
    """
    service = LivroService(db)
    return service.atualizar_livro(
        livro_id=livro_id,
        titulo=livro.titulo,
        autor=livro.autor,
        ano_publicacao=livro.ano_publicacao,
    )

@app.delete("/livros/{livro_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_livro(livro_id: int, db: Session = Depends(get_db)):
    """Deleta um livro do sistema.
    
    Args:
        livro_id: ID do livro a ser deletado.
        db: Sessão do banco de dados.
    """
    service = LivroService(db)
    service.deletar_livro(livro_id)

@app.post("/livros/buscar", response_model=List[LivroResponse])
def buscar_livros(busca: BuscaLivro, db: Session = Depends(get_db)):
    """Busca livros por título ou autor.
    
    Args:
        busca: Objeto com o termo de busca.
        db: Sessão do banco de dados.
    
    Returns:
        List[LivroResponse]: Lista de livros encontrados.
    """
    service = LivroService(db)
    return service.buscar_por_termo(busca.termo)

@app.post("/usuarios", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def criar_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    """Cria um novo usuário no sistema.
    
    Args:
        usuario: Dados do usuário a ser criado.
        db: Sessão do banco de dados.
    
    Returns:
        UsuarioResponse: Dados do usuário criado.
    """
    service = UsuarioService(db)
    return service.criar_usuario(
        nome=usuario.nome,
        email=usuario.email,
        cpf=usuario.cpf,
    )

@app.get("/usuarios", response_model=List[UsuarioResponse])
def listar_usuarios(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = UsuarioService(db)
    return service.listar_usuarios(skip=skip, limit=limit)

@app.get("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def buscar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    service = UsuarioService(db)
    return service.buscar_usuario(usuario_id)

@app.put("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def atualizar_usuario(
    usuario_id: int,
    usuario: UsuarioUpdate,
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.atualizar_usuario(
        usuario_id=usuario_id,
        nome=usuario.nome,
        email=usuario.email,
    )

@app.delete("/usuarios/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    service = UsuarioService(db)
    service.deletar_usuario(usuario_id)

@app.post("/emprestimos", response_model=EmprestimoResponse, status_code=status.HTTP_201_CREATED)
def criar_emprestimo(emprestimo: EmprestimoCreate, db: Session = Depends(get_db)):
    """Cria um novo empréstimo no sistema.
    
    Args:
        emprestimo: Dados do empréstimo a ser criado.
        db: Sessão do banco de dados.
    
    Returns:
        EmprestimoResponse: Dados do empréstimo criado.
    """
    service = EmprestimoService(db)
    return service.criar_emprestimo(
        livro_id=emprestimo.livro_id,
        usuario_id=emprestimo.usuario_id,
        data_emprestimo=emprestimo.data_emprestimo,
    )

@app.get("/emprestimos", response_model=List[EmprestimoResponse])
def listar_emprestimos(
    skip: int = 0,
    limit: int = 100,
    devolvido: bool = None,
    db: Session = Depends(get_db),
):
    service = EmprestimoService(db)
    return service.listar_emprestimos(skip=skip, limit=limit, devolvido=devolvido)

@app.get("/emprestimos/{emprestimo_id}", response_model=EmprestimoResponse)
def buscar_emprestimo(emprestimo_id: int, db: Session = Depends(get_db)):
    service = EmprestimoService(db)
    return service.buscar_emprestimo(emprestimo_id)

@app.post("/emprestimos/{emprestimo_id}/devolver", response_model=EmprestimoResponse)
def devolver_emprestimo(
    emprestimo_id: int,
    devolucao: EmprestimoDevolucao,
    db: Session = Depends(get_db),
):
    """Devolve um empréstimo e calcula multa se houver atraso.
    
    Args:
        emprestimo_id: ID do empréstimo a ser devolvido.
        devolucao: Dados da devolução (data opcional).
        db: Sessão do banco de dados.
    
    Returns:
        EmprestimoResponse: Dados do empréstimo atualizado.
    """
    service = EmprestimoService(db)
    return service.devolver_emprestimo(
        emprestimo_id=emprestimo_id,
        data_devolucao=devolucao.data_devolucao,
    )

@app.get("/usuarios/{usuario_id}/emprestimos", response_model=List[EmprestimoResponse])
def buscar_emprestimos_usuario(
    usuario_id: int,
    apenas_ativos: bool = False,
    db: Session = Depends(get_db),
):
    service = EmprestimoService(db)
    return service.buscar_emprestimos_usuario(
        usuario_id=usuario_id,
        apenas_ativos=apenas_ativos,
    )

@app.get("/emprestimos/vencidos", response_model=List[EmprestimoResponse])
def buscar_emprestimos_vencidos(db: Session = Depends(get_db)):
    service = EmprestimoService(db)
    return service.buscar_emprestimos_vencidos()

@app.get("/usuarios/{usuario_id}/multa", response_model=dict)
def calcular_multa_usuario(usuario_id: int, db: Session = Depends(get_db)):
    service = EmprestimoService(db)
    multa = service.calcular_multa_total_usuario(usuario_id)
    return {"usuario_id": usuario_id, "multa_total": multa}

@app.get("/")
def root():
    """Endpoint raiz da API.
    
    Retorna informações básicas sobre a API.
    
    Returns:
        dict: Informações sobre a API (mensagem, versão, documentação).
    """
    return {
        "message": "Sistema de Gerenciamento de Biblioteca API",
        "version": "1.0.0",
        "docs": "/docs",
    }

