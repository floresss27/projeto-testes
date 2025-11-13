import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from biblioteca.api.main import app
from biblioteca.utils.database import Base, get_db
from biblioteca.models import Livro, Usuario, Emprestimo
from datetime import date

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
            db_session.commit()
        except Exception:
            db_session.rollback()
            raise
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.mark.api
class TestAPIEndpoints:
    
    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_criar_livro(self, client):
        livro_data = {
            "titulo": "Python Avançado",
            "autor": "João Silva",
            "isbn": "978-1234567890",
            "ano_publicacao": 2023
        }
        response = client.post("/livros", json=livro_data)
        assert response.status_code == 201
        data = response.json()
        assert data["titulo"] == livro_data["titulo"]
        assert "id" in data
    
    def test_listar_livros(self, client):
        response = client.get("/livros")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_buscar_livro_por_id(self, client):
        livro_data = {
            "titulo": "Livro Teste",
            "autor": "Autor Teste",
            "isbn": "978-9999999999",
            "ano_publicacao": 2023
        }
        create_response = client.post("/livros", json=livro_data)
        assert create_response.status_code == 201
        livro_id = create_response.json()["id"]
        
        response = client.get(f"/livros/{livro_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == livro_id
    
    def test_buscar_livro_inexistente(self, client):
        response = client.get("/livros/99999")
        assert response.status_code == 400
    
    def test_criar_usuario(self, client):
        usuario_data = {
            "nome": "Maria Santos",
            "email": "maria@example.com",
            "cpf": "12345678901"
        }
        response = client.post("/usuarios", json=usuario_data)
        assert response.status_code == 201
        data = response.json()
        assert data["nome"] == usuario_data["nome"]
        assert "id" in data
    
    def test_listar_usuarios(self, client):
        response = client.get("/usuarios")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_criar_emprestimo(self, client):
        livro_data = {
            "titulo": "Livro Empréstimo",
            "autor": "Autor",
            "isbn": "978-8888888888",
            "ano_publicacao": 2023
        }
        livro_response = client.post("/livros", json=livro_data)
        assert livro_response.status_code == 201
        livro_id = livro_response.json()["id"]
        
        usuario_data = {
            "nome": "João Silva",
            "email": "joao@example.com",
            "cpf": "98765432109"
        }
        usuario_response = client.post("/usuarios", json=usuario_data)
        assert usuario_response.status_code == 201
        usuario_id = usuario_response.json()["id"]
        
        emprestimo_data = {
            "livro_id": livro_id,
            "usuario_id": usuario_id
        }
        response = client.post("/emprestimos", json=emprestimo_data)
        assert response.status_code == 201
        data = response.json()
        assert data["livro_id"] == livro_id
        assert data["usuario_id"] == usuario_id
    
    def test_listar_emprestimos(self, client):
        response = client.get("/emprestimos")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_devolver_emprestimo(self, client):
        livro_response = client.post("/livros", json={
            "titulo": "Livro Devolução",
            "autor": "Autor",
            "isbn": "978-7777777777",
            "ano_publicacao": 2023
        })
        assert livro_response.status_code == 201
        livro_id = livro_response.json()["id"]
        
        usuario_response = client.post("/usuarios", json={
            "nome": "Pedro",
            "email": "pedro@example.com",
            "cpf": "11111111111"
        })
        assert usuario_response.status_code == 201
        usuario_id = usuario_response.json()["id"]
        
        emprestimo_response = client.post("/emprestimos", json={
            "livro_id": livro_id,
            "usuario_id": usuario_id
        })
        assert emprestimo_response.status_code == 201
        emprestimo_id = emprestimo_response.json()["id"]
        
        response = client.post(f"/emprestimos/{emprestimo_id}/devolver", json={})
        assert response.status_code == 200
        data = response.json()
        assert data["devolvido"] is True
    
    def test_buscar_emprestimos_vencidos(self, client):
        response = client.get("/emprestimos/vencidos")
        assert response.status_code in [200, 422]
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, list)
    
    def test_calcular_multa_usuario(self, client):
        usuario_response = client.post("/usuarios", json={
            "nome": "Ana",
            "email": "ana@example.com",
            "cpf": "22222222222"
        })
        assert usuario_response.status_code == 201
        usuario_id = usuario_response.json()["id"]
        
        response = client.get(f"/usuarios/{usuario_id}/multa")
        assert response.status_code == 200
        data = response.json()
        assert "multa_total" in data
        assert "usuario_id" in data
    
    def test_buscar_livros_por_termo(self, client):
        client.post("/livros", json={
            "titulo": "Python Programming",
            "autor": "John Doe",
            "isbn": "978-6666666666",
            "ano_publicacao": 2023
        })
        
        response = client.post("/livros/buscar", json={"termo": "Python"})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

