"""
Llama Client
Cliente para Llama 3.2 3B via Ollama
Soporta 3 perfiles: testing, production, conversational
"""

import requests
import json
import time
from typing import Dict, Any, List, Optional, Tuple


class LlamaClient:
    def __init__(self, config):
        self.config = config
        
        # Model configuration
        self.model = config.get('llm.model', 'llama3.2:3b')
        self.base_url = config.get('llm.base_url', 'http://localhost:11434')
        self.active_profile = config.get('llm.active_profile', 'production')
        
        # Load profile settings
        self.profile_config = config.get_llm_profile(self.active_profile)
        
        # Verify Ollama is running
        self._verify_ollama_connection()
        
        print(f"Llama client initialized:")
        print(f"  Model: {self.model}")
        print(f"  Profile: {self.active_profile}")
        print(f"  Max tokens: {self.profile_config.get('max_tokens')}")
        print(f"  Temperature: {self.profile_config.get('temperature')}")
    
    def _verify_ollama_connection(self):
        """Verifica que Ollama esté corriendo y el modelo esté disponible"""
        try:
            # Check Ollama is running
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            
            # Check model is available
            models = response.json().get('models', [])
            model_names = [m['name'] for m in models]
            
            if self.model not in model_names:
                print(f"⚠️ WARNING: Model {self.model} not found in Ollama")
                print(f"Available models: {model_names}")
                print(f"Run: ollama pull {self.model}")
                raise RuntimeError(f"Model {self.model} not available")
            
            print(f"✓ Ollama connection verified, model {self.model} available")
            
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Is it running?\n"
                "Start Ollama with: ollama serve"
            )
        except requests.exceptions.Timeout:
            raise RuntimeError("Ollama connection timeout")
    
    def generate(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False
    ) -> Tuple[str, float, Optional[int]]:
        """
        Genera una respuesta del LLM
        
        Args:
            messages: Lista de mensajes en formato [{"role": "user", "content": "..."}]
            stream: Si True, hace streaming (no implementado en Fase 0)
            
        Returns:
            Tuple de (respuesta, latencia, token_count)
        """
        start_time = time.time()
        
        # Prepare request
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.profile_config.get('temperature', 0.3),
                "top_p": self.profile_config.get('top_p', 0.9),
                "num_predict": self.profile_config.get('max_tokens', 150),
                "repeat_penalty": self.profile_config.get('repeat_penalty', 1.1),
                "stop": self.profile_config.get('stop_sequences', []),
            }
        }
        
        if 'frequency_penalty' in self.profile_config:
            data['options']['frequency_penalty'] = self.profile_config['frequency_penalty']
        
        try:
            # Make request
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=data,
                timeout=self.config.get('performance.timeout_llm', 10)
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Extract response
            response_text = result.get('message', {}).get('content', '')
            
            # Get token count if available
            token_count = None
            if 'eval_count' in result:
                token_count = result['eval_count']
            
            latency = time.time() - start_time
            
            return response_text, latency, token_count
            
        except requests.exceptions.Timeout:
            print("LLM request timeout")
            return "", time.time() - start_time, None
            
        except requests.exceptions.RequestException as e:
            print(f"LLM request error: {e}")
            return "", time.time() - start_time, None
    
    def switch_profile(self, profile_name: str):
        """
        Cambia el perfil activo del LLM
        
        Args:
            profile_name: Nombre del perfil (testing, production, conversational)
        """
        self.active_profile = profile_name
        self.profile_config = self.config.get_llm_profile(profile_name)
        print(f"Switched to profile: {profile_name}")
    
    def get_current_profile(self) -> str:
        """Retorna el nombre del perfil activo"""
        return self.active_profile
    
    def get_profile_info(self) -> Dict[str, Any]:
        """Retorna la configuración del perfil activo"""
        return {
            'profile': self.active_profile,
            **self.profile_config
        }
    
    def test_connection(self) -> bool:
        """
        Testea la conexión con una generación simple
        
        Returns:
            True si la conexión funciona
        """
        try:
            messages = [{"role": "user", "content": "Hola"}]
            response, latency, _ = self.generate(messages)
            
            if response:
                print(f"✓ LLM test successful (latency: {latency:.3f}s)")
                print(f"Response: {response[:50]}...")
                return True
            else:
                print("✗ LLM test failed - no response")
                return False
                
        except Exception as e:
            print(f"✗ LLM test failed: {e}")
            return False
