"""
Conversation Manager
Coordina el flujo conversacional completo:
- Captura audio
- Transcribe
- Genera respuesta con LLM
- Habla (con interrupciones)
- Mantiene contexto
"""

import asyncio
import sounddevice as sd
import numpy as np
import time
from typing import Optional, Tuple


class ConversationManager:
    def __init__(self, vad, stt, tts, llm_client, context, interruption_system, logger, config):
        self.vad = vad
        self.stt = stt
        self.tts = tts
        self.llm = llm_client
        self.context = context
        self.interruption = interruption_system
        self.logger = logger
        self.config = config
        
        # Audio configuration
        self.sample_rate = config.get('audio.vad.sample_rate', 16000)
        self.max_recording_duration = config.get('performance.max_stt_duration', 30)
        
        print("Conversation manager initialized")
    
    async def capture_audio(self, duration: Optional[float] = None) -> Tuple[np.ndarray, float]:
        """
        Captura audio del micrófono hasta que el usuario deje de hablar
        
        Args:
            duration: Duración máxima en segundos (None = hasta silencio)
            
        Returns:
            Tuple de (audio_array, latency)
        """
        start_time = time.time()
        
        frame_size = self.vad.get_frame_duration_samples()
        audio_frames = []
        silence_frames = 0
        max_silence = 20  # ~0.6s de silencio
        
        stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype='int16',
            blocksize=frame_size
        )
        
        with stream:
            # Wait for speech to start
            speech_started = False
            
            while True:
                audio_data, overflowed = stream.read(frame_size)
                
                if overflowed:
                    continue
                
                audio_bytes = audio_data.tobytes()
                is_speech = self.vad.is_speech(audio_bytes)
                
                if is_speech:
                    speech_started = True
                    audio_frames.append(audio_data)
                    silence_frames = 0
                elif speech_started:
                    audio_frames.append(audio_data)  # Include trailing audio
                    silence_frames += 1
                    
                    # Stop after sustained silence
                    if silence_frames > max_silence:
                        break
                
                # Max duration check
                if duration and (time.time() - start_time) > duration:
                    break
                
                # Absolute max check
                if (time.time() - start_time) > self.max_recording_duration:
                    break
                
                await asyncio.sleep(0.01)
        
        # Concatenate audio
        if audio_frames:
            audio_array = np.concatenate(audio_frames, axis=0).flatten()
        else:
            audio_array = np.array([])
        
        latency = time.time() - start_time
        return audio_array, latency
    
    async def process_user_input(self) -> Optional[str]:
        """
        Captura y transcribe input del usuario
        
        Returns:
            Texto transcrito o None si error
        """
        latencies = {}
        
        # Capture audio
        print("🎤 Listening...")
        audio_array, capture_latency = await self.capture_audio()
        latencies['vad'] = capture_latency
        
        if len(audio_array) == 0:
            print("No audio captured")
            return None
        
        # Transcribe
        print("📝 Transcribing...")
        audio_float = audio_array.astype(np.float32) / 32768.0
        text, stt_latency = self.stt.transcribe(audio_float)
        latencies['stt'] = stt_latency
        latencies['total'] = capture_latency + stt_latency
        
        if not text:
            print("No speech detected")
            return None
        
        print(f"User: {text}")
        
        # Log
        self.logger.log_user_input(
            transcription=text,
            latencies=latencies,
            context_used=self.context.get_messages_for_llm()
        )
        
        return text
    
    async def generate_response(self, user_input: str) -> Optional[str]:
        """
        Genera respuesta del LLM basada en el input del usuario
        
        Args:
            user_input: Texto del usuario
            
        Returns:
            Respuesta del asistente o None si error
        """
        # Add user message to context
        self.context.add_user_message(user_input)
        
        # Get messages for LLM
        messages = self.context.get_messages_for_llm()
        
        # Generate response
        print("🤖 Thinking...")
        response, latency, token_count = self.llm.generate(messages)
        
        if not response:
            print("No response from LLM")
            return None
        
        # Add assistant message to context
        self.context.add_assistant_message(response)
        
        # Log
        self.logger.log_llm_response(
            response=response,
            latency=latency,
            context_after=self.context.get_messages_for_llm(),
            token_count=token_count
        )
        
        print(f"Assistant: {response}")
        
        return response
    
    async def speak_response(self, response: str) -> Optional[str]:
        """
        Habla la respuesta del asistente (con interrupciones)
        
        Args:
            response: Texto a hablar
            
        Returns:
            None si completó sin interrupción
            Texto del usuario si fue interrumpido
        """
        print("🔊 Speaking...")
        
        # Speak with interruption support
        user_interruption = await self.interruption.speak_interruptible(response)
        
        if user_interruption:
            # User interrupted
            interrupted_at = self.interruption.get_interrupted_at()
            vad_confidence = 0.8  # Placeholder, VAD no da confidence directamente
            
            print(f"⚠️ Interrupted at: {interrupted_at[:50]}...")
            print(f"User said: {user_interruption}")
            
            # Log interruption
            self.logger.log_interruption(
                interrupted_at=interrupted_at,
                vad_confidence=vad_confidence
            )
            
            return user_interruption
        
        return None
    
    async def handle_turn(self) -> bool:
        """
        Maneja un turno completo de conversación:
        1. Captura input del usuario
        2. Genera respuesta
        3. Habla respuesta
        4. Maneja interrupciones
        
        Returns:
            True si debe continuar, False si debe terminar
        """
        try:
            # Get user input
            user_input = await self.process_user_input()
            
            if not user_input:
                return True
            
            # Check for exit commands
            if user_input.lower() in ['salir', 'adiós', 'chao', 'terminar', 'exit']:
                print("👋 Goodbye!")
                return False
            
            # Generate response
            response = await self.generate_response(user_input)
            
            if not response:
                return True
            
            # Speak response
            interruption = await self.speak_response(response)
            
            # If interrupted, process the interruption
            if interruption:
                # The interruption text is already captured
                # Process it as a new input
                response = await self.generate_response(interruption)
                
                if response:
                    # Speak the response to the interruption
                    await self.speak_response(response)
            
            return True
            
        except KeyboardInterrupt:
            print("\n👋 Interrupted by user")
            return False
        
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            
            self.logger.log_error(
                error_type=type(e).__name__,
                error_msg=str(e),
                traceback=error_trace
            )
            
            print(f"❌ Error: {e}")
            return True
    
    def get_stats(self) -> dict:
        """Retorna estadísticas de la conversación"""
        return {
            'context_stats': self.context.get_conversation_summary(),
            'llm_profile': self.llm.get_current_profile(),
        }
