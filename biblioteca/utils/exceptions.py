"""Exceções personalizadas do sistema de biblioteca."""


class BibliotecaException(Exception):
    """Exceção base para todos os erros do sistema de biblioteca.
    
    Todas as exceções específicas do sistema herdam desta classe,
    permitindo tratamento genérico de erros.
    
    Attributes:
        message: Mensagem de erro descritiva.
    """
    
    def __init__(self, message: str) -> None:
        """Inicializa a exceção com uma mensagem.
        
        Args:
            message: Mensagem de erro descritiva.
        """
        self.message = message
        super().__init__(self.message)


class LivroNaoEncontradoException(BibliotecaException):
    """Exceção lançada quando um livro não é encontrado no sistema."""
    pass


class LivroIndisponivelException(BibliotecaException):
    """Exceção lançada quando um livro não está disponível para empréstimo."""
    pass


class UsuarioNaoEncontradoException(BibliotecaException):
    """Exceção lançada quando um usuário não é encontrado no sistema."""
    pass


class UsuarioInativoException(BibliotecaException):
    """Exceção lançada quando uma operação é tentada com um usuário inativo."""
    pass


class LimiteEmprestimosException(BibliotecaException):
    """Exceção lançada quando o usuário atingiu o limite de empréstimos ativos."""
    pass


class EmprestimoNaoEncontradoException(BibliotecaException):
    """Exceção lançada quando um empréstimo não é encontrado no sistema."""
    pass


class EmprestimoJaDevolvidoException(BibliotecaException):
    """Exceção lançada ao tentar devolver um empréstimo já devolvido."""
    pass


class ValidacaoException(BibliotecaException):
    """Exceção lançada quando há erro de validação de dados de entrada."""
    pass


class ArquivoException(BibliotecaException):
    """Exceção lançada quando há erro na manipulação de arquivos."""
    pass
