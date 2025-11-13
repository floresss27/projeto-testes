"""Modelo de dados para Emprestimo."""

from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Date, Float, Boolean
from sqlalchemy.orm import relationship
from biblioteca.utils.database import Base


class Emprestimo(Base):
    """Modelo que representa um empréstimo de livro.
    
    Attributes:
        id: Identificador único do empréstimo.
        livro_id: ID do livro emprestado.
        usuario_id: ID do usuário que realizou o empréstimo.
        data_emprestimo: Data em que o empréstimo foi realizado.
        data_prevista_devolucao: Data prevista para devolução do livro.
        data_devolucao: Data em que o livro foi devolvido (None se ainda não devolvido).
        multa: Valor da multa por atraso na devolução.
        devolvido: Indica se o empréstimo foi devolvido.
        created_at: Data e hora de criação do registro.
        updated_at: Data e hora da última atualização do registro.
        livro: Relacionamento com o livro emprestado.
        usuario: Relacionamento com o usuário que realizou o empréstimo.
    """
    
    __tablename__ = "emprestimos"
    
    id: int = Column(Integer, primary_key=True, index=True)
    livro_id: int = Column(Integer, ForeignKey("livros.id"), nullable=False)
    usuario_id: int = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    data_emprestimo: date = Column(Date, nullable=False, default=date.today)
    data_prevista_devolucao: date = Column(Date, nullable=False)
    data_devolucao: Optional[date] = Column(Date, nullable=True)
    multa: float = Column(Float, default=0.0, nullable=False)
    devolvido: bool = Column(Boolean, default=False, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    livro = relationship("Livro", back_populates="emprestimos")
    usuario = relationship("Usuario", back_populates="emprestimos")
    
    def __repr__(self) -> str:
        """Representação em string do objeto Emprestimo.
        
        Returns:
            str: Representação do empréstimo.
        """
        return f"<Emprestimo(id={self.id}, livro_id={self.livro_id}, usuario_id={self.usuario_id}, devolvido={self.devolvido})>"
