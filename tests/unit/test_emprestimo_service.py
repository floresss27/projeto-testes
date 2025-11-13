import pytest
from datetime import date, timedelta
from biblioteca.services.emprestimo_service import EmprestimoService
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


@pytest.mark.unit
class TestEmprestimoService:
    
    def test_criar_emprestimo_sucesso(self, db, livro, usuario):
        service = EmprestimoService(db)
        emprestimo = service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
        )
        
        assert emprestimo.id is not None
        assert emprestimo.livro_id == livro.id
        assert emprestimo.usuario_id == usuario.id
        assert emprestimo.devolvido is False
        assert emprestimo.multa == 0.0
        
        livro_service = LivroService(db)
        livro_atualizado = livro_service.buscar_livro(livro.id)
        assert livro_atualizado.disponivel is False
    
    def test_criar_emprestimo_usuario_inativo(self, db, livro):
        usuario_service = UsuarioService(db)
        usuario = usuario_service.criar_usuario(
            nome="João",
            email="joao@example.com",
            cpf="12345678901",
        )
        usuario_service.desativar_usuario(usuario.id)
        
        service = EmprestimoService(db)
        with pytest.raises(UsuarioInativoException) as exc:
            service.criar_emprestimo(
                livro_id=livro.id,
                usuario_id=usuario.id,
            )
        assert "está inativo" in str(exc.value)
    
    def test_criar_emprestimo_livro_indisponivel(self, db, livro, usuario):
        livro_service = LivroService(db)
        livro_service.marcar_como_indisponivel(livro.id)
        
        service = EmprestimoService(db)
        with pytest.raises(LivroIndisponivelException) as exc:
            service.criar_emprestimo(
                livro_id=livro.id,
                usuario_id=usuario.id,
            )
        assert "não está disponível" in str(exc.value)
    
    def test_criar_emprestimo_limite_atingido(self, db, livro, usuario):
        service = EmprestimoService(db)
        
        livro_service = LivroService(db)
        livros = []
        for i in range(3):
            novo_livro = livro_service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-111111111{i}",
                ano_publicacao=2023,
            )
            livros.append(novo_livro)
        
        for i in range(3):
            service.criar_emprestimo(
                livro_id=livros[i].id,
                usuario_id=usuario.id,
            )
        
        novo_livro = livro_service.criar_livro(
            titulo="Livro Extra",
            autor="Autor",
            isbn="978-9999999999",
            ano_publicacao=2023,
        )
        
        with pytest.raises(LimiteEmprestimosException) as exc:
            service.criar_emprestimo(
                livro_id=novo_livro.id,
                usuario_id=usuario.id,
            )
        assert "limite" in str(exc.value).lower()
    
    def test_devolver_emprestimo_sucesso(self, db, emprestimo):
        service = EmprestimoService(db)
        emprestimo_devolvido = service.devolver_emprestimo(emprestimo.id)
        
        assert emprestimo_devolvido.devolvido is True
        assert emprestimo_devolvido.data_devolucao is not None
        
        livro_service = LivroService(db)
        livro = livro_service.buscar_livro(emprestimo.livro_id)
        assert livro.disponivel is True
    
    def test_devolver_emprestimo_com_multa(self, db, livro, usuario):
        service = EmprestimoService(db)
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo = service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        emprestimo_devolvido = service.devolver_emprestimo(emprestimo.id)
        
        assert emprestimo_devolvido.devolvido is True
        assert emprestimo_devolvido.multa > 0
    
    def test_devolver_emprestimo_ja_devolvido(self, db, emprestimo):
        service = EmprestimoService(db)
        service.devolver_emprestimo(emprestimo.id)
        
        with pytest.raises(EmprestimoJaDevolvidoException) as exc:
            service.devolver_emprestimo(emprestimo.id)
        assert "já foi devolvido" in str(exc.value)
    
    def test_buscar_emprestimo_existente(self, db, emprestimo):
        service = EmprestimoService(db)
        emprestimo_encontrado = service.buscar_emprestimo(emprestimo.id)
        
        assert emprestimo_encontrado.id == emprestimo.id
    
    def test_buscar_emprestimo_inexistente(self, db):
        service = EmprestimoService(db)
        with pytest.raises(EmprestimoNaoEncontradoException) as exc:
            service.buscar_emprestimo(999)
        assert "não encontrado" in str(exc.value)
    
    def test_calcular_multa_total_usuario(self, db, livro, usuario):
        service = EmprestimoService(db)
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo = service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        multa = service.calcular_multa_total_usuario(usuario.id)
        assert multa > 0
    
    def test_renovar_emprestimo_sucesso(self, db, emprestimo):
        service = EmprestimoService(db)
        data_original = emprestimo.data_prevista_devolucao
        
        emprestimo_renovado = service.renovar_emprestimo(emprestimo.id)
        
        assert emprestimo_renovado.data_prevista_devolucao > data_original
    
    def test_renovar_emprestimo_vencido(self, db, livro, usuario):
        service = EmprestimoService(db)
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo = service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        with pytest.raises(ValidacaoException) as exc:
            service.renovar_emprestimo(emprestimo.id)
        assert "vencido" in str(exc.value).lower() or "multa" in str(exc.value).lower()
    
    def test_renovar_emprestimo_ja_devolvido(self, db, emprestimo):
        service = EmprestimoService(db)
        service.devolver_emprestimo(emprestimo.id)
        
        with pytest.raises(EmprestimoJaDevolvidoException):
            service.renovar_emprestimo(emprestimo.id)

