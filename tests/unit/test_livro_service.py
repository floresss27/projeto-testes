
import pytest
from biblioteca.services.livro_service import LivroService
from biblioteca.utils.exceptions import (
    LivroNaoEncontradoException,
    LivroIndisponivelException,
    ValidacaoException,
)


@pytest.mark.unit
class TestLivroService:
    
    def test_criar_livro_sucesso(self, db):
        service = LivroService(db)
        livro = service.criar_livro(
            titulo="Python Avançado",
            autor="João Silva",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        
        assert livro.id is not None
        assert livro.titulo == "Python Avançado"
        assert livro.autor == "João Silva"
        assert livro.isbn == "978-1234567890"
        assert livro.ano_publicacao == 2023
        assert livro.disponivel is True
    
    def test_criar_livro_titulo_vazio(self, db):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="",
                autor="João Silva",
                isbn="978-1234567890",
                ano_publicacao=2023,
            )
        assert "Título não pode ser vazio" in str(exc.value)
    
    def test_criar_livro_autor_vazio(self, db):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="Python",
                autor="",
                isbn="978-1234567890",
                ano_publicacao=2023,
            )
        assert "Autor não pode ser vazio" in str(exc.value)
    
    def test_criar_livro_isbn_vazio(self, db):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="Python",
                autor="João Silva",
                isbn="",
                ano_publicacao=2023,
            )
        assert "ISBN não pode ser vazio" in str(exc.value)
    
    def test_criar_livro_ano_invalido_negativo(self, db):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="Python",
                autor="João Silva",
                isbn="978-1234567890",
                ano_publicacao=-100,
            )
        assert "Ano de publicação inválido" in str(exc.value)
    
    def test_criar_livro_ano_invalido_muito_alto(self, db):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="Python",
                autor="João Silva",
                isbn="978-1234567890",
                ano_publicacao=5000,
            )
        assert "Ano de publicação inválido" in str(exc.value)
    
    def test_criar_livro_isbn_duplicado(self, db):
        service = LivroService(db)
        service.criar_livro(
            titulo="Livro 1",
            autor="Autor 1",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        
        with pytest.raises(ValidacaoException) as exc:
            service.criar_livro(
                titulo="Livro 2",
                autor="Autor 2",
                isbn="978-1234567890",
                ano_publicacao=2024,
            )
        assert "já existe" in str(exc.value)
    
    def test_buscar_livro_existente(self, db, livro):
        service = LivroService(db)
        livro_encontrado = service.buscar_livro(livro.id)
        
        assert livro_encontrado.id == livro.id
        assert livro_encontrado.titulo == livro.titulo
    
    def test_buscar_livro_inexistente(self, db):
        service = LivroService(db)
        with pytest.raises(LivroNaoEncontradoException) as exc:
            service.buscar_livro(999)
        assert "não encontrado" in str(exc.value)
    
    def test_listar_livros(self, db, livros_multiplos):
        service = LivroService(db)
        livros = service.listar_livros()
        
        assert len(livros) >= 5
    
    def test_atualizar_livro_sucesso(self, db, livro):
        service = LivroService(db)
        livro_atualizado = service.atualizar_livro(
            livro_id=livro.id,
            titulo="Novo Título",
        )
        
        assert livro_atualizado.titulo == "Novo Título"
        assert livro_atualizado.id == livro.id
    
    def test_atualizar_livro_titulo_vazio(self, db, livro):
        service = LivroService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.atualizar_livro(
                livro_id=livro.id,
                titulo="",
            )
        assert "Título não pode ser vazio" in str(exc.value)
    
    def test_deletar_livro_sucesso(self, db, livro):
        service = LivroService(db)
        resultado = service.deletar_livro(livro.id)
        
        assert resultado is True
        
        with pytest.raises(LivroNaoEncontradoException):
            service.buscar_livro(livro.id)
    
    def test_buscar_por_titulo(self, db):
        service = LivroService(db)
        service.criar_livro(
            titulo="Python para Iniciantes",
            autor="Autor",
            isbn="978-1111111111",
            ano_publicacao=2023,
        )
        
        livros = service.buscar_por_titulo("Python")
        assert len(livros) >= 1
        assert "Python" in livros[0].titulo
    
    def test_buscar_por_autor(self, db):
        service = LivroService(db)
        service.criar_livro(
            titulo="Título",
            autor="João Silva",
            isbn="978-2222222222",
            ano_publicacao=2023,
        )
        
        livros = service.buscar_por_autor("João")
        assert len(livros) >= 1
        assert "João" in livros[0].autor
    
    def test_buscar_por_termo(self, db):
        service = LivroService(db)
        service.criar_livro(
            titulo="Python Avançado",
            autor="João Silva",
            isbn="978-3333333333",
            ano_publicacao=2023,
        )
        
        livros = service.buscar_por_termo("Python")
        assert len(livros) >= 1
    
    def test_verificar_disponibilidade_livro_disponivel(self, db, livro):
        service = LivroService(db)
        assert service.verificar_disponibilidade(livro.id) is True
    
    def test_marcar_como_indisponivel(self, db, livro):
        service = LivroService(db)
        livro_atualizado = service.marcar_como_indisponivel(livro.id)
        
        assert livro_atualizado.disponivel is False
    
    def test_marcar_como_indisponivel_ja_indisponivel(self, db, livro):
        service = LivroService(db)
        service.marcar_como_indisponivel(livro.id)
        
        with pytest.raises(LivroIndisponivelException) as exc:
            service.marcar_como_indisponivel(livro.id)
        assert "já está indisponível" in str(exc.value)
    
    def test_marcar_como_disponivel(self, db, livro):
        service = LivroService(db)
        service.marcar_como_indisponivel(livro.id)
        livro_atualizado = service.marcar_como_disponivel(livro.id)
        
        assert livro_atualizado.disponivel is True

