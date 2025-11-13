"""Serviço de negócio para gerenciamento de usuários."""

import re
from typing import List, Optional
from sqlalchemy.orm import Session
from biblioteca.models.usuario import Usuario
from biblioteca.repositories.usuario_repository import UsuarioRepository
from biblioteca.utils.exceptions import (
    UsuarioNaoEncontradoException,
    UsuarioInativoException,
    ValidacaoException,
)
from biblioteca.utils.logger import setup_logger

logger = setup_logger(__name__)


class UsuarioService:
    """Serviço responsável pela lógica de negócio relacionada a usuários.
    
    Esta classe implementa as regras de negócio para criação, atualização,
    busca e gerenciamento de status de usuários da biblioteca, incluindo
    validação de CPF e email.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o serviço de usuários.
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        self.repository = UsuarioRepository(db)
        self.db = db
    
    def _validar_cpf(self, cpf: str) -> bool:
        """Valida o formato de um CPF.
        
        Verifica se o CPF possui 11 dígitos numéricos e não é uma sequência
        repetida (ex: 11111111111).
        
        Args:
            cpf: CPF a ser validado (pode conter caracteres não numéricos).
        
        Returns:
            bool: True se o CPF é válido, False caso contrário.
        """
        cpf_limpo = re.sub(r"[^0-9]", "", cpf)
        if len(cpf_limpo) != 11:
            return False
        
        if cpf_limpo == cpf_limpo[0] * 11:
            return False
        
        return True
    
    def _validar_email(self, email: str) -> bool:
        """Valida o formato de um email.
        
        Args:
            email: Email a ser validado.
        
        Returns:
            bool: True se o email é válido, False caso contrário.
        """
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email))
    
    def criar_usuario(
        self,
        nome: str,
        email: str,
        cpf: str,
    ) -> Usuario:
        """Cria um novo usuário no sistema.
        
        Valida os dados de entrada (nome, email, CPF) e verifica se o email
        ou CPF já existem antes de criar o usuário. O usuário é criado como
        ativo por padrão.
        
        Args:
            nome: Nome completo do usuário (mínimo 3 caracteres).
            email: Email do usuário (deve ser único e válido).
            cpf: CPF do usuário (deve ser único e válido).
        
        Returns:
            Usuario: Instância do usuário criado.
        
        Raises:
            ValidacaoException: Se os dados fornecidos forem inválidos ou
                se o email/CPF já existirem no sistema.
        """
        if not nome or len(nome.strip()) < 3:
            raise ValidacaoException("Nome deve ter pelo menos 3 caracteres")
        
        if not self._validar_email(email):
            raise ValidacaoException("Email inválido")
        
        if not self._validar_cpf(cpf):
            raise ValidacaoException("CPF inválido")
        
        usuario_existente = self.repository.buscar_por_email(email)
        if usuario_existente:
            raise ValidacaoException(f"Usuário com email {email} já existe")
        
        usuario_existente = self.repository.buscar_por_cpf(cpf)
        if usuario_existente:
            raise ValidacaoException(f"Usuário com CPF {cpf} já existe")
        
        logger.info(f"Criando usuário: {nome} - {email}")
        return self.repository.create(
            nome=nome.strip(),
            email=email.strip().lower(),
            cpf=cpf.strip(),
            ativo=True,
        )
    
    def buscar_usuario(self, usuario_id: int) -> Usuario:
        """Busca um usuário pelo seu ID.
        
        Args:
            usuario_id: ID do usuário a ser buscado.
        
        Returns:
            Usuario: Instância do usuário encontrado.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
        """
        usuario = self.repository.get_by_id(usuario_id)
        if not usuario:
            raise UsuarioNaoEncontradoException(
                f"Usuário com ID {usuario_id} não encontrado"
            )
        return usuario
    
    def buscar_usuario_ativo(self, usuario_id: int) -> Usuario:
        """Busca um usuário ativo pelo seu ID.
        
        Args:
            usuario_id: ID do usuário a ser buscado.
        
        Returns:
            Usuario: Instância do usuário ativo encontrado.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
            UsuarioInativoException: Se o usuário estiver inativo.
        """
        usuario = self.buscar_usuario(usuario_id)
        if not usuario.ativo:
            raise UsuarioInativoException(f"Usuário ID {usuario_id} está inativo")
        return usuario
    
    def listar_usuarios(self, skip: int = 0, limit: int = 100) -> List[Usuario]:
        """Lista usuários com paginação.
        
        Args:
            skip: Número de registros a pular (para paginação).
            limit: Número máximo de registros a retornar.
        
        Returns:
            List[Usuario]: Lista de usuários encontrados.
        """
        return self.repository.get_all(skip=skip, limit=limit)
    
    def atualizar_usuario(
        self,
        usuario_id: int,
        nome: Optional[str] = None,
        email: Optional[str] = None,
    ) -> Usuario:
        """Atualiza os dados de um usuário existente.
        
        Permite atualizar parcialmente os dados do usuário. Apenas os campos
        fornecidos serão atualizados. O email deve ser único no sistema.
        
        Args:
            usuario_id: ID do usuário a ser atualizado.
            nome: Novo nome do usuário (opcional, mínimo 3 caracteres).
            email: Novo email do usuário (opcional, deve ser único e válido).
        
        Returns:
            Usuario: Instância do usuário atualizado.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
            ValidacaoException: Se os dados fornecidos forem inválidos ou
                se o email já estiver em uso por outro usuário.
        """
        usuario = self.buscar_usuario(usuario_id)
        
        atualizacoes = {}
        if nome is not None:
            if len(nome.strip()) < 3:
                raise ValidacaoException("Nome deve ter pelo menos 3 caracteres")
            atualizacoes["nome"] = nome.strip()
        
        if email is not None:
            if not self._validar_email(email):
                raise ValidacaoException("Email inválido")
            
            usuario_existente = self.repository.buscar_por_email(email)
            if usuario_existente and usuario_existente.id != usuario_id:
                raise ValidacaoException(f"Email {email} já está em uso")
            
            atualizacoes["email"] = email.strip().lower()
        
        logger.info(f"Atualizando usuário ID {usuario_id}")
        usuario_atualizado = self.repository.update(usuario_id, **atualizacoes)
        return usuario_atualizado
    
    def deletar_usuario(self, usuario_id: int) -> bool:
        """Deleta um usuário do sistema.
        
        Args:
            usuario_id: ID do usuário a ser deletado.
        
        Returns:
            bool: True se o usuário foi deletado com sucesso, False caso contrário.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
        """
        usuario = self.buscar_usuario(usuario_id)
        logger.info(f"Deletando usuário ID {usuario_id}")
        return self.repository.delete(usuario_id)
    
    def desativar_usuario(self, usuario_id: int) -> Usuario:
        """Desativa um usuário no sistema.
        
        Usuários desativados não podem realizar empréstimos.
        
        Args:
            usuario_id: ID do usuário a ser desativado.
        
        Returns:
            Usuario: Instância do usuário atualizado.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
        """
        usuario = self.buscar_usuario(usuario_id)
        logger.info(f"Desativando usuário ID {usuario_id}")
        return self.repository.update(usuario_id, ativo=False)
    
    def ativar_usuario(self, usuario_id: int) -> Usuario:
        """Ativa um usuário no sistema.
        
        Args:
            usuario_id: ID do usuário a ser ativado.
        
        Returns:
            Usuario: Instância do usuário atualizado.
        
        Raises:
            UsuarioNaoEncontradoException: Se o usuário não for encontrado.
        """
        usuario = self.buscar_usuario(usuario_id)
        logger.info(f"Ativando usuário ID {usuario_id}")
        return self.repository.update(usuario_id, ativo=True)
    
    def buscar_por_nome(self, nome: str) -> List[Usuario]:
        """Busca usuários por nome (busca parcial, case-insensitive).
        
        Args:
            nome: Termo a ser buscado no nome.
        
        Returns:
            List[Usuario]: Lista de usuários cujo nome contém o termo buscado.
        """
        return self.repository.buscar_por_nome(nome)
    
    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        """Busca um usuário por email.
        
        Args:
            email: Email do usuário a ser buscado.
        
        Returns:
            Optional[Usuario]: Instância do usuário encontrado ou None se não encontrado.
        """
        return self.repository.buscar_por_email(email)
