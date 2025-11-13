"""Schemas Pydantic para validação de dados da API."""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator


class LivroBase(BaseModel):
    """Schema base para livros com campos comuns."""
    titulo: str = Field(..., min_length=1, max_length=200)
    autor: str = Field(..., min_length=1, max_length=100)
    isbn: str = Field(..., min_length=1, max_length=20)
    ano_publicacao: int = Field(..., ge=0, le=3000)


class LivroCreate(LivroBase):
    """Schema para criação de livros."""
    pass


class LivroUpdate(BaseModel):
    """Schema para atualização parcial de livros.
    
    Todos os campos são opcionais, permitindo atualização parcial.
    """
    titulo: Optional[str] = Field(None, min_length=1, max_length=200)
    autor: Optional[str] = Field(None, min_length=1, max_length=100)
    ano_publicacao: Optional[int] = Field(None, ge=0, le=3000)


class LivroResponse(LivroBase):
    """Schema de resposta para livros com todos os campos."""
    id: int
    disponivel: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UsuarioBase(BaseModel):
    """Schema base para usuários com campos comuns."""
    nome: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    cpf: str = Field(..., min_length=11, max_length=14)


class UsuarioCreate(UsuarioBase):
    """Schema para criação de usuários."""
    pass


class UsuarioUpdate(BaseModel):
    """Schema para atualização parcial de usuários.
    
    Todos os campos são opcionais, permitindo atualização parcial.
    """
    nome: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None


class UsuarioResponse(UsuarioBase):
    """Schema de resposta para usuários com todos os campos."""
    id: int
    ativo: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EmprestimoCreate(BaseModel):
    """Schema para criação de empréstimos."""
    livro_id: int
    usuario_id: int
    data_emprestimo: Optional[date] = None


class EmprestimoResponse(BaseModel):
    """Schema de resposta para empréstimos com todos os campos."""
    id: int
    livro_id: int
    usuario_id: int
    data_emprestimo: date
    data_prevista_devolucao: date
    data_devolucao: Optional[date] = None
    multa: float
    devolvido: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EmprestimoDevolucao(BaseModel):
    """Schema para devolução de empréstimos."""
    data_devolucao: Optional[date] = None


class BuscaLivro(BaseModel):
    """Schema para busca de livros por termo."""
    termo: str = Field(..., min_length=1)


class ErroResponse(BaseModel):
    """Schema de resposta para erros da API."""
    mensagem: str
    detalhes: Optional[str] = None
