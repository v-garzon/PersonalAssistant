"""
Text-to-Speech (TTS) using macOS 'say' command
Convierte texto a voz
"""

import subprocess
import time
from typing import Optional
import re


class MacOSTTS:
    def __init__(self, config):
        self.config = config
        
        # TTS configuration
        self.voice = config.get('audio.tts.voice', 'Jorge')
        self.rate = config.get('audio.tts.rate', 180)
        
        # Test that say command is available
        try:
            subprocess.run(['say', '-v', '?'], capture_output=True, check=True)
        except subprocess.CalledProcessError:
            raise RuntimeError("macOS 'say' command not available")
        
        print(f"TTS initialized with voice: {self.voice}, rate: {self.rate} wpm")
    
    def speak(self, text: str) -> float:
        """
        Habla el texto completo (blocking)
        
        Args:
            text: Texto a hablar
            
        Returns:
            Latencia en segundos
        """
        start_time = time.time()
        
        try:
            subprocess.run([
                'say',
                '-v', self.voice,
                '-r', str(self.rate),
                text
            ], check=True)
            
            latency = time.time() - start_time
            return latency
            
        except subprocess.CalledProcessError as e:
            print(f"Error in TTS: {e}")
            return 0.0
    
    def speak_to_file(self, text: str, output_file: str) -> float:
        """
        Genera audio y lo guarda a archivo (útil para testing)
        
        Args:
            text: Texto a convertir
            output_file: Path del archivo de salida (.aiff)
            
        Returns:
            Latencia en segundos
        """
        start_time = time.time()
        
        try:
            subprocess.run([
                'say',
                '-v', self.voice,
                '-r', str(self.rate),
                '-o', output_file,
                text
            ], check=True)
            
            latency = time.time() - start_time
            return latency
            
        except subprocess.CalledProcessError as e:
            print(f"Error in TTS to file: {e}")
            return 0.0
    
    def split_into_sentences(self, text: str) -> list:
        """
        Divide texto en oraciones para poder hablar por chunks
        Útil para el sistema de interrupciones
        
        Args:
            text: Texto completo
            
        Returns:
            Lista de oraciones
        """
        # Simple sentence splitting (mejora con más reglas si necesario)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def estimate_duration(self, text: str) -> float:
        """
        Estima la duración del audio en segundos
        Basado en words per minute
        
        Args:
            text: Texto a hablar
            
        Returns:
            Duración estimada en segundos
        """
        word_count = len(text.split())
        duration = (word_count / self.rate) * 60
        return duration
    
    def get_available_voices(self) -> list:
        """
        Lista las voces disponibles en el sistema
        
        Returns:
            Lista de voces disponibles
        """
        try:
            result = subprocess.run(['say', '-v', '?'], capture_output=True, text=True, check=True)
            voices = []
            for line in result.stdout.split('\n'):
                if line.strip():
                    # Format: "voice_name language_code # description"
                    parts = line.split('#')[0].strip().split()
                    if parts:
                        voices.append(parts[0])
            return voices
        except:
            return []
