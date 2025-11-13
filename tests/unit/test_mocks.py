
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import date
from biblioteca.services.emprestimo_service import EmprestimoService
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.utils.exceptions import LivroIndisponivelException, UsuarioInativoException


@pytest.mark.unit
class TestMocks:
    
    def test_mock_repository(self, db):
        service = LivroService(db)
        
        with patch.object(service.repository, 'buscar_por_isbn') as mock_buscar:
            mock_buscar.return_value = None
            
            livro = service.criar_livro(
                titulo="Teste",
                autor="Autor",
                isbn="978-1234567890",
                ano_publicacao=2023,
            )
            
            assert livro is not None
            mock_buscar.assert_called_once()
    
    def test_mock_verificar_disponibilidade(self, db):
        service = LivroService(db)
        livro = service.criar_livro(
            titulo="Teste",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        
        with patch.object(service, 'verificar_disponibilidade') as mock_verificar:
            mock_verificar.return_value = False
            
            resultado = service.verificar_disponibilidade(livro.id)
            assert resultado is False
    
    def test_stub_config(self, db):
        with patch('biblioteca.services.emprestimo_service.get_config') as mock_config:
            mock_config.return_value = {
                "biblioteca": {
                    "max_emprestimos": 5,
                    "dias_emprestimo": 10,
                    "multa_dia": 2.0
                }
            }
            
            service = EmprestimoService(db)
            assert service.max_emprestimos == 5
            assert service.dias_emprestimo == 10
            assert service.multa_dia == 2.0
    
    def test_mock_external_service(self, db):
        emprestimo_service = EmprestimoService(db)
        
        with patch.object(emprestimo_service, 'livro_service') as mock_livro_service:
            mock_livro_service.verificar_disponibilidade.return_value = False
            
            livro_service = LivroService(db)
            livro = livro_service.criar_livro(
                titulo="Teste",
                autor="Autor",
                isbn="978-1234567890",
                ano_publicacao=2023,
            )
            
            usuario_service = UsuarioService(db)
            usuario = usuario_service.criar_usuario(
                nome="Teste",
                email="teste@example.com",
                cpf="12345678901",
            )
            
            with pytest.raises(LivroIndisponivelException):
                emprestimo_service.criar_emprestimo(
                    livro_id=livro.id,
                    usuario_id=usuario.id,
                )
    
    def test_mock_file_operations(self):
        from biblioteca.utils.arquivo import exportar_livros_json
        
        livros = [
            {"titulo": "Livro 1", "autor": "Autor 1"},
            {"titulo": "Livro 2", "autor": "Autor 2"},
        ]
        
        with patch('biblioteca.utils.arquivo.Path') as mock_path, \
             patch('builtins.open', create=True) as mock_open:
            mock_path_instance = MagicMock()
            mock_path.return_value = mock_path_instance
            mock_path_instance.parent.mkdir = MagicMock()
            
            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            
            exportar_livros_json(livros, "/tmp/test.json")
            
            assert mock_open.called
            assert mock_file.write.called
    
    def test_mock_database_session(self, db):
        mock_db = Mock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        service = LivroService(db)
        with patch.object(service, 'repository') as mock_repo:
            mock_repo.get_by_id.return_value = None
            
            with pytest.raises(Exception):
                service.buscar_livro(999)

