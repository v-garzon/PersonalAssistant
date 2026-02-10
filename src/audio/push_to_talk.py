"""
Push-to-Talk System
Detecta cuando el usuario presiona cmd+space para activar el micrófono
"""

from pynput import keyboard
import asyncio
from typing import Callable, Optional
import threading


class PushToTalkSystem:
    def __init__(self, config):
        self.config = config
        
        # Get hotkey from config (default: cmd+space)
        hotkey_str = config.get('audio.push_to_talk.key', 'cmd+space')
        self.hotkey = self._parse_hotkey(hotkey_str)
        
        # State
        self.is_pressed = False
        self.is_enabled = config.get('audio.push_to_talk.enabled', True)
        
        # Callback
        self.on_press_callback: Optional[Callable] = None
        self.on_release_callback: Optional[Callable] = None
        
        # Listener
        self.listener: Optional[keyboard.Listener] = None
        
        # Event for async waiting
        self.press_event = asyncio.Event()
        self.release_event = asyncio.Event()
        
        print(f"Push-to-talk initialized with hotkey: {hotkey_str}")
    
    def _parse_hotkey(self, hotkey_str: str) -> set:
        """
        Parse hotkey string to set of keys
        Ej: 'cmd+space' -> {Key.cmd, Key.space}
        """
        key_mapping = {
            'cmd': keyboard.Key.cmd,
            'ctrl': keyboard.Key.ctrl,
            'alt': keyboard.Key.alt,
            'shift': keyboard.Key.shift,
            'space': keyboard.Key.space,
            'enter': keyboard.Key.enter,
            'tab': keyboard.Key.tab,
        }
        
        parts = hotkey_str.lower().split('+')
        keys = set()
        
        for part in parts:
            part = part.strip()
            if part in key_mapping:
                keys.add(key_mapping[part])
            else:
                # Assume it's a char key
                keys.add(keyboard.KeyCode.from_char(part))
        
        return keys
    
    def _on_press(self, key):
        """Callback when a key is pressed"""
        try:
            # Check if all hotkey keys are currently pressed
            current_keys = set()
            
            # Add this key
            if hasattr(key, 'char'):
                current_keys.add(keyboard.KeyCode.from_char(key.char))
            else:
                current_keys.add(key)
            
            # Check if our hotkey is pressed
            if self.hotkey.issubset(current_keys) or key in self.hotkey:
                if not self.is_pressed:
                    self.is_pressed = True
                    self.press_event.set()
                    
                    if self.on_press_callback:
                        self.on_press_callback()
                        
        except AttributeError:
            pass
    
    def _on_release(self, key):
        """Callback when a key is released"""
        try:
            # Check if any of our hotkey keys was released
            if hasattr(key, 'char'):
                released_key = keyboard.KeyCode.from_char(key.char)
            else:
                released_key = key
            
            if released_key in self.hotkey:
                if self.is_pressed:
                    self.is_pressed = False
                    self.release_event.set()
                    
                    if self.on_release_callback:
                        self.on_release_callback()
                        
        except AttributeError:
            pass
    
    def start(self, on_press: Optional[Callable] = None, on_release: Optional[Callable] = None):
        """
        Inicia el listener de teclado
        
        Args:
            on_press: Callback cuando se presiona la tecla
            on_release: Callback cuando se suelta la tecla
        """
        self.on_press_callback = on_press
        self.on_release_callback = on_release
        
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        
        self.listener.start()
        print("Push-to-talk listener started")
    
    def stop(self):
        """Detiene el listener"""
        if self.listener:
            self.listener.stop()
            print("Push-to-talk listener stopped")
    
    async def wait_for_press(self) -> None:
        """Espera async hasta que se presione la tecla"""
        self.press_event.clear()
        await self.press_event.wait()
    
    async def wait_for_release(self) -> None:
        """Espera async hasta que se suelte la tecla"""
        self.release_event.clear()
        await self.release_event.wait()
    
    def is_active(self) -> bool:
        """Retorna True si la tecla está presionada actualmente"""
        return self.is_pressed
