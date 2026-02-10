"""
Conversation Context
Gestiona el buffer de contexto conversacional (buffer simple)
"""

from collections import deque
from typing import List, Dict, Optional


class ConversationContext:
    def __init__(self, config):
        self.config = config
        
        # Buffer configuration
        self.buffer_size = config.get('conversation.buffer_size', 20)
        self.system_prompt = config.get('conversation.system_prompt', '')
        
        # Message buffer (FIFO)
        self.messages = deque(maxlen=self.buffer_size)
        
        # Always keep system message
        if self.system_prompt:
            self.system_message = {
                "role": "system",
                "content": self.system_prompt
            }
        else:
            self.system_message = None
        
        print(f"Conversation context initialized with buffer size: {self.buffer_size}")
    
    def add_user_message(self, content: str):
        """Añade un mensaje del usuario al contexto"""
        self.messages.append({
            "role": "user",
            "content": content
        })
    
    def add_assistant_message(self, content: str):
        """Añade una respuesta del asistente al contexto"""
        self.messages.append({
            "role": "assistant",
            "content": content
        })
    
    def get_messages_for_llm(self) -> List[Dict[str, str]]:
        """
        Retorna los mensajes en formato para el LLM
        Incluye system message + buffer de conversación
        
        Returns:
            Lista de mensajes en formato [{"role": "...", "content": "..."}]
        """
        messages = []
        
        # Add system message first
        if self.system_message:
            messages.append(self.system_message)
        
        # Add conversation history
        messages.extend(list(self.messages))
        
        return messages
    
    def get_last_n_messages(self, n: int) -> List[Dict[str, str]]:
        """
        Obtiene los últimos N mensajes
        
        Args:
            n: Número de mensajes a obtener
            
        Returns:
            Lista de los últimos N mensajes
        """
        messages_list = list(self.messages)
        return messages_list[-n:] if len(messages_list) >= n else messages_list
    
    def get_context_size(self) -> int:
        """Retorna el número de mensajes en el buffer (sin contar system)"""
        return len(self.messages)
    
    def clear(self):
        """Limpia todo el contexto conversacional"""
        self.messages.clear()
        print("Conversation context cleared")
    
    def get_conversation_summary(self) -> Dict:
        """
        Retorna un resumen del contexto actual
        
        Returns:
            Dict con estadísticas del contexto
        """
        user_messages = sum(1 for m in self.messages if m['role'] == 'user')
        assistant_messages = sum(1 for m in self.messages if m['role'] == 'assistant')
        
        total_chars = sum(len(m['content']) for m in self.messages)
        
        return {
            'total_messages': len(self.messages),
            'user_messages': user_messages,
            'assistant_messages': assistant_messages,
            'total_characters': total_chars,
            'buffer_utilization': len(self.messages) / self.buffer_size
        }
    
    def export_conversation(self) -> List[Dict[str, str]]:
        """
        Exporta la conversación completa (útil para logging)
        
        Returns:
            Lista completa de mensajes incluyendo system
        """
        return self.get_messages_for_llm()
