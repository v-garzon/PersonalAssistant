"""
Hotword Detection System
Detecta la palabra de activación "oye asistente"

⚠️ SEMANA 3 - TO BE IMPLEMENTED
Este módulo es un placeholder para Semana 3
Actualmente no funcional - usar push-to-talk
"""

import asyncio
from typing import Optional, Callable

# Porcupine import (descomentar en Semana 3)
# import pvporcupine


class HotwordDetector:
    def __init__(self, config):
        self.config = config
        
        # Configuration
        self.enabled = config.get('audio.hotword.enabled', False)
        self.phrase = config.get('audio.hotword.phrase', 'oye asistente')
        self.sensitivity = config.get('audio.hotword.sensitivity', 0.5)
        
        # State
        self.is_listening = False
        self.porcupine = None
        
        if self.enabled:
            print("⚠️ WARNING: Hotword detection not yet implemented (Semana 3)")
            print("Please use push-to-talk instead")
        else:
            print("Hotword detection disabled (using push-to-talk)")
    
    def start(self, on_hotword_detected: Optional[Callable] = None):
        """
        Inicia la detección de hotword
        
        Args:
            on_hotword_detected: Callback cuando se detecta el hotword
        
        TODO Semana 3:
        1. Instalar pvporcupine: pip install pvporcupine
        2. Crear cuenta en Picovoice Console (https://console.picovoice.ai/)
        3. Obtener Access Key
        4. Crear o entrenar keyword "oye asistente"
        5. Implementar detector usando Porcupine API
        
        Ejemplo de implementación:
        ```python
        import pvporcupine
        
        self.porcupine = pvporcupine.create(
            access_key='YOUR_ACCESS_KEY',
            keywords=['jarvis'],  # o custom keyword file
            sensitivities=[self.sensitivity]
        )
        ```
        """
        if not self.enabled:
            print("Hotword detection is disabled")
            return
        
        raise NotImplementedError("Hotword detection - Implement in Semana 3")
    
    def stop(self):
        """
        Detiene la detección de hotword
        
        TODO Semana 3: Implementar cleanup de Porcupine
        """
        if not self.enabled:
            return
        
        raise NotImplementedError("Hotword detection - Implement in Semana 3")
    
    async def listen_for_hotword(self) -> bool:
        """
        Escucha por el hotword de forma asíncrona
        
        Returns:
            True cuando se detecta el hotword
        
        TODO Semana 3: Implementar loop de escucha
        
        Pseudocódigo:
        ```python
        while self.is_listening:
            audio_frame = read_audio_from_mic()
            keyword_index = self.porcupine.process(audio_frame)
            
            if keyword_index >= 0:
                return True
            
            await asyncio.sleep(0.01)
        ```
        """
        raise NotImplementedError("Hotword detection - Implement in Semana 3")
    
    def get_status(self) -> dict:
        """Retorna el estado actual del detector"""
        return {
            'enabled': self.enabled,
            'phrase': self.phrase,
            'sensitivity': self.sensitivity,
            'is_listening': self.is_listening,
            'implemented': False  # Cambiar a True en Semana 3
        }


# =============================================================================
# SEMANA 3 IMPLEMENTATION NOTES
# =============================================================================
"""
PASOS PARA IMPLEMENTAR HOTWORD DETECTION:

1. INSTALACIÓN:
   pip install pvporcupine

2. SETUP PICOVOICE:
   - Crear cuenta: https://console.picovoice.ai/
   - Obtener Access Key (gratis para dev, $55/mes para producción)
   - Crear keyword "oye asistente" o usar keyword pre-entrenado

3. CÓDIGO BÁSICO:
   
   import pvporcupine
   import sounddevice as sd
   
   porcupine = pvporcupine.create(
       access_key='YOUR_ACCESS_KEY_HERE',
       keywords=['jarvis'],  # o path a .ppn custom
       sensitivities=[0.5]
   )
   
   def audio_callback(indata, frames, time, status):
       pcm = indata.flatten()
       keyword_index = porcupine.process(pcm)
       if keyword_index >= 0:
           print("Hotword detected!")
   
   with sd.InputStream(
       channels=1,
       samplerate=porcupine.sample_rate,
       blocksize=porcupine.frame_length,
       callback=audio_callback
   ):
       while True:
           pass

4. INTEGRACIÓN CON MAIN.PY:
   - Reemplazar push_to_talk con hotword detector
   - Mantener push-to-talk como fallback
   - Añadir configuración para switch entre modos

5. TESTING:
   - Testear en ambiente silencioso primero
   - Luego testear en lab con ruido
   - Ajustar sensitivity basándose en false positives/negatives
   - Medir latencia de detección

6. CONSIDERACIONES:
   - Porcupine requiere keyword file (.ppn)
   - "oye asistente" puede necesitar entrenamiento custom
   - Alternative: usar keyword pre-entrenado como "jarvis" o "computer"
   - Latencia típica: 50-150ms

7. COSTE:
   - Desarrollo: Gratis
   - Producción: $55/mes (o buscar alternativa open-source)
   - Alternative open-source: Snowboy (deprecated pero funciona)
"""
