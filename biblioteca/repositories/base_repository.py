"""Repositório base genérico para acesso a dados."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Type, List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Repositório base genérico que implementa operações CRUD básicas.
    
    Esta classe fornece métodos genéricos para criar, ler, atualizar e
    deletar entidades no banco de dados, seguindo o padrão Repository.
    
    Args:
        T: Tipo genérico da entidade gerenciada pelo repositório.
    """
    
    def __init__(self, db: Session, model: Type[T]) -> None:
        """Inicializa o repositório base.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
            model: Classe do modelo SQLAlchemy a ser gerenciada.
        """
        self.db = db
        self.model = model
    
    def create(self, **kwargs: Any) -> T:
        """Cria uma nova instância da entidade no banco de dados.
        
        Args:
            **kwargs: Atributos da entidade a serem criados.
        
        Returns:
            T: Instância da entidade criada.
        """
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance
    
    def get_by_id(self, id: int) -> Optional[T]:
        """Busca uma entidade pelo seu ID.
        
        Args:
            id: ID da entidade a ser buscada.
        
        Returns:
            Optional[T]: Instância da entidade encontrada ou None.
        """
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Lista todas as entidades com paginação.
        
        Args:
            skip: Número de registros a pular (para paginação).
            limit: Número máximo de registros a retornar.
        
        Returns:
            List[T]: Lista de entidades encontradas.
        """
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def update(self, id: int, **kwargs: Any) -> Optional[T]:
        """Atualiza uma entidade existente no banco de dados.
        
        Args:
            id: ID da entidade a ser atualizada.
            **kwargs: Atributos a serem atualizados.
        
        Returns:
            Optional[T]: Instância da entidade atualizada ou None se não encontrada.
        """
        instance = self.get_by_id(id)
        if instance:
            for key, value in kwargs.items():
                setattr(instance, key, value)
            self.db.commit()
            self.db.refresh(instance)
        return instance
    
    def delete(self, id: int) -> bool:
        """Deleta uma entidade do banco de dados.
        
        Args:
            id: ID da entidade a ser deletada.
        
        Returns:
            bool: True se a entidade foi deletada, False caso contrário.
        """
        instance = self.get_by_id(id)
        if instance:
            self.db.delete(instance)
            self.db.commit()
            return True
        return False
    
    def count(self) -> int:
        """Conta o número total de entidades no banco de dados.
        
        Returns:
            int: Número total de entidades.
        """
        return self.db.query(self.model).count()
    
    def find_by(self, **filters: Any) -> List[T]:
        """Busca entidades que correspondem aos filtros fornecidos.
        
        Args:
            **filters: Filtros a serem aplicados (nome_atributo=valor).
        
        Returns:
            List[T]: Lista de entidades que correspondem aos filtros.
        """
        query = self.db.query(self.model)
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.all()
    
    def find_one_by(self, **filters: Any) -> Optional[T]:
        """Busca uma única entidade que corresponde aos filtros fornecidos.
        
        Args:
            **filters: Filtros a serem aplicados (nome_atributo=valor).
        
        Returns:
            Optional[T]: Primeira entidade encontrada ou None.
        """
        query = self.db.query(self.model)
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.first()
