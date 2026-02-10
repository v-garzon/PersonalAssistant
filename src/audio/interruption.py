"""
Interruption System
Sistema de interrupciones usando Enfoque A:
- TTS habla por chunks (oraciones)
- VAD corre en paralelo detectando habla del usuario
- Si usuario habla, cancela TTS inmediatamente
"""

import asyncio
import sounddevice as sd
import numpy as np
from typing import Optional, Callable
import time


class InterruptionSystem:
    def __init__(self, vad, tts, stt, config):
        self.vad = vad
        self.tts = tts
        self.stt = stt
        self.config = config
        
        # Configuration
        self.sample_rate = config.get('audio.vad.sample_rate', 16000)
        self.min_speech_duration = config.get('audio.interruption.min_speech_duration', 0.3)
        self.vad_check_interval = config.get('audio.interruption.vad_check_interval', 0.1)
        self.chunk_duration = config.get('audio.interruption.chunk_size', 1.0)  # seconds per TTS chunk
        
        # State
        self.is_speaking = False
        self.should_stop = False
        self.interrupted_at_text = ""
        self.audio_buffer = []
        
        print("Interruption system initialized")
    
    async def speak_interruptible(self, text: str) -> Optional[str]:
        """
        Habla el texto de forma interrumpible
        
        Args:
            text: Texto completo a hablar
            
        Returns:
            None si se completó sin interrupción
            String con transcripción del usuario si fue interrumpido
        """
        self.is_speaking = True
        self.should_stop = False
        self.interrupted_at_text = ""
        
        # Split text into sentences/chunks
        sentences = self.tts.split_into_sentences(text)
        
        if not sentences:
            self.is_speaking = False
            return None
        
        # Para cada chunk/oración
        for i, sentence in enumerate(sentences):
            if self.should_stop:
                break
            
            # Save where we are
            self.interrupted_at_text = sentence
            
            # Create tasks: TTS and VAD monitoring
            tts_task = asyncio.create_task(self._speak_chunk(sentence))
            vad_task = asyncio.create_task(self._monitor_for_interruption())
            
            # Wait for either to complete
            done, pending = await asyncio.wait(
                [tts_task, vad_task],
                return_when=asyncio.FIRST_COMPLETED
            )
            
            # If VAD detected speech (interruption)
            if vad_task in done:
                # Cancel TTS immediately
                tts_task.cancel()
                
                try:
                    await tts_task
                except asyncio.CancelledError:
                    pass
                
                # Stop any ongoing audio
                sd.stop()
                
                self.is_speaking = False
                
                # Capture what user is saying
                user_input = await self._capture_user_input()
                return user_input
            
            # If TTS completed normally, cancel VAD task
            if tts_task in done:
                vad_task.cancel()
                try:
                    await vad_task
                except asyncio.CancelledError:
                    pass
        
        self.is_speaking = False
        return None
    
    async def _speak_chunk(self, text: str):
        """Habla un chunk de texto (blocking task)"""
        # Run TTS in executor to not block event loop
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.tts.speak, text)
    
    async def _monitor_for_interruption(self) -> bool:
        """
        Monitorea el micrófono para detectar habla del usuario
        Retorna True si detecta habla
        """
        # Buffer para acumular audio
        speech_frames = []
        silence_frames = 0
        max_silence = int(0.5 / self.vad_check_interval)  # 0.5s de silencio
        
        frame_size = self.vad.get_frame_duration_samples()
        
        # Open audio stream
        stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype='int16',
            blocksize=frame_size
        )
        
        with stream:
            while not self.should_stop:
                # Read audio
                audio_data, overflowed = stream.read(frame_size)
                
                if overflowed:
                    continue
                
                # Convert to bytes for VAD
                audio_bytes = audio_data.tobytes()
                
                # Check if speech
                is_speech = self.vad.is_speech(audio_bytes)
                
                if is_speech:
                    speech_frames.append(audio_data)
                    silence_frames = 0
                    
                    # If we have enough speech, it's an interruption
                    speech_duration = len(speech_frames) * frame_size / self.sample_rate
                    if speech_duration >= self.min_speech_duration:
                        # Save audio for transcription
                        self.audio_buffer = speech_frames.copy()
                        return True
                else:
                    silence_frames += 1
                    
                    # If we had speech but now silence, reset
                    if silence_frames > max_silence and speech_frames:
                        speech_frames = []
                
                # Small delay
                await asyncio.sleep(self.vad_check_interval)
        
        return False
    
    async def _capture_user_input(self) -> str:
        """
        Captura y transcribe lo que el usuario está diciendo
        """
        # If we already have some audio buffered from VAD
        if self.audio_buffer:
            # Continue recording for a bit more
            frame_size = self.vad.get_frame_duration_samples()
            
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='int16',
                blocksize=frame_size
            )
            
            audio_frames = self.audio_buffer.copy()
            silence_frames = 0
            max_silence = 20  # ~0.6s of silence
            
            with stream:
                while True:
                    audio_data, overflowed = stream.read(frame_size)
                    
                    if overflowed:
                        continue
                    
                    audio_bytes = audio_data.tobytes()
                    is_speech = self.vad.is_speech(audio_bytes)
                    
                    if is_speech:
                        audio_frames.append(audio_data)
                        silence_frames = 0
                    else:
                        silence_frames += 1
                        if silence_frames > max_silence:
                            break
                    
                    await asyncio.sleep(0.01)
            
            # Transcribe
            if audio_frames:
                audio_array = np.concatenate(audio_frames, axis=0).flatten()
                text, _ = self.stt.transcribe(audio_array.astype(np.float32) / 32768.0)
                return text
        
        return ""
    
    def get_interrupted_at(self) -> str:
        """Retorna el texto en el que se interrumpió"""
        return self.interrupted_at_text
    
    def is_currently_speaking(self) -> bool:
        """Retorna True si actualmente está hablando"""
        return self.is_speaking
    
    def stop_immediately(self):
        """Para el TTS inmediatamente"""
        self.should_stop = True
        sd.stop()
