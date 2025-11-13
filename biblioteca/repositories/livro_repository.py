"""Repositório para acesso a dados de livros."""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from biblioteca.models.livro import Livro
from biblioteca.repositories.base_repository import BaseRepository


class LivroRepository(BaseRepository[Livro]):
    """Repositório para operações de acesso a dados relacionadas a livros.
    
    Estende o BaseRepository com métodos específicos para busca de livros
    por título, autor, ISBN e disponibilidade.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o repositório de livros.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        super().__init__(db, Livro)
    
    def buscar_por_titulo(self, titulo: str) -> List[Livro]:
        """Busca livros por título (busca parcial, case-insensitive).
        
        Args:
            titulo: Termo a ser buscado no título.
        
        Returns:
            List[Livro]: Lista de livros cujo título contém o termo buscado.
        """
        return (
            self.db.query(Livro)
            .filter(Livro.titulo.ilike(f"%{titulo}%"))
            .all()
        )
    
    def buscar_por_autor(self, autor: str) -> List[Livro]:
        """Busca livros por autor (busca parcial, case-insensitive).
        
        Args:
            autor: Termo a ser buscado no nome do autor.
        
        Returns:
            List[Livro]: Lista de livros cujo autor contém o termo buscado.
        """
        return (
            self.db.query(Livro)
            .filter(Livro.autor.ilike(f"%{autor}%"))
            .all()
        )
    
    def buscar_por_isbn(self, isbn: str) -> Optional[Livro]:
        """Busca um livro pelo seu ISBN.
        
        Args:
            isbn: Código ISBN do livro.
        
        Returns:
            Optional[Livro]: Livro encontrado ou None se não existir.
        """
        return self.db.query(Livro).filter(Livro.isbn == isbn).first()
    
    def buscar_disponiveis(self) -> List[Livro]:
        """Busca todos os livros disponíveis para empréstimo.
        
        Returns:
            List[Livro]: Lista de livros disponíveis.
        """
        return self.db.query(Livro).filter(Livro.disponivel == True).all()
    
    def buscar_por_titulo_ou_autor(self, termo: str) -> List[Livro]:
        """Busca livros por título ou autor (busca parcial, case-insensitive).
        
        Args:
            termo: Termo a ser buscado no título ou no autor.
        
        Returns:
            List[Livro]: Lista de livros cujo título ou autor contém o termo buscado.
        """
        return (
            self.db.query(Livro)
            .filter(
                or_(
                    Livro.titulo.ilike(f"%{termo}%"),
                    Livro.autor.ilike(f"%{termo}%")
                )
            )
            .all()
        )
    
    def contar_por_disponibilidade(self) -> dict:
        """Conta livros por disponibilidade.
        
        Returns:
            dict: Dicionário com total, disponíveis e indisponíveis.
        """
        total = self.db.query(func.count(Livro.id)).scalar()
        disponiveis = (
            self.db.query(func.count(Livro.id))
            .filter(Livro.disponivel == True)
            .scalar()
        )
        return {
            "total": total,
            "disponiveis": disponiveis,
            "indisponiveis": total - disponiveis
        }
