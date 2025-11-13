"""Configuração e sessão do banco de dados."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from typing import Generator
from biblioteca.utils.config import get_config

config = get_config()
engine = create_engine(config["database"]["url"], echo=config["database"].get("echo", False))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Gera uma sessão de banco de dados para uso em dependências FastAPI.
    
    Esta função é usada como dependência no FastAPI para injetar uma sessão
    do banco de dados em cada requisição. A sessão é automaticamente fechada
    após o uso.
    
    Yields:
        Session: Sessão do SQLAlchemy para acesso ao banco de dados.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Inicializa o banco de dados criando todas as tabelas.
    
    Cria todas as tabelas definidas nos modelos SQLAlchemy que herdam
    de Base. Esta função deve ser chamada antes de usar o sistema.
    """
    Base.metadata.create_all(bind=engine)


def drop_db() -> None:
    """Remove todas as tabelas do banco de dados.
    
    Atenção: Esta função remove todos os dados do banco de dados.
    Use com cuidado, principalmente em produção.
    """
    Base.metadata.drop_all(bind=engine)
