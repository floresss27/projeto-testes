"""Serviço de negócio para gerenciamento de livros."""

from typing import List, Optional
from sqlalchemy.orm import Session
from biblioteca.models.livro import Livro
from biblioteca.repositories.livro_repository import LivroRepository
from biblioteca.utils.exceptions import (
    LivroNaoEncontradoException,
    LivroIndisponivelException,
    ValidacaoException,
)
from biblioteca.utils.logger import setup_logger

logger = setup_logger(__name__)


class LivroService:
    """Serviço responsável pela lógica de negócio relacionada a livros.
    
    Esta classe implementa as regras de negócio para criação, atualização,
    busca e gerenciamento de disponibilidade de livros na biblioteca.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o serviço de livros.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        self.repository = LivroRepository(db)
        self.db = db
    
    def criar_livro(
        self,
        titulo: str,
        autor: str,
        isbn: str,
        ano_publicacao: int,
    ) -> Livro:
        """Cria um novo livro no sistema.
        
        Valida os dados de entrada e verifica se o ISBN já existe antes
        de criar o livro. O livro é criado como disponível por padrão.
        
        Args:
            titulo: Título do livro (não pode ser vazio).
            autor: Nome do autor do livro (não pode ser vazio).
            isbn: Código ISBN do livro (deve ser único).
            ano_publicacao: Ano de publicação (deve estar entre 0 e 3000).
        
        Returns:
            Livro: Instância do livro criado.
        
        Raises:
            ValidacaoException: Se os dados fornecidos forem inválidos ou
                se o ISBN já existir no sistema.
        """
        if not titulo or len(titulo.strip()) == 0:
            raise ValidacaoException("Título não pode ser vazio")
        
        if not autor or len(autor.strip()) == 0:
            raise ValidacaoException("Autor não pode ser vazio")
        
        if not isbn or len(isbn.strip()) == 0:
            raise ValidacaoException("ISBN não pode ser vazio")
        
        if ano_publicacao < 0 or ano_publicacao > 3000:
            raise ValidacaoException("Ano de publicação inválido")
        
        livro_existente = self.repository.buscar_por_isbn(isbn)
        if livro_existente:
            raise ValidacaoException(f"Livro com ISBN {isbn} já existe")
        
        logger.info(f"Criando livro: {titulo} - {autor}")
        return self.repository.create(
            titulo=titulo.strip(),
            autor=autor.strip(),
            isbn=isbn.strip(),
            ano_publicacao=ano_publicacao,
            disponivel=True,
        )
    
    def buscar_livro(self, livro_id: int) -> Livro:
        """Busca um livro pelo seu ID.
        
        Args:
            livro_id: ID do livro a ser buscado.
        
        Returns:
            Livro: Instância do livro encontrado.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
        """
        livro = self.repository.get_by_id(livro_id)
        if not livro:
            raise LivroNaoEncontradoException(f"Livro com ID {livro_id} não encontrado")
        return livro
    
    def listar_livros(self, skip: int = 0, limit: int = 100) -> List[Livro]:
        """Lista livros com paginação.
        
        Args:
            skip: Número de registros a pular (para paginação).
            limit: Número máximo de registros a retornar.
        
        Returns:
            List[Livro]: Lista de livros encontrados.
        """
        return self.repository.get_all(skip=skip, limit=limit)
    
    def atualizar_livro(
        self,
        livro_id: int,
        titulo: Optional[str] = None,
        autor: Optional[str] = None,
        ano_publicacao: Optional[int] = None,
    ) -> Livro:
        """Atualiza os dados de um livro existente.
        
        Permite atualizar parcialmente os dados do livro. Apenas os campos
        fornecidos serão atualizados.
        
        Args:
            livro_id: ID do livro a ser atualizado.
            titulo: Novo título do livro (opcional).
            autor: Novo autor do livro (opcional).
            ano_publicacao: Novo ano de publicação (opcional).
        
        Returns:
            Livro: Instância do livro atualizado.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
            ValidacaoException: Se os dados fornecidos forem inválidos.
        """
        livro = self.buscar_livro(livro_id)
        
        atualizacoes = {}
        if titulo is not None:
            if len(titulo.strip()) == 0:
                raise ValidacaoException("Título não pode ser vazio")
            atualizacoes["titulo"] = titulo.strip()
        
        if autor is not None:
            if len(autor.strip()) == 0:
                raise ValidacaoException("Autor não pode ser vazio")
            atualizacoes["autor"] = autor.strip()
        
        if ano_publicacao is not None:
            if ano_publicacao < 0 or ano_publicacao > 3000:
                raise ValidacaoException("Ano de publicação inválido")
            atualizacoes["ano_publicacao"] = ano_publicacao
        
        logger.info(f"Atualizando livro ID {livro_id}")
        livro_atualizado = self.repository.update(livro_id, **atualizacoes)
        return livro_atualizado
    
    def deletar_livro(self, livro_id: int) -> bool:
        """Deleta um livro do sistema.
        
        Args:
            livro_id: ID do livro a ser deletado.
        
        Returns:
            bool: True se o livro foi deletado com sucesso, False caso contrário.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
        """
        livro = self.buscar_livro(livro_id)
        logger.info(f"Deletando livro ID {livro_id}")
        return self.repository.delete(livro_id)
    
    def buscar_por_titulo(self, titulo: str) -> List[Livro]:
        """Busca livros por título (busca parcial, case-insensitive).
        
        Args:
            titulo: Termo a ser buscado no título.
        
        Returns:
            List[Livro]: Lista de livros cujo título contém o termo buscado.
        """
        return self.repository.buscar_por_titulo(titulo)
    
    def buscar_por_autor(self, autor: str) -> List[Livro]:
        """Busca livros por autor (busca parcial, case-insensitive).
        
        Args:
            autor: Termo a ser buscado no nome do autor.
        
        Returns:
            List[Livro]: Lista de livros cujo autor contém o termo buscado.
        """
        return self.repository.buscar_por_autor(autor)
    
    def buscar_por_termo(self, termo: str) -> List[Livro]:
        """Busca livros por título ou autor (busca parcial, case-insensitive).
        
        Args:
            termo: Termo a ser buscado no título ou no autor.
        
        Returns:
            List[Livro]: Lista de livros cujo título ou autor contém o termo buscado.
        """
        return self.repository.buscar_por_titulo_ou_autor(termo)
    
    def verificar_disponibilidade(self, livro_id: int) -> bool:
        """Verifica se um livro está disponível para empréstimo.
        
        Args:
            livro_id: ID do livro a ser verificado.
        
        Returns:
            bool: True se o livro está disponível, False caso contrário.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
        """
        livro = self.buscar_livro(livro_id)
        return livro.disponivel
    
    def marcar_como_indisponivel(self, livro_id: int) -> Livro:
        """Marca um livro como indisponível para empréstimo.
        
        Args:
            livro_id: ID do livro a ser marcado como indisponível.
        
        Returns:
            Livro: Instância do livro atualizado.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
            LivroIndisponivelException: Se o livro já estiver indisponível.
        """
        livro = self.buscar_livro(livro_id)
        if not livro.disponivel:
            raise LivroIndisponivelException(f"Livro ID {livro_id} já está indisponível")
        
        logger.info(f"Marcando livro ID {livro_id} como indisponível")
        return self.repository.update(livro_id, disponivel=False)
    
    def marcar_como_disponivel(self, livro_id: int) -> Livro:
        """Marca um livro como disponível para empréstimo.
        
        Args:
            livro_id: ID do livro a ser marcado como disponível.
        
        Returns:
            Livro: Instância do livro atualizado.
        
        Raises:
            LivroNaoEncontradoException: Se o livro não for encontrado.
        """
        livro = self.buscar_livro(livro_id)
        logger.info(f"Marcando livro ID {livro_id} como disponível")
        return self.repository.update(livro_id, disponivel=True)

