"""Configuração de logging do sistema."""

import logging
import sys
from pathlib import Path
from typing import Optional
from biblioteca.utils.config import get_config

config = get_config()
logging_config = config.get("logging", {})


def setup_logger(name: str = "biblioteca", log_file: Optional[str] = None) -> logging.Logger:
    """Configura um logger com handlers para arquivo e console.
    
    Cria e configura um logger Python com handlers para saída no console
    e opcionalmente em arquivo. O formato e nível de log são configurados
    através do arquivo de configuração.
    
    Args:
        name: Nome do logger (padrão: "biblioteca").
        log_file: Caminho do arquivo de log (opcional). Se não fornecido,
            usa o caminho configurado em config.yaml.
    
    Returns:
        logging.Logger: Logger configurado e pronto para uso.
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, logging_config.get("level", "INFO")))
    
    logger.handlers.clear()
    
    formatter = logging.Formatter(
        logging_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    elif logging_config.get("file"):
        log_path = Path(logging_config["file"])
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger
