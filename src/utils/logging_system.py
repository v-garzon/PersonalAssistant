"""
Logging System
Sistema de logging exhaustivo para Fase 0 con tracking de:
- Latencias de cada componente
- Contexto usado en cada mensaje
- Tokens
- Interrupciones
- Todo timestamped
"""

import structlog
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
import json


class AssistantLogger:
    def __init__(self, config):
        self.config = config
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_file = None
        
        # Setup structlog
        structlog.configure(
            processors=[
                structlog.stdlib.add_log_level,
                structlog.stdlib.add_logger_name,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.dev.ConsoleRenderer() if config.get('logging.console') else structlog.processors.JSONRenderer(),
            ],
            wrapper_class=structlog.stdlib.BoundLogger,
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
        )
        
        # Setup standard logging
        log_level = getattr(logging, config.get('logging.level', 'INFO'))
        logging.basicConfig(level=log_level, format='%(message)s')
        
        self.logger = structlog.get_logger()
        
        # Setup session logging
        if config.get('logging.session_logs'):
            self._setup_session_log()
        
        self.log_session_start()
    
    def _setup_session_log(self):
        """Configura el archivo de log de sesión"""
        session_path_template = self.config.get('logging.session_path', 'logs/sessions/session_{datetime}.log')
        session_path = session_path_template.replace('{datetime}', self.session_id)
        
        self.session_file = Path(session_path)
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
    
    def _write_session_log(self, message: str):
        """Escribe en el archivo de sesión"""
        if self.session_file:
            with open(self.session_file, 'a', encoding='utf-8') as f:
                f.write(message + '\n')
    
    def log_session_start(self):
        """Log del inicio de sesión con configuración"""
        timestamp = datetime.now().isoformat()
        
        header = f"""
{'='*80}
SESSION START: {timestamp}
Session ID: {self.session_id}
{'='*80}
Config:
  LLM Model: {self.config.get('llm.model')}
  LLM Profile: {self.config.get('llm.active_profile')}
  Whisper Model: {self.config.get('audio.stt.model')}
  Push-to-talk: {self.config.get('audio.push_to_talk.enabled')}
  Hotword: {self.config.get('audio.hotword.enabled')}
  Buffer Size: {self.config.get('conversation.buffer_size')}
{'='*80}

"""
        self._write_session_log(header)
        self.logger.info("session_start", session_id=self.session_id)
    
    def log_user_input(self, transcription: str, latencies: Dict[str, float], context_used: List[Dict]):
        """Log de input del usuario"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        session_msg = f"""[{timestamp}] USER_INPUT
Transcription: "{transcription}"
Latencies:
  VAD: {latencies.get('vad', 0):.3f}s
  STT: {latencies.get('stt', 0):.3f}s
  Total: {latencies.get('total', 0):.3f}s
Context used: {len(context_used)} messages
Context: {json.dumps([{"role": m["role"], "content": m["content"][:50] + "..." if len(m["content"]) > 50 else m["content"]} for m in context_used], ensure_ascii=False, indent=2)}

"""
        self._write_session_log(session_msg)
        
        self.logger.info(
            "user_input",
            transcription=transcription,
            **latencies,
            context_size=len(context_used)
        )
    
    def log_llm_response(self, response: str, latency: float, context_after: List[Dict], token_count: Optional[int] = None):
        """Log de respuesta del LLM"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        session_msg = f"""[{timestamp}] LLM_RESPONSE
Response: "{response[:200]}{'...' if len(response) > 200 else ''}"
Latency: {latency:.3f}s
Context after: {len(context_after)} messages
Token count: {token_count if token_count else 'N/A'}

"""
        self._write_session_log(session_msg)
        
        log_data = {
            "llm_response": True,
            "latency": latency,
            "context_size": len(context_after),
            "response_length": len(response)
        }
        
        if token_count:
            log_data["token_count"] = token_count
        
        self.logger.info("llm_response", **log_data)
    
    def log_interruption(self, interrupted_at: str, vad_confidence: float):
        """Log de interrupción detectada"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        session_msg = f"""[{timestamp}] INTERRUPTION_DETECTED
VAD confidence: {vad_confidence:.2f}
TTS cancelled at: "{interrupted_at[:100]}"

"""
        self._write_session_log(session_msg)
        
        self.logger.warning(
            "interruption_detected",
            vad_confidence=vad_confidence,
            interrupted_text=interrupted_at[:50]
        )
    
    def log_error(self, error_type: str, error_msg: str, traceback: Optional[str] = None):
        """Log de error"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        session_msg = f"""[{timestamp}] ERROR
Type: {error_type}
Message: {error_msg}
"""
        if traceback:
            session_msg += f"Traceback:\n{traceback}\n"
        
        session_msg += "\n"
        self._write_session_log(session_msg)
        
        self.logger.error(
            "error_occurred",
            error_type=error_type,
            error_message=error_msg
        )
    
    def log_system_event(self, event_type: str, details: Dict[str, Any]):
        """Log de eventos del sistema (ej: cambio de config, resumen de contexto)"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        
        session_msg = f"""[{timestamp}] SYSTEM_EVENT: {event_type}
Details: {json.dumps(details, ensure_ascii=False, indent=2)}

"""
        self._write_session_log(session_msg)
        
        self.logger.info(
            "system_event",
            event_type=event_type,
            **details
        )
    
    def log_latency_summary(self, latencies: Dict[str, List[float]]):
        """Log de resumen de latencias al final de sesión"""
        summary = "\n" + "="*80 + "\n"
        summary += "LATENCY SUMMARY\n"
        summary += "="*80 + "\n"
        
        for component, times in latencies.items():
            if times:
                avg = sum(times) / len(times)
                p50 = sorted(times)[len(times)//2]
                p95 = sorted(times)[int(len(times)*0.95)] if len(times) > 1 else times[0]
                summary += f"{component}:\n"
                summary += f"  Average: {avg:.3f}s\n"
                summary += f"  P50: {p50:.3f}s\n"
                summary += f"  P95: {p95:.3f}s\n"
                summary += f"  Min: {min(times):.3f}s\n"
                summary += f"  Max: {max(times):.3f}s\n"
        
        summary += "="*80 + "\n"
        self._write_session_log(summary)
    
    def log_session_end(self, stats: Optional[Dict[str, Any]] = None):
        """Log del final de sesión"""
        timestamp = datetime.now().isoformat()
        
        footer = f"""
{'='*80}
SESSION END: {timestamp}
"""
        if stats:
            footer += f"Statistics:\n{json.dumps(stats, indent=2)}\n"
        
        footer += "="*80 + "\n"
        
        self._write_session_log(footer)
        self.logger.info("session_end", session_id=self.session_id, **({} if not stats else stats))


# Global logger instance
_logger_instance = None


def get_logger():
    """Obtiene la instancia global del logger"""
    global _logger_instance
    if _logger_instance is None:
        from utils.config_loader import get_config
        config = get_config()
        _logger_instance = AssistantLogger(config)
    return _logger_instance
