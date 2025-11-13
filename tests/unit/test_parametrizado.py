import pytest
from biblioteca.services.livro_service import LivroService
from biblioteca.utils.exceptions import ValidacaoException


@pytest.mark.unit
class TestParametrizado:
    
    @pytest.mark.parametrize("ano,esperado_erro", [
        (-100, True),
        (5000, True),
        (2025, False),
        (2023, False),
        (1900, False),
        (1500, False),
    ])
    def test_validacao_ano_publicacao(self, db, ano, esperado_erro):
        service = LivroService(db)
        
        if esperado_erro:
            with pytest.raises(ValidacaoException) as exc:
                service.criar_livro(
                    titulo="Teste",
                    autor="Autor",
                    isbn="978-1234567890",
                    ano_publicacao=ano,
                )
            assert "Ano de publicação inválido" in str(exc.value)
        else:
            livro = service.criar_livro(
                titulo="Teste",
                autor="Autor",
                isbn="978-1234567890",
                ano_publicacao=ano,
            )
            assert livro.ano_publicacao == ano

