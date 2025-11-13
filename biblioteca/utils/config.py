"""Gerenciamento de configurações do sistema."""

import os
import yaml
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def get_config() -> Dict[str, Any]:
    """Carrega configurações do sistema de arquivos YAML e variáveis de ambiente.
    
    Primeiro carrega as configurações do arquivo config.yaml (se existir),
    depois sobrescreve com variáveis de ambiente se estiverem definidas.
    Isso permite flexibilidade na configuração do sistema.
    
    Returns:
        Dict[str, Any]: Dicionário com as configurações do sistema, incluindo:
            - database: Configurações do banco de dados
            - logging: Configurações de logging
            - biblioteca: Configurações específicas da biblioteca
                (max_emprestimos, dias_emprestimo, multa_dia)
    """
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}
    
    if os.getenv("DATABASE_URL"):
        config.setdefault("database", {})["url"] = os.getenv("DATABASE_URL")
    if os.getenv("LOG_LEVEL"):
        config.setdefault("logging", {})["level"] = os.getenv("LOG_LEVEL")
    if os.getenv("LOG_FILE"):
        config.setdefault("logging", {})["file"] = os.getenv("LOG_FILE")
    if os.getenv("MAX_EMPRESTIMOS"):
        config.setdefault("biblioteca", {})["max_emprestimos"] = int(os.getenv("MAX_EMPRESTIMOS"))
    if os.getenv("DIAS_EMPRESTIMO"):
        config.setdefault("biblioteca", {})["dias_emprestimo"] = int(os.getenv("DIAS_EMPRESTIMO"))
    if os.getenv("MULTA_DIA"):
        config.setdefault("biblioteca", {})["multa_dia"] = float(os.getenv("MULTA_DIA"))
    
    return config
