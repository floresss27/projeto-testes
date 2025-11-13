import pytest
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.utils.exceptions import (
    UsuarioNaoEncontradoException,
    UsuarioInativoException,
    ValidacaoException,
)


@pytest.mark.unit
class TestUsuarioService:
    
    def test_criar_usuario_sucesso(self, db):
        service = UsuarioService(db)
        usuario = service.criar_usuario(
            nome="Maria Santos",
            email="maria@example.com",
            cpf="12345678901",
        )
        
        assert usuario.id is not None
        assert usuario.nome == "Maria Santos"
        assert usuario.email == "maria@example.com"
        assert usuario.cpf == "12345678901"
        assert usuario.ativo is True
    
    def test_criar_usuario_nome_muito_curto(self, db):
        service = UsuarioService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_usuario(
                nome="AB",
                email="teste@example.com",
                cpf="12345678901",
            )
        assert "pelo menos 3 caracteres" in str(exc.value)
    
    def test_criar_usuario_email_invalido(self, db):
        service = UsuarioService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_usuario(
                nome="João Silva",
                email="email-invalido",
                cpf="12345678901",
            )
        assert "Email inválido" in str(exc.value)
    
    def test_criar_usuario_cpf_invalido(self, db):
        service = UsuarioService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.criar_usuario(
                nome="João Silva",
                email="joao@example.com",
                cpf="123",
            )
        assert "CPF inválido" in str(exc.value)
    
    def test_criar_usuario_email_duplicado(self, db):
        service = UsuarioService(db)
        service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        with pytest.raises(ValidacaoException) as exc:
            service.criar_usuario(
                nome="João Silva 2",
                email="joao@example.com",
                cpf="98765432109",
            )
        assert "já existe" in str(exc.value)
    
    def test_criar_usuario_cpf_duplicado(self, db):
        service = UsuarioService(db)
        service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        with pytest.raises(ValidacaoException) as exc:
            service.criar_usuario(
                nome="João Silva 2",
                email="joao2@example.com",
                cpf="12345678901",
            )
        assert "já existe" in str(exc.value)
    
    def test_buscar_usuario_existente(self, db, usuario):
        service = UsuarioService(db)
        usuario_encontrado = service.buscar_usuario(usuario.id)
        
        assert usuario_encontrado.id == usuario.id
        assert usuario_encontrado.nome == usuario.nome
    
    def test_buscar_usuario_inexistente(self, db):
        service = UsuarioService(db)
        with pytest.raises(UsuarioNaoEncontradoException) as exc:
            service.buscar_usuario(999)
        assert "não encontrado" in str(exc.value)
    
    def test_buscar_usuario_ativo(self, db, usuario):
        service = UsuarioService(db)
        usuario_encontrado = service.buscar_usuario_ativo(usuario.id)
        
        assert usuario_encontrado.id == usuario.id
        assert usuario_encontrado.ativo is True
    
    def test_buscar_usuario_ativo_inativo(self, db):
        service = UsuarioService(db)
        usuario = service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        service.desativar_usuario(usuario.id)
        
        with pytest.raises(UsuarioInativoException) as exc:
            service.buscar_usuario_ativo(usuario.id)
        assert "está inativo" in str(exc.value)
    
    def test_atualizar_usuario_sucesso(self, db, usuario):
        service = UsuarioService(db)
        usuario_atualizado = service.atualizar_usuario(
            usuario_id=usuario.id,
            nome="Novo Nome",
        )
        
        assert usuario_atualizado.nome == "Novo Nome"
        assert usuario_atualizado.id == usuario.id
    
    def test_atualizar_usuario_nome_invalido(self, db, usuario):
        service = UsuarioService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.atualizar_usuario(
                usuario_id=usuario.id,
                nome="AB",
            )
        assert "pelo menos 3 caracteres" in str(exc.value)
    
    def test_atualizar_usuario_email_invalido(self, db, usuario):
        service = UsuarioService(db)
        with pytest.raises(ValidacaoException) as exc:
            service.atualizar_usuario(
                usuario_id=usuario.id,
                email="email-invalido",
            )
        assert "Email inválido" in str(exc.value)
    
    def test_deletar_usuario_sucesso(self, db, usuario):
        service = UsuarioService(db)
        resultado = service.deletar_usuario(usuario.id)
        
        assert resultado is True
        
        with pytest.raises(UsuarioNaoEncontradoException):
            service.buscar_usuario(usuario.id)
    
    def test_desativar_usuario(self, db, usuario):
        service = UsuarioService(db)
        usuario_desativado = service.desativar_usuario(usuario.id)
        
        assert usuario_desativado.ativo is False
    
    def test_ativar_usuario(self, db):
        service = UsuarioService(db)
        usuario = service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        service.desativar_usuario(usuario.id)
        usuario_ativado = service.ativar_usuario(usuario.id)
        
        assert usuario_ativado.ativo is True
    
    def test_buscar_por_nome(self, db):
        service = UsuarioService(db)
        service.criar_usuario(
            nome="Maria Santos",
            email="maria@example.com",
            cpf="12345678901",
        )
        
        usuarios = service.buscar_por_nome("Maria")
        assert len(usuarios) >= 1
        assert "Maria" in usuarios[0].nome
    
    def test_buscar_por_email(self, db):
        service = UsuarioService(db)
        usuario = service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        usuario_encontrado = service.buscar_por_email("joao@example.com")
        assert usuario_encontrado is not None
        assert usuario_encontrado.id == usuario.id

