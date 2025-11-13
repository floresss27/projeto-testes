"""Utilitários para manipulação de arquivos (JSON e CSV)."""

import json
import csv
from pathlib import Path
from typing import List, Dict, Any
from biblioteca.utils.exceptions import ArquivoException
from biblioteca.utils.logger import setup_logger

logger = setup_logger(__name__)


def exportar_livros_json(livros: List[Dict[str, Any]], caminho: str) -> None:
    """Exporta uma lista de livros para um arquivo JSON.
    
    Args:
        livros: Lista de dicionários contendo dados dos livros.
        caminho: Caminho do arquivo JSON onde os livros serão salvos.
    
    Raises:
        ArquivoException: Se houver erro ao escrever o arquivo.
    """
    try:
        path = Path(caminho)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(livros, f, ensure_ascii=False, indent=2, default=str)
        
        logger.info(f"Livros exportados para {caminho}")
    except Exception as e:
        logger.error(f"Erro ao exportar livros: {e}")
        raise ArquivoException(f"Erro ao exportar livros: {str(e)}")


def importar_livros_json(caminho: str) -> List[Dict[str, Any]]:
    """Importa uma lista de livros de um arquivo JSON.
    
    Args:
        caminho: Caminho do arquivo JSON a ser lido.
    
    Returns:
        List[Dict[str, Any]]: Lista de dicionários contendo dados dos livros.
    
    Raises:
        ArquivoException: Se o arquivo não existir ou houver erro ao lê-lo.
    """
    try:
        path = Path(caminho)
        if not path.exists():
            raise ArquivoException(f"Arquivo não encontrado: {caminho}")
        
        with open(path, "r", encoding="utf-8") as f:
            livros = json.load(f)
        
        logger.info(f"Livros importados de {caminho}")
        return livros
    except Exception as e:
        logger.error(f"Erro ao importar livros: {e}")
        raise ArquivoException(f"Erro ao importar livros: {str(e)}")


def exportar_emprestimos_csv(emprestimos: List[Dict[str, Any]], caminho: str) -> None:
    """Exporta uma lista de empréstimos para um arquivo CSV.
    
    Args:
        emprestimos: Lista de dicionários contendo dados dos empréstimos.
        caminho: Caminho do arquivo CSV onde os empréstimos serão salvos.
    
    Raises:
        ArquivoException: Se a lista estiver vazia ou houver erro ao escrever o arquivo.
    """
    try:
        if not emprestimos:
            raise ArquivoException("Lista de empréstimos vazia")
        
        path = Path(caminho)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        fieldnames = emprestimos[0].keys()
        
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(emprestimos)
        
        logger.info(f"Empréstimos exportados para {caminho}")
    except Exception as e:
        logger.error(f"Erro ao exportar empréstimos: {e}")
        raise ArquivoException(f"Erro ao exportar empréstimos: {str(e)}")
