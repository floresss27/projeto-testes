
import pytest
from biblioteca.utils.exceptions import (
    BibliotecaException,
    LivroNaoEncontradoException,
    LivroIndisponivelException,
    UsuarioNaoEncontradoException,
    UsuarioInativoException,
    LimiteEmprestimosException,
    EmprestimoNaoEncontradoException,
    EmprestimoJaDevolvidoException,
    ValidacaoException,
    ArquivoException,
)


@pytest.mark.unit
class TestExceptions:
    
    def test_biblioteca_exception(self):
        exc = BibliotecaException("Erro teste")
        assert str(exc) == "Erro teste"
        assert exc.message == "Erro teste"
    
    def test_livro_nao_encontrado_exception(self):
        exc = LivroNaoEncontradoException("Livro não encontrado")
        assert isinstance(exc, BibliotecaException)
        assert "Livro" in str(exc)
    
    def test_livro_indisponivel_exception(self):
        exc = LivroIndisponivelException("Livro indisponível")
        assert isinstance(exc, BibliotecaException)
    
    def test_usuario_nao_encontrado_exception(self):
        exc = UsuarioNaoEncontradoException("Usuário não encontrado")
        assert isinstance(exc, BibliotecaException)
    
    def test_usuario_inativo_exception(self):
        exc = UsuarioInativoException("Usuário inativo")
        assert isinstance(exc, BibliotecaException)
    
    def test_limite_emprestimos_exception(self):
        exc = LimiteEmprestimosException("Limite atingido")
        assert isinstance(exc, BibliotecaException)
    
    def test_emprestimo_nao_encontrado_exception(self):
        exc = EmprestimoNaoEncontradoException("Empréstimo não encontrado")
        assert isinstance(exc, BibliotecaException)
    
    def test_emprestimo_ja_devolvido_exception(self):
        exc = EmprestimoJaDevolvidoException("Já devolvido")
        assert isinstance(exc, BibliotecaException)
    
    def test_validacao_exception(self):
        exc = ValidacaoException("Dados inválidos")
        assert isinstance(exc, BibliotecaException)
    
    def test_arquivo_exception(self):
        exc = ArquivoException("Erro ao ler arquivo")
        assert isinstance(exc, BibliotecaException)

