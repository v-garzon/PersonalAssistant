"""
Configuration Loader
Carga y valida la configuración desde config.yaml
"""

import yaml
from pathlib import Path
from typing import Dict, Any
import os


class ConfigLoader:
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Carga la configuración desde el archivo YAML"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Create necessary directories
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """Crea los directorios necesarios si no existen"""
        paths = self.config.get('paths', {})
        for path_key, path_value in paths.items():
            Path(path_value).mkdir(parents=True, exist_ok=True)
        
        # Session logs directory
        if self.get('logging.session_logs'):
            session_path = Path(self.get('logging.session_path', 'logs/sessions')).parent
            session_path.mkdir(parents=True, exist_ok=True)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Obtiene un valor de configuración usando notación de punto
        Ejemplo: config.get('audio.stt.model') -> 'small'
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_llm_profile(self, profile_name: str = None) -> Dict[str, Any]:
        """Obtiene la configuración del perfil LLM activo"""
        if profile_name is None:
            profile_name = self.get('llm.active_profile', 'production')
        
        profiles = self.get('llm.profiles', {})
        if profile_name not in profiles:
            raise ValueError(f"Profile '{profile_name}' not found in config")
        
        return profiles[profile_name]
    
    def reload(self) -> None:
        """Recarga la configuración desde el archivo"""
        self.load()


# Instancia global
_config_instance = None


def get_config() -> ConfigLoader:
    """Obtiene la instancia global de configuración"""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance
