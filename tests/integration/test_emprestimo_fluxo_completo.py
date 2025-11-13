
import pytest
from datetime import date, timedelta
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.services.emprestimo_service import EmprestimoService


@pytest.mark.integration
class TestFluxoEmprestimo:
    
    def test_fluxo_completo_emprestimo_devolucao(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livro = livro_service.criar_livro(
            titulo="Python Avançado",
            autor="João Silva",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        assert livro.disponivel is True
        
        usuario = usuario_service.criar_usuario(
            nome="Maria Santos",
            email="maria@example.com",
            cpf="12345678901",
        )
        assert usuario.ativo is True
        
        emprestimo = emprestimo_service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
        )
        assert emprestimo.devolvido is False
        
        livro_atualizado = livro_service.buscar_livro(livro.id)
        assert livro_atualizado.disponivel is False
        
        emprestimo_devolvido = emprestimo_service.devolver_emprestimo(emprestimo.id)
        assert emprestimo_devolvido.devolvido is True
        
        livro_disponivel = livro_service.buscar_livro(livro.id)
        assert livro_disponivel.disponivel is True
    
    def test_fluxo_multiplos_emprestimos(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        usuario = usuario_service.criar_usuario(
            nome="João Silva",
            email="joao@example.com",
            cpf="12345678901",
        )
        
        livros = []
        for i in range(3):
            livro = livro_service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-111111111{i}",
                ano_publicacao=2023,
            )
            livros.append(livro)
        
        emprestimos = []
        for livro in livros:
            emprestimo = emprestimo_service.criar_emprestimo(
                livro_id=livro.id,
                usuario_id=usuario.id,
            )
            emprestimos.append(emprestimo)
        
        assert len(emprestimos) == 3
        
        emprestimos_ativos = emprestimo_service.buscar_emprestimos_usuario(
            usuario_id=usuario.id,
            apenas_ativos=True,
        )
        assert len(emprestimos_ativos) == 3
        
        for emprestimo in emprestimos:
            emprestimo_service.devolver_emprestimo(emprestimo.id)
        
        emprestimos_ativos = emprestimo_service.buscar_emprestimos_usuario(
            usuario_id=usuario.id,
            apenas_ativos=True,
        )
        assert len(emprestimos_ativos) == 0
    
    def test_fluxo_emprestimo_com_multa(self, db):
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
        
        data_emprestimo = date.today() - timedelta(days=20)
        emprestimo = emprestimo_service.criar_emprestimo(
            livro_id=livro.id,
            usuario_id=usuario.id,
            data_emprestimo=data_emprestimo,
        )
        
        multa = emprestimo_service.calcular_multa_total_usuario(usuario.id)
        assert multa > 0
        
        emprestimo_devolvido = emprestimo_service.devolver_emprestimo(emprestimo.id)
        assert emprestimo_devolvido.multa > 0
    
    def test_fluxo_busca_e_filtros(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livros = []
        for i in range(5):
            livro = livro_service.criar_livro(
                titulo=f"Python {i}",
                autor=f"Autor {i}",
                isbn=f"978-111111111{i}",
                ano_publicacao=2020 + i,
            )
            livros.append(livro)
        
        livros_encontrados = livro_service.buscar_por_termo("Python")
        assert len(livros_encontrados) >= 5
        
        usuarios = []
        for i in range(3):
            usuario = usuario_service.criar_usuario(
                nome=f"Usuário {i}",
                email=f"usuario{i}@example.com",
                cpf=f"1234567890{i}",
            )
            usuarios.append(usuario)
        
        usuarios_encontrados = usuario_service.buscar_por_nome("Usuário")
        assert len(usuarios_encontrados) >= 3
        
        for i in range(3):
            emprestimo_service.criar_emprestimo(
                livro_id=livros[i].id,
                usuario_id=usuarios[i].id,
            )
        
        emprestimos_ativos = emprestimo_service.listar_emprestimos(devolvido=False)
        assert len(emprestimos_ativos) >= 3
        
        emprestimos_devolvidos = emprestimo_service.listar_emprestimos(devolvido=True)
        assert len(emprestimos_devolvidos) == 0
    
    def test_fluxo_atualizacao_entidades(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        
        livro = livro_service.criar_livro(
            titulo="Título Original",
            autor="Autor Original",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        livro_atualizado = livro_service.atualizar_livro(
            livro_id=livro.id,
            titulo="Novo Título",
        )
        assert livro_atualizado.titulo == "Novo Título"
        
        usuario = usuario_service.criar_usuario(
            nome="Nome Original",
            email="original@example.com",
            cpf="12345678901",
        )
        usuario_atualizado = usuario_service.atualizar_usuario(
            usuario_id=usuario.id,
            nome="Novo Nome",
        )
        assert usuario_atualizado.nome == "Novo Nome"
    
    def test_fluxo_delecao_entidades(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        
        livro = livro_service.criar_livro(
            titulo="Livro",
            autor="Autor",
            isbn="978-1234567890",
            ano_publicacao=2023,
        )
        livro_service.deletar_livro(livro.id)
        with pytest.raises(Exception):
            livro_service.buscar_livro(livro.id)
        
        usuario = usuario_service.criar_usuario(
            nome="Usuário",
            email="usuario@example.com",
            cpf="12345678901",
        )
        usuario_service.deletar_usuario(usuario.id)
        with pytest.raises(Exception):
            usuario_service.buscar_usuario(usuario.id)

