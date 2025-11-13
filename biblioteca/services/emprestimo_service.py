"""Serviço de negócio para gerenciamento de empréstimos."""

from datetime import date, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from biblioteca.models.emprestimo import Emprestimo
from biblioteca.repositories.emprestimo_repository import EmprestimoRepository
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.utils.exceptions import (
    EmprestimoNaoEncontradoException,
    EmprestimoJaDevolvidoException,
    LivroIndisponivelException,
    LimiteEmprestimosException,
    UsuarioInativoException,
    ValidacaoException,
)
from biblioteca.utils.config import get_config
from biblioteca.utils.logger import setup_logger

logger = setup_logger(__name__)


class EmprestimoService:
    """Serviço responsável pela lógica de negócio relacionada a empréstimos.
    
    Esta classe implementa as regras de negócio para criação, devolução,
    renovação e gerenciamento de empréstimos, incluindo cálculo de multas
    e validação de limites.
    """
    
    def __init__(self, db: Session) -> None:
        """Inicializa o serviço de empréstimos.
        
        Carrega as configurações do sistema (limite de empréstimos,
        dias de empréstimo, valor da multa por dia).
        
        Args:
            db: Sessão do banco de dados SQLAlchemy.
        """
        self.repository = EmprestimoRepository(db)
        self.livro_service = LivroService(db)
        self.usuario_service = UsuarioService(db)
        self.db = db
        self.config = get_config()
        self.max_emprestimos = self.config.get("biblioteca", {}).get("max_emprestimos", 3)
        self.dias_emprestimo = self.config.get("biblioteca", {}).get("dias_emprestimo", 14)
        self.multa_dia = self.config.get("biblioteca", {}).get("multa_dia", 1.5)
    
    def criar_emprestimo(
        self,
        livro_id: int,
        usuario_id: int,
        data_emprestimo: Optional[date] = None,
    ) -> Emprestimo:
        """Cria um novo empréstimo no sistema.
        
        Valida se o usuário está ativo, se o livro está disponível,
        se o usuário não excedeu o limite de empréstimos ativos e se
        não possui empréstimos vencidos com multa pendente.
        
        Args:
            livro_id: ID do livro a ser emprestado.
            usuario_id: ID do usuário que está realizando o empréstimo.
            data_emprestimo: Data do empréstimo (padrão: data atual).
        
        Returns:
            Emprestimo: Instância do empréstimo criado.
        
        Raises:
            UsuarioInativoException: Se o usuário estiver inativo.
            LivroIndisponivelException: Se o livro não estiver disponível.
            LimiteEmprestimosException: Se o usuário exceder o limite de
                empréstimos ativos ou possuir empréstimos vencidos.
        """
        usuario = self.usuario_service.buscar_usuario_ativo(usuario_id)
        if not self.livro_service.verificar_disponibilidade(livro_id):
            raise LivroIndisponivelException(f"Livro ID {livro_id} não está disponível")
        emprestimos_ativos = self.repository.contar_emprestimos_ativos_usuario(usuario_id)
        if emprestimos_ativos >= self.max_emprestimos:
            raise LimiteEmprestimosException(
                f"Usuário atingiu o limite de {self.max_emprestimos} empréstimos ativos"
            )
        
        data_atual = data_emprestimo or date.today()
        emprestimos_vencidos = self.repository.buscar_emprestimos_vencidos(data_atual)
        emprestimos_vencidos_usuario = [
            e for e in emprestimos_vencidos if e.usuario_id == usuario_id
        ]
        
        if emprestimos_vencidos_usuario:
            total_multa = sum(e.multa for e in emprestimos_vencidos_usuario)
            raise LimiteEmprestimosException(
                f"Usuário possui {len(emprestimos_vencidos_usuario)} empréstimo(s) vencido(s) "
                f"com multa total de R$ {total_multa:.2f}. Devolva os empréstimos antes de criar novos."
            )
        
        data_prevista = data_atual + timedelta(days=self.dias_emprestimo)

        self.livro_service.marcar_como_indisponivel(livro_id)
        
        logger.info(
            f"Criando empréstimo: Livro ID {livro_id}, Usuário ID {usuario_id}, "
            f"Data prevista: {data_prevista}"
        )
        
        return self.repository.create(
            livro_id=livro_id,
            usuario_id=usuario_id,
            data_emprestimo=data_atual,
            data_prevista_devolucao=data_prevista,
            devolvido=False,
            multa=0.0,
        )
    
    def devolver_emprestimo(
        self,
        emprestimo_id: int,
        data_devolucao: Optional[date] = None,
    ) -> Emprestimo:
        """Devolve um empréstimo e calcula a multa se houver atraso.
        
        Calcula a multa baseada nos dias de atraso e marca o livro
        como disponível novamente.
        
        Args:
            emprestimo_id: ID do empréstimo a ser devolvido.
            data_devolucao: Data da devolução (padrão: data atual).
        
        Returns:
            Emprestimo: Instância do empréstimo atualizado.
        
        Raises:
            EmprestimoNaoEncontradoException: Se o empréstimo não for encontrado.
            EmprestimoJaDevolvidoException: Se o empréstimo já foi devolvido.
        """
        emprestimo = self.buscar_emprestimo(emprestimo_id)
        
        if emprestimo.devolvido:
            raise EmprestimoJaDevolvidoException(
                f"Empréstimo ID {emprestimo_id} já foi devolvido"
            )
        
        data_atual = data_devolucao or date.today()
        
        multa = 0.0
        if data_atual > emprestimo.data_prevista_devolucao:
            dias_atraso = (data_atual - emprestimo.data_prevista_devolucao).days
            multa = dias_atraso * self.multa_dia
        
        self.livro_service.marcar_como_disponivel(emprestimo.livro_id)
        
        logger.info(
            f"Devolvendo empréstimo ID {emprestimo_id}, "
            f"multa: R$ {multa:.2f}"
        )
        
        return self.repository.update(
            emprestimo_id,
            devolvido=True,
            data_devolucao=data_atual,
            multa=multa,
        )
    
    def buscar_emprestimo(self, emprestimo_id: int) -> Emprestimo:
        """Busca um empréstimo pelo seu ID.
        
        Args:
            emprestimo_id: ID do empréstimo a ser buscado.
        
        Returns:
            Emprestimo: Instância do empréstimo encontrado.
        
        Raises:
            EmprestimoNaoEncontradoException: Se o empréstimo não for encontrado.
        """
        emprestimo = self.repository.get_by_id(emprestimo_id)
        if not emprestimo:
            raise EmprestimoNaoEncontradoException(
                f"Empréstimo com ID {emprestimo_id} não encontrado"
            )
        return emprestimo
    
    def listar_emprestimos(
        self,
        skip: int = 0,
        limit: int = 100,
        devolvido: Optional[bool] = None,
    ) -> List[Emprestimo]:
        """Lista empréstimos com paginação e filtro opcional.
        
        Args:
            skip: Número de registros a pular (para paginação).
            limit: Número máximo de registros a retornar.
            devolvido: Filtro por status de devolução (True/False/None para todos).
        
        Returns:
            List[Emprestimo]: Lista de empréstimos encontrados.
        """
        if devolvido is not None:
            return self.repository.find_by(devolvido=devolvido)[skip:skip+limit]
        return self.repository.get_all(skip=skip, limit=limit)
    
    def buscar_emprestimos_usuario(
        self,
        usuario_id: int,
        apenas_ativos: bool = False,
    ) -> List[Emprestimo]:
        """Busca empréstimos de um usuário específico.
        
        Args:
            usuario_id: ID do usuário.
            apenas_ativos: Se True, retorna apenas empréstimos não devolvidos.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos do usuário.
        """
        if apenas_ativos:
            return self.repository.buscar_emprestimos_ativos_usuario(usuario_id)
        return self.repository.buscar_por_usuario(usuario_id)
    
    def buscar_emprestimos_vencidos(self) -> List[Emprestimo]:
        """Busca todos os empréstimos vencidos e não devolvidos.
        
        Returns:
            List[Emprestimo]: Lista de empréstimos vencidos.
        """
        return self.repository.buscar_emprestimos_vencidos(date.today())
    
    def calcular_multa_total_usuario(self, usuario_id: int) -> float:
        """Calcula o valor total da multa pendente de um usuário.
        
        Calcula a multa baseada nos dias de atraso dos empréstimos vencidos
        que ainda não foram devolvidos.
        
        Args:
            usuario_id: ID do usuário.
        
        Returns:
            float: Valor total da multa pendente.
        """
        emprestimos_vencidos = self.repository.buscar_emprestimos_vencidos(date.today())
        emprestimos_usuario = [
            e for e in emprestimos_vencidos if e.usuario_id == usuario_id
        ]
        
        multa_total = 0.0
        for emprestimo in emprestimos_usuario:
            dias_atraso = (date.today() - emprestimo.data_prevista_devolucao).days
            multa = dias_atraso * self.multa_dia
            multa_total += multa
        
        return multa_total
    
    def renovar_emprestimo(
        self,
        emprestimo_id: int,
        dias_adicionais: Optional[int] = None,
    ) -> Emprestimo:
        """Renova um empréstimo estendendo a data de devolução.
        
        Não permite renovação de empréstimos já devolvidos ou vencidos
        com multa pendente.
        
        Args:
            emprestimo_id: ID do empréstimo a ser renovado.
            dias_adicionais: Número de dias a adicionar à data prevista
                (padrão: dias_emprestimo configurado).
        
        Returns:
            Emprestimo: Instância do empréstimo atualizado.
        
        Raises:
            EmprestimoNaoEncontradoException: Se o empréstimo não for encontrado.
            EmprestimoJaDevolvidoException: Se o empréstimo já foi devolvido.
            ValidacaoException: Se o empréstimo estiver vencido com multa pendente.
        """
        emprestimo = self.buscar_emprestimo(emprestimo_id)
        
        if emprestimo.devolvido:
            raise EmprestimoJaDevolvidoException(
                f"Empréstimo ID {emprestimo_id} já foi devolvido"
            )
        
        if date.today() > emprestimo.data_prevista_devolucao:
            dias_atraso = (date.today() - emprestimo.data_prevista_devolucao).days
            multa = dias_atraso * self.multa_dia
            raise ValidacaoException(
                f"Empréstimo vencido com {dias_atraso} dias de atraso. "
                f"Multa de R$ {multa:.2f} deve ser paga antes de renovar."
            )
        
        dias = dias_adicionais or self.dias_emprestimo
        nova_data = emprestimo.data_prevista_devolucao + timedelta(days=dias)
        
        logger.info(
            f"Renovando empréstimo ID {emprestimo_id}, "
            f"nova data prevista: {nova_data}"
        )
        
        return self.repository.update(
            emprestimo_id,
            data_prevista_devolucao=nova_data,
        )
