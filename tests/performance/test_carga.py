import pytest
import time
from biblioteca.services.livro_service import LivroService
from biblioteca.services.usuario_service import UsuarioService
from biblioteca.services.emprestimo_service import EmprestimoService


@pytest.mark.performance
class TestCarga:
    
    def test_carga_criar_multiplos_livros(self, db):
        service = LivroService(db)
        
        inicio = time.time()
        
        livros = []
        for i in range(100):
            livro = service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-{i:010d}",
                ano_publicacao=2023,
            )
            livros.append(livro)
        
        tempo_total = time.time() - inicio
        
        assert len(livros) == 100
        assert tempo_total < 5.0
        print(f"\nCriados 100 livros em {tempo_total:.2f}s")
    
    def test_carga_criar_multiplos_usuarios(self, db):
        service = UsuarioService(db)
        
        inicio = time.time()
        
        usuarios = []
        for i in range(50):
            usuario = service.criar_usuario(
                nome=f"Usuário {i}",
                email=f"usuario{i}@example.com",
                cpf=f"{i:011d}",
            )
            usuarios.append(usuario)
        
        tempo_total = time.time() - inicio
        
        assert len(usuarios) == 50
        assert tempo_total < 3.0
        print(f"\nCriados 50 usuários em {tempo_total:.2f}s")
    
    def test_carga_multiplos_emprestimos(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        emprestimo_service = EmprestimoService(db)
        
        livros = []
        for i in range(10):
            livro = livro_service.criar_livro(
                titulo=f"Livro {i}",
                autor=f"Autor {i}",
                isbn=f"978-{i:010d}",
                ano_publicacao=2023,
            )
            livros.append(livro)
        
        usuarios = []
        for i in range(10):
            usuario = usuario_service.criar_usuario(
                nome=f"Usuário {i}",
                email=f"usuario{i}@example.com",
                cpf=f"{i:011d}",
            )
            usuarios.append(usuario)
        
        inicio = time.time()
        
        emprestimos = []
        for i in range(10):
            usuario_idx = i % 10
            livro_idx = i % 10
            
            if len([e for e in emprestimos if e.usuario_id == usuarios[usuario_idx].id]) < 3:
                emprestimo = emprestimo_service.criar_emprestimo(
                    livro_id=livros[livro_idx].id,
                    usuario_id=usuarios[usuario_idx].id,
                )
                emprestimos.append(emprestimo)
        
        tempo_total = time.time() - inicio
        
        assert len(emprestimos) >= 10
        assert tempo_total < 2.0
        print(f"\nCriados {len(emprestimos)} empréstimos em {tempo_total:.2f}s")
    
    def test_carga_busca_multipla(self, db):
        livro_service = LivroService(db)
        
        for i in range(50):
            livro_service.criar_livro(
                titulo=f"Python {i}",
                autor=f"Autor {i}",
                isbn=f"978-{i:010d}",
                ano_publicacao=2023,
            )
        
        inicio = time.time()
        
        livros = livro_service.listar_livros(limit=100)
        
        tempo_total = time.time() - inicio
        
        assert len(livros) == 50
        assert tempo_total < 1.0
        print(f"\nBuscados 50 livros em {tempo_total:.2f}s")
    
    def test_carga_operacoes_mistas(self, db):
        livro_service = LivroService(db)
        usuario_service = UsuarioService(db)
        
        inicio = time.time()
        
        livro = livro_service.criar_livro(
            titulo="Teste",
            autor="Autor",
            isbn="978-1111111111",
            ano_publicacao=2023,
        )
        
        usuario = usuario_service.criar_usuario(
            nome="Teste",
            email="teste@example.com",
            cpf="12345678901",
        )
        
        livro_encontrado = livro_service.buscar_livro(livro.id)
        usuario_encontrado = usuario_service.buscar_usuario(usuario.id)
        
        livro_service.atualizar_livro(livro.id, titulo="Novo Título")
        usuario_service.atualizar_usuario(usuario.id, nome="Novo Nome")
        
        livro_atualizado = livro_service.buscar_livro(livro.id)
        usuario_atualizado = usuario_service.buscar_usuario(usuario.id)
        
        tempo_total = time.time() - inicio
        
        assert livro_atualizado.titulo == "Novo Título"
        assert usuario_atualizado.nome == "Novo Nome"
        assert tempo_total < 1.0
        print(f"\nOperações mistas completadas em {tempo_total:.2f}s")


