import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from biblioteca.utils.database import Base, get_db
from biblioteca.models import Livro, Usuario, Emprestimo
from datetime import date, timedelta


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def livro(db):
    livro = Livro(
        titulo="Python para Iniciantes",
        autor="João Silva",
        isbn="978-1234567890",
        ano_publicacao=2023,
        disponivel=True,
    )
    db.add(livro)
    db.commit()
    db.refresh(livro)
    return livro


@pytest.fixture
def usuario(db):
    usuario = Usuario(
        nome="Maria Santos",
        email="maria@example.com",
        cpf="12345678901",
        ativo=True,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@pytest.fixture
def emprestimo(db, livro, usuario):
    emprestimo = Emprestimo(
        livro_id=livro.id,
        usuario_id=usuario.id,
        data_emprestimo=date.today(),
        data_prevista_devolucao=date.today() + timedelta(days=14),
        devolvido=False,
        multa=0.0,
    )
    db.add(emprestimo)
    db.commit()
    db.refresh(emprestimo)
    return emprestimo


@pytest.fixture
def livros_multiplos(db):
    livros = [
        Livro(
            titulo=f"Livro {i}",
            autor=f"Autor {i}",
            isbn=f"978-123456789{i}",
            ano_publicacao=2020 + i,
            disponivel=True,
        )
        for i in range(5)
    ]
    db.add_all(livros)
    db.commit()
    for livro in livros:
        db.refresh(livro)
    return livros


@pytest.fixture
def usuarios_multiplos(db):
    usuarios = [
        Usuario(
            nome=f"Usuário {i}",
            email=f"usuario{i}@example.com",
            cpf=f"1234567890{i}",
            ativo=True,
        )
        for i in range(5)
    ]
    db.add_all(usuarios)
    db.commit()
    for usuario in usuarios:
        db.refresh(usuario)
    return usuarios

