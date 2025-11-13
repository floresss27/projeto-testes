import pytest
import json
import tempfile
import os
from pathlib import Path
from biblioteca.utils.arquivo import (
    exportar_livros_json,
    importar_livros_json,
    exportar_emprestimos_csv,
    ArquivoException,
)


@pytest.mark.unit
class TestArquivoUtils:
    
    def test_exportar_livros_json(self):
        livros = [
            {
                "titulo": "Python Avançado",
                "autor": "João Silva",
                "isbn": "978-1234567890",
                "ano_publicacao": 2023,
            },
            {
                "titulo": "Java Básico",
                "autor": "Maria Santos",
                "isbn": "978-0987654321",
                "ano_publicacao": 2022,
            },
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            caminho = f.name
        
        try:
            exportar_livros_json(livros, caminho)
            
            assert os.path.exists(caminho)
            
            with open(caminho, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            
            assert len(dados) == 2
            assert dados[0]["titulo"] == "Python Avançado"
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
    
    def test_importar_livros_json(self):
        livros = [
            {
                "titulo": "Python Avançado",
                "autor": "João Silva",
            },
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(livros, f, ensure_ascii=False)
            caminho = f.name
        
        try:
            dados = importar_livros_json(caminho)
            
            assert len(dados) == 1
            assert dados[0]["titulo"] == "Python Avançado"
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
    
    def test_importar_livros_json_arquivo_inexistente(self):
        with pytest.raises(ArquivoException) as exc:
            importar_livros_json("/caminho/inexistente.json")
        assert "não encontrado" in str(exc.value)
    
    def test_exportar_emprestimos_csv(self):
        emprestimos = [
            {
                "id": 1,
                "livro_id": 1,
                "usuario_id": 1,
                "devolvido": False,
            },
            {
                "id": 2,
                "livro_id": 2,
                "usuario_id": 2,
                "devolvido": True,
            },
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            caminho = f.name
        
        try:
            exportar_emprestimos_csv(emprestimos, caminho)
            
            assert os.path.exists(caminho)
            
            with open(caminho, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            assert "id" in conteudo
            assert "1" in conteudo
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
    
    def test_exportar_emprestimos_csv_lista_vazia(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            caminho = f.name
        
        try:
            with pytest.raises(ArquivoException) as exc:
                exportar_emprestimos_csv([], caminho)
            assert "vazia" in str(exc.value)
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)

