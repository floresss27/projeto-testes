"""Repositório para acesso a dados de empréstimos."""

from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from biblioteca.models.emprestimo import Emprestimo
from biblioteca.repositories.base_repository import BaseRepository


class EmprestimoRepository(BaseRepository[Emprestimo]):
    """Repositório para operações de acesso a dados relacionadas a empréstimos.
    
    Estende o BaseRepository com métodos específicos para busca de empréstimos
    por usuário, livro, status de devolução e vencimento.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o repositório de empréstimos.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        super().__init__(db, Emprestimo)
    
    def buscar_por_usuario(self, usuario_id: int) -> List[Emprestimo]:
        """Busca todos os empréstimos de um usuário.
        
        Args:
            usuario_id: ID do usuário.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos do usuário.
        """
        return (
            self.db.query(Emprestimo)
            .filter(Emprestimo.usuario_id == usuario_id)
            .all()
        )
    
    def buscar_por_livro(self, livro_id: int) -> List[Emprestimo]:
        """Busca todos os empréstimos de um livro.
        
        Args:
            livro_id: ID do livro.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos do livro.
        """
        return (
            self.db.query(Emprestimo)
            .filter(Emprestimo.livro_id == livro_id)
            .all()
        )
    
    def buscar_emprestimos_ativos_usuario(self, usuario_id: int) -> List[Emprestimo]:
        """Busca empréstimos ativos (não devolvidos) de um usuário.
        
        Args:
            usuario_id: ID do usuário.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos ativos do usuário.
        """
        return (
            self.db.query(Emprestimo)
            .filter(
                and_(
                    Emprestimo.usuario_id == usuario_id,
                    Emprestimo.devolvido == False
                )
            )
            .all()
        )
    
    def contar_emprestimos_ativos_usuario(self, usuario_id: int) -> int:
        """Conta o número de empréstimos ativos de um usuário.
        
        Args:
            usuario_id: ID do usuário.
        
        Returns:
            int: Número de empréstimos ativos.
        """
        return (
            self.db.query(func.count(Emprestimo.id))
            .filter(
                and_(
                    Emprestimo.usuario_id == usuario_id,
                    Emprestimo.devolvido == False
                )
            )
            .scalar()
        )
    
    def buscar_emprestimos_vencidos(self, data_atual: date) -> List[Emprestimo]:
        """Busca empréstimos vencidos e não devolvidos até uma data.
        
        Args:
            data_atual: Data de referência para verificar vencimento.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos vencidos.
        """
        return (
            self.db.query(Emprestimo)
            .filter(
                and_(
                    Emprestimo.devolvido == False,
                    Emprestimo.data_prevista_devolucao < data_atual
                )
            )
            .all()
        )
    
    def buscar_por_periodo(
        self, data_inicio: date, data_fim: date
    ) -> List[Emprestimo]:
        """Busca empréstimos realizados em um período específico.
        
        Args:
            data_inicio: Data inicial do período.
            data_fim: Data final do período.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos realizados no período.
        """
        return (
            self.db.query(Emprestimo)
            .filter(
                and_(
                    Emprestimo.data_emprestimo >= data_inicio,
                    Emprestimo.data_emprestimo <= data_fim
                )
            )
            .all()
        )
