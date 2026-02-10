"""
Speech-to-Text (STT) using Whisper
Transcribe audio a texto
"""

import whisper
import numpy as np
import time
from typing import Tuple
import torch


class WhisperSTT:
    def __init__(self, config):
        self.config = config
        
        # Model configuration
        self.model_size = config.get('audio.stt.model', 'small')
        self.language = config.get('audio.stt.language', 'es')
        self.device = config.get('audio.stt.device', 'cpu')
        
        # Load model
        print(f"Loading Whisper model: {self.model_size}...")
        self.model = whisper.load_model(self.model_size, device=self.device)
        print(f"Whisper model loaded on {self.device}")
        
        # Sample rate
        self.sample_rate = config.get('audio.vad.sample_rate', 16000)
    
    def transcribe(self, audio_data: np.ndarray) -> Tuple[str, float]:
        """
        Transcribe audio a texto
        
        Args:
            audio_data: Audio como numpy array (float32, normalizado -1 a 1)
            
        Returns:
            Tuple de (texto transcrito, latencia en segundos)
        """
        start_time = time.time()
        
        try:
            # Ensure audio is float32 and normalized
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Normalize if needed
            if audio_data.max() > 1.0:
                audio_data = audio_data / 32768.0
            
            # Transcribe
            result = self.model.transcribe(
                audio_data,
                language=self.language,
                fp16=False,  # CPU doesn't support fp16
                task='transcribe'
            )
            
            text = result['text'].strip()
            latency = time.time() - start_time
            
            return text, latency
            
        except Exception as e:
            print(f"Error in transcription: {e}")
            return "", time.time() - start_time
    
    def transcribe_bytes(self, audio_bytes: bytes) -> Tuple[str, float]:
        """
        Transcribe audio desde bytes (16-bit PCM)
        
        Args:
            audio_bytes: Audio en formato bytes
            
        Returns:
            Tuple de (texto transcrito, latencia en segundos)
        """
        # Convert bytes to numpy array
        audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
        audio_float = audio_array.astype(np.float32) / 32768.0
        
        return self.transcribe(audio_float)
    
    def get_model_info(self) -> dict:
        """Retorna información sobre el modelo cargado"""
        return {
            'model': self.model_size,
            'language': self.language,
            'device': self.device,
            'sample_rate': self.sample_rate
        }
