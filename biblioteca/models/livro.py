"""Modelo de dados para Livro."""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from biblioteca.utils.database import Base


class Livro(Base):
    """Modelo que representa um livro na biblioteca.
    
    Attributes:
        id: Identificador único do livro.
        titulo: Título do livro.
        autor: Nome do autor do livro.
        isbn: Código ISBN único do livro.
        ano_publicacao: Ano de publicação do livro.
        disponivel: Indica se o livro está disponível para empréstimo.
        created_at: Data e hora de criação do registro.
        updated_at: Data e hora da última atualização do registro.
        emprestimos: Relacionamento com os empréstimos do livro.
    """
    
    __tablename__ = "livros"
    
    id: int = Column(Integer, primary_key=True, index=True)
    titulo: str = Column(String(200), nullable=False, index=True)
    autor: str = Column(String(100), nullable=False)
    isbn: str = Column(String(20), unique=True, nullable=False, index=True)
    ano_publicacao: int = Column(Integer, nullable=False)
    disponivel: bool = Column(Boolean, default=True, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    emprestimos = relationship("Emprestimo", back_populates="livro", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        """Representação em string do objeto Livro.
        
        Returns:
            str: Representação do livro.
        """
        return f"<Livro(id={self.id}, titulo='{self.titulo}', autor='{self.autor}')>"
