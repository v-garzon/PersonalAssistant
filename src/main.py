"""
Asistente de Voz - Fase 0
Entry point principal del asistente

Fase 0: Conversación con Interrupciones
- Push-to-talk (cmd+space)
- VAD para interrupciones
- Whisper STT
- Llama 3.2 3B LLM (solo conversación)
- macOS TTS
- Buffer simple de contexto
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

# Imports
from utils.config_loader import get_config
from utils.logging_system import get_logger
from audio.vad import VADSystem
from audio.stt import WhisperSTT
from audio.tts import MacOSTTS
from audio.push_to_talk import PushToTalkSystem
from audio.hotword import HotwordDetector
from audio.interruption import InterruptionSystem
from llm.llama_client import LlamaClient
from conversation.context import ConversationContext
from conversation.manager import ConversationManager


class VoiceAssistant:
    def __init__(self):
        print("="*60)
        print("🤖 Asistente de Voz - Fase 0")
        print("="*60)
        
        # Load configuration
        print("\n📋 Loading configuration...")
        self.config = get_config()
        
        # Initialize logger
        print("📝 Initializing logger...")
        self.logger = get_logger()
        
        # Initialize components
        print("\n🔧 Initializing components...")
        self._initialize_components()
        
        # State
        self.is_running = False
        
        print("\n✅ Initialization complete!")
        print("="*60)
    
    def _initialize_components(self):
        """Initialize all system components"""
        
        # Audio components
        print("  - VAD...")
        self.vad = VADSystem(self.config)
        
        print("  - STT (Whisper)...")
        self.stt = WhisperSTT(self.config)
        
        print("  - TTS (macOS say)...")
        self.tts = MacOSTTS(self.config)
        
        # Activation method
        if self.config.get('audio.hotword.enabled'):
            print("  - Hotword detector...")
            self.activation = HotwordDetector(self.config)
        else:
            print("  - Push-to-talk...")
            self.activation = PushToTalkSystem(self.config)
        
        # LLM
        print("  - LLM (Llama)...")
        self.llm = LlamaClient(self.config)
        
        # Conversation
        print("  - Conversation context...")
        self.context = ConversationContext(self.config)
        
        # Interruption system
        print("  - Interruption system...")
        self.interruption = InterruptionSystem(
            self.vad, self.tts, self.stt, self.config
        )
        
        # Conversation manager
        print("  - Conversation manager...")
        self.conversation = ConversationManager(
            self.vad, self.stt, self.tts, self.llm,
            self.context, self.interruption, self.logger, self.config
        )
    
    async def run(self):
        """Main loop del asistente"""
        self.is_running = True
        
        print("\n" + "="*60)
        print("🚀 Assistant is ready!")
        print("="*60)
        
        if isinstance(self.activation, PushToTalkSystem):
            print(f"\n💡 Press {self.config.get('audio.push_to_talk.key')} to talk")
            print("💡 Say 'salir' or 'exit' to quit")
            print("💡 Press Ctrl+C to force quit\n")
            
            # Start push-to-talk listener
            self.activation.start()
            
            try:
                while self.is_running:
                    # Wait for key press
                    await self.activation.wait_for_press()
                    print("\n[Recording started]")
                    
                    # Process one conversation turn
                    should_continue = await self.conversation.handle_turn()
                    
                    if not should_continue:
                        break
                    
                    # Small delay before next activation
                    await asyncio.sleep(0.5)
                    
            finally:
                self.activation.stop()
        
        else:
            # Hotword mode (Semana 3)
            print("\n💡 Waiting for hotword: 'oye asistente'")
            print("💡 Say 'salir' to quit\n")
            
            try:
                while self.is_running:
                    # Wait for hotword
                    detected = await self.activation.listen_for_hotword()
                    
                    if detected:
                        print("\n[Hotword detected]")
                        
                        # Process conversation turn
                        should_continue = await self.conversation.handle_turn()
                        
                        if not should_continue:
                            break
                        
            except NotImplementedError:
                print("\n❌ Hotword not implemented yet")
                print("Please set audio.hotword.enabled: false in config.yaml")
                print("and use push-to-talk instead")
    
    def shutdown(self):
        """Clean shutdown"""
        print("\n" + "="*60)
        print("👋 Shutting down...")
        print("="*60)
        
        self.is_running = False
        
        # Get stats
        stats = self.conversation.get_stats()
        
        # Log session end
        self.logger.log_session_end(stats)
        
        print("\n📊 Session Statistics:")
        print(f"  Messages: {stats['context_stats']['total_messages']}")
        print(f"  User: {stats['context_stats']['user_messages']}")
        print(f"  Assistant: {stats['context_stats']['assistant_messages']}")
        print(f"  LLM Profile: {stats['llm_profile']}")
        
        print("\n✅ Goodbye!")


async def main():
    """Entry point"""
    assistant = None
    
    try:
        # Create assistant
        assistant = VoiceAssistant()
        
        # Run
        await assistant.run()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user (Ctrl+C)")
    
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if assistant:
            assistant.shutdown()


if __name__ == "__main__":
    # Run main
    asyncio.run(main())
