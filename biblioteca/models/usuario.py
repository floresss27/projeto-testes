"""Modelo de dados para Usuario."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from biblioteca.utils.database import Base


class Usuario(Base):
    """Modelo que representa um usuário da biblioteca.
    
    Attributes:
        id: Identificador único do usuário.
        nome: Nome completo do usuário.
        email: Email único do usuário.
        cpf: CPF único do usuário.
        ativo: Indica se o usuário está ativo no sistema.
        created_at: Data e hora de criação do registro.
        updated_at: Data e hora da última atualização do registro.
        emprestimos: Relacionamento com os empréstimos do usuário.
    """
    
    __tablename__ = "usuarios"
    
    id: int = Column(Integer, primary_key=True, index=True)
    nome: str = Column(String(100), nullable=False)
    email: str = Column(String(100), unique=True, nullable=False, index=True)
    cpf: str = Column(String(14), unique=True, nullable=False, index=True)
    ativo: bool = Column(Boolean, default=True, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    emprestimos = relationship("Emprestimo", back_populates="usuario", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        """Representação em string do objeto Usuario.
        
        Returns:
            str: Representação do usuário.
        """
        return f"<Usuario(id={self.id}, nome='{self.nome}', email='{self.email}')>"
