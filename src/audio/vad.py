"""
Voice Activity Detection (VAD)
Detecta cuando el usuario está hablando
Usado para: activación y detección de interrupciones
"""

import webrtcvad
import collections
import numpy as np
from typing import Generator


class VADSystem:
    def __init__(self, config):
        self.config = config
        
        # VAD configuration
        self.sample_rate = config.get('audio.vad.sample_rate', 16000)
        self.frame_duration = config.get('audio.vad.frame_duration_ms', 30)  # ms
        self.aggressiveness = config.get('audio.vad.aggressiveness', 2)
        
        # Initialize WebRTC VAD
        self.vad = webrtcvad.Vad(self.aggressiveness)
        
        # Frame size in bytes
        self.frame_size = int(self.sample_rate * self.frame_duration / 1000)
        
        # Buffering for interruption detection
        self.num_padding_frames = 10  # frames to keep detecting speech
        self.ring_buffer = collections.deque(maxlen=self.num_padding_frames)
    
    def is_speech(self, audio_chunk: bytes) -> bool:
        """
        Determina si un chunk de audio contiene habla
        
        Args:
            audio_chunk: Audio en formato bytes, 16-bit PCM
            
        Returns:
            True si se detecta habla, False si no
        """
        try:
            is_speech = self.vad.is_speech(audio_chunk, self.sample_rate)
            return is_speech
        except Exception as e:
            # Si hay error en VAD, asumimos que no es habla
            return False
    
    def detect_speech_in_stream(self, audio_generator: Generator[bytes, None, None]) -> bool:
        """
        Detecta habla en un stream de audio
        Usa un ring buffer para evitar falsos positivos
        
        Args:
            audio_generator: Generador que yield chunks de audio
            
        Returns:
            True si se detecta habla sostenida, False si no
        """
        triggered = False
        self.ring_buffer.clear()
        
        for audio_chunk in audio_generator:
            is_speech = self.is_speech(audio_chunk)
            self.ring_buffer.append((audio_chunk, is_speech))
            
            # Count speech frames in buffer
            num_voiced = sum([1 for _, speech in self.ring_buffer if speech])
            
            # If we have enough speech frames, trigger
            if not triggered:
                if num_voiced > 0.5 * self.ring_buffer.maxlen:
                    triggered = True
                    return True
            else:
                # Once triggered, stay triggered until silence
                if num_voiced < 0.3 * self.ring_buffer.maxlen:
                    triggered = False
                    return False
        
        return triggered
    
    def get_frame_duration_samples(self) -> int:
        """Retorna el número de samples por frame"""
        return self.frame_size
    
    def get_frame_duration_bytes(self) -> int:
        """Retorna el número de bytes por frame (16-bit PCM = 2 bytes per sample)"""
        return self.frame_size * 2
    
    def chunk_audio_stream(self, audio_data: bytes) -> list:
        """
        Divide audio data en chunks del tamaño correcto para VAD
        
        Args:
            audio_data: Audio completo en bytes
            
        Returns:
            Lista de chunks
        """
        chunk_size = self.get_frame_duration_bytes()
        chunks = []
        
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i + chunk_size]
            if len(chunk) == chunk_size:
                chunks.append(chunk)
        
        return chunks
    
    def get_confidence(self, audio_chunk: bytes) -> float:
        """
        Retorna un valor de confianza aproximado de que hay habla
        (WebRTC VAD no da confidence directamente, esto es una aproximación)
        
        Args:
            audio_chunk: Chunk de audio
            
        Returns:
            Float entre 0.0 y 1.0 (aproximado)
        """
        # WebRTC VAD es binario, pero podemos aproximar mirando energía
        is_speech = self.is_speech(audio_chunk)
        
        if not is_speech:
            return 0.0
        
        # Calcular energía del audio como proxy de confidence
        try:
            audio_array = np.frombuffer(audio_chunk, dtype=np.int16)
            energy = np.sqrt(np.mean(audio_array.astype(float)**2))
            # Normalizar a 0-1 (estos valores son aproximados)
            confidence = min(energy / 3000.0, 1.0)
            return confidence
        except:
            return 0.5 if is_speech else 0.0
