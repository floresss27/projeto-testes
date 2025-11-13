"""Repositório para acesso a dados de usuários."""

from typing import List, Optional
from sqlalchemy.orm import Session
from biblioteca.models.usuario import Usuario
from biblioteca.repositories.base_repository import BaseRepository


class UsuarioRepository(BaseRepository[Usuario]):
    """Repositório para operações de acesso a dados relacionadas a usuários.
    
    Estende o BaseRepository com métodos específicos para busca de usuários
    por email, CPF, nome e status de ativação.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o repositório de usuários.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        super().__init__(db, Usuario)
    
    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        """Busca um usuário pelo seu email.
        
        Args:
            email: Email do usuário.
        
        Returns:
            Optional[Usuario]: Usuário encontrado ou None se não existir.
        """
        return self.db.query(Usuario).filter(Usuario.email == email).first()
    
    def buscar_por_cpf(self, cpf: str) -> Optional[Usuario]:
        """Busca um usuário pelo seu CPF.
        
        Args:
            cpf: CPF do usuário.
        
        Returns:
            Optional[Usuario]: Usuário encontrado ou None se não existir.
        """
        return self.db.query(Usuario).filter(Usuario.cpf == cpf).first()
    
    def buscar_por_nome(self, nome: str) -> List[Usuario]:
        """Busca usuários por nome (busca parcial, case-insensitive).
        
        Args:
            nome: Termo a ser buscado no nome.
        
        Returns:
            List[Usuario]: Lista de usuários cujo nome contém o termo buscado.
        """
        return (
            self.db.query(Usuario)
            .filter(Usuario.nome.ilike(f"%{nome}%"))
            .all()
        )
    
    def buscar_ativos(self) -> List[Usuario]:
        """Busca todos os usuários ativos no sistema.
        
        Returns:
            List[Usuario]: Lista de usuários ativos.
        """
        return self.db.query(Usuario).filter(Usuario.ativo == True).all()
