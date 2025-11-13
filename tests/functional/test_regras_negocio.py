import pytest
from datetime import date, timedelta
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.services.emprestimo_service import EmprestimoService


@pytest.mark.functional
class TestRegrasNegocio:
    
    def test_regra_negocio_limite_emprestimos(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        usuario = usuario_service.criar_usuario(
            nome="João",
            email="joao@example.com",
            cpf="12345678901",
        )

        livros = []
        for i in range(4):
            livro = livro_service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-111111111{i}",
                ano_publicacao=2023,
            )
            livros.append(livro)
        
        for i in range(3):
            emprestimo = emprestimo_service.criar_emprestimo(
                livro_id=livros[i].id,
                usuario_id=usuario.id,
            )
            assert emprestimo.id is not None
        
        with pytest.raises(Exception) as exc:
            emprestimo_service.criar_emprestimo(
                livro_id=livros[3].id,
                usuario_id=usuario.id,
            )
        assert "limite" in str(exc.value).lower()
    
    def test_regra_negocio_livro_indisponivel_nao_empresta(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        usuario = usuario_service.criar_usuario(
            nome="Maria",
            email="maria@example.com",
            cpf="12345678901",
        )
        
        livro_service.marcar_como_indisponivel(livro.id)
        
        with pytest.raises(Exception):
            emprestimo_service.criar_emprestimo(
                livro_id=livro.id,
                usuario_id=usuario.id,
            )
    
    def test_regra_negocio_calculo_multa(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        usuario = usuario_service.criar_usuario(
            nome="João",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo = emprestimo_service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        emprestimo_devolvido = emprestimo_service.devolver_emprestimo(emprestimo.id)
        
        assert emprestimo_devolvido.multa > 0
    
    def test_regra_negocio_usuario_inativo_nao_empresta(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        usuario = usuario_service.criar_usuario(
            nome="Maria",
            email="maria@example.com",
            cpf="12345678901",
        )
        
        usuario_service.desativar_usuario(usuario.id)
        
        with pytest.raises(Exception) as exc:
            emprestimo_service.criar_emprestimo(
                livro_id=livro.id,
                usuario_id=usuario.id,
            )
        assert "inativo" in str(exc.value).lower()
    
    def test_regra_negocio_livro_disponivel_apos_devolucao(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        usuario = usuario_service.criar_usuario(
            nome="João",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        emprestimo = emprestimo_service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
        )
        
        livro_apos_emprestimo = livro_service.buscar_livro(livro.id)
        assert livro_apos_emprestimo.disponivel is False
        
        emprestimo_service.devolver_emprestimo(emprestimo.id)
        
        livro_apos_devolucao = livro_service.buscar_livro(livro.id)
        assert livro_apos_devolucao.disponivel is True
    
    def test_regra_negocio_emprestimo_vencido_bloqueia_novos(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        usuario = usuario_service.criar_usuario(
            nome="Maria",
            email="maria@example.com",
            cpf="12345678901",
        )
        
        livros = []
        for i in range(2):
            livro = livro_service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-111111111{i}",
                ano_publicacao=2023,
            )
            livros.append(livro)
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo_service.criar_emprestimo(
            livro_id=livros[0].id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        with pytest.raises(Exception) as exc:
            emprestimo_service.criar_emprestimo(
                livro_id=livros[1].id,
                usuario_id=usuario.id,
            )
        assert "vencido" in str(exc.value).lower() or "multa" in str(exc.value).lower()
    
    def test_regra_negocio_renovacao_apenas_emprestimo_ativo(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        usuario = usuario_service.criar_usuario(
            nome="João",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        emprestimo = emprestimo_service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
        )
        
        emprestimo_service.devolver_emprestimo(emprestimo.id)
        
        with pytest.raises(Exception):
            emprestimo_service.renovar_emprestimo(emprestimo.id)
    
    def test_regra_negocio_validacao_dados_entrada(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        
        with pytest.raises(Exception):
            livro_service.criar_livro(
                titulo="",
                autor="Autor",
                isbn="978-1234567890",
                ano_publicacao=2023,
            )
        
        with pytest.raises(Exception):
            usuario_service.criar_usuario(
                nome="AB",
                email="email-invalido",
                cpf="123",
            )

