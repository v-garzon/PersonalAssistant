# Asistente de Voz - Fase 0

**Conversación con Interrupciones**

## Estado: Fase 0 - Semanas 1-3

### Objetivos de Fase 0
- ✅ Push-to-talk (cmd+space)
- ✅ VAD para interrupciones
- ✅ Whisper STT (small)
- ✅ Llama 3.2 3B (solo conversación)
- ✅ macOS TTS
- ✅ Sistema de interrupciones (Enfoque A)
- ✅ Buffer simple de contexto (15-20 mensajes)
- ✅ Logging exhaustivo
- ⏳ Hotword detection (Semana 3)

---

## Instalación

### Requisitos Previos
- macOS (Tahoe 26.2 o compatible)
- Python 3.11+
- 2-3GB RAM disponible
- Micrófono y altavoces

### Paso 1: Instalar Ollama

```bash
# Instalar Ollama
brew install ollama

# Iniciar servicio
ollama serve &

# Descargar modelo Llama 3.2 3B (Q4_K_M quantization)
ollama pull llama3.2:3b
```

### Paso 2: Setup del Proyecto

```bash
# Navegar al directorio
cd /Users/victorgarzon/Desktop/Assistant

# Crear entorno virtual
python3 -m venv venv

# Activar entorno
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

**⚠️ Nota:** La instalación de Whisper y PyTorch puede tomar 5-10 minutos.

### Paso 3: Configuración

El archivo `config/config.yaml` ya está configurado con valores óptimos para tu sistema:
- Buffer: 20 mensajes
- LLM Profile: production
- Whisper: small
- Push-to-talk: cmd+space

**No necesitas cambiar nada para empezar.**

---

## Uso

### Iniciar el Asistente

```bash
# Activar entorno (si no está activo)
source venv/bin/activate

# Ejecutar
python src/main.py
```

### Interacción

1. **Presiona `cmd+space`** para activar el micrófono
2. **Habla** tu mensaje
3. **Suelta la tecla** cuando termines
4. El asistente responde
5. **Puedes interrumpir** hablando mientras responde

### Comandos Especiales

- **"salir"** / **"exit"** / **"chao"** - Terminar sesión
- **Ctrl+C** - Forzar salida

---

## Testing - Test 1-100

Tu primer test para validar interrupciones y contexto:

### Ejecutar Test Manual

```bash
python src/main.py
```

**Secuencia de test:**

1. Presiona cmd+space y di: **"cuenta del 1 al 100"**
2. **Mientras cuenta**, presiona cmd+space y di: **"para"**
3. Presiona cmd+space y di: **"cuenta hacia atrás desde donde te quedaste"**
4. **Interrumpe de nuevo** y di: **"cuenta hacia adelante de dos en dos"**

**Lo que valida:**
- ✅ Interrupciones funcionan
- ✅ Contexto se mantiene (recuerda el último número)
- ✅ Cambios de dirección y reglas
- ✅ Latencia tolerable

### Script Automático de Tests

```bash
# Test de latencias
python tests/test_latency.py

# Test manual guiado (próximamente)
python scripts/test_counting.py
```

---

## Logs

Los logs se guardan automáticamente:

### Session Logs
```
logs/sessions/session_YYYYMMDD_HHMMSS.log
```

**Contiene:**
- Cada interacción con timestamps
- Latencias de cada componente
- Contexto usado en cada mensaje
- Token counts
- Interrupciones detectadas

**Ejemplo:**
```
[14:32:18.234] USER_INPUT (latency: VAD=0.05s, STT=0.82s)
Transcription: "cuenta del uno al cien"
Context used: [] (empty, first message)

[14:32:19.456] LLM_RESPONSE (latency: 1.12s)
Response: "Empiezo a contar: 1, 2, 3, 4, 5..."
Token count: 245

[14:32:23.123] INTERRUPTION_DETECTED
VAD trigger: 0.87 confidence
TTS cancelled at: "...34, 35"
```

---

## Configuración Avanzada

### Cambiar Perfil de LLM

Edita `config/config.yaml`:

```yaml
llm:
  active_profile: "testing"  # testing, production, conversational
```

**Perfiles disponibles:**

| Perfil | Temperatura | Max Tokens | Latencia | Uso |
|--------|-------------|------------|----------|-----|
| testing | 0.1 | 50 | 0.3-0.6s | Respuestas muy cortas para validación |
| production | 0.3 | 150 | 0.8-1.5s | Balance calidad/velocidad (default) |
| conversational | 0.7 | 250 | 1.5-2.5s | Natural y expresivo |

### Ajustar VAD

Si tienes muchos falsos positivos/negativos:

```yaml
audio:
  vad:
    aggressiveness: 2  # 0-3, higher = más agresivo filtrado
```

- **0**: Más sensible (detecta más habla, más falsos positivos)
- **3**: Menos sensible (filtra más ruido, puede perder habla)

---

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# Verificar que Ollama está corriendo
ps aux | grep ollama

# Si no está corriendo
ollama serve &
```

### "Model not found"
```bash
# Descargar el modelo
ollama pull llama3.2:3b

# Verificar modelos disponibles
ollama list
```

### Latencia >3s consistentemente

1. Cambiar a perfil **testing**:
   ```yaml
   active_profile: "testing"
   ```

2. Verificar RAM disponible:
   ```bash
   vm_stat | head -5
   ```

3. Cerrar aplicaciones pesadas (Chrome, etc)

### Interrupciones no funcionan

1. Verificar micrófono tiene permisos
2. Ajustar `vad.aggressiveness` a 1 (más sensible)
3. Revisar logs para ver VAD confidence

### Whisper muy lento

Cambiar a modelo más ligero:
```yaml
audio:
  stt:
    model: "base"  # en vez de "small"
```

---

## Métricas Objetivo - Fase 0

Al finalizar Fase 0, debes tener:

### Latencias
- ✅ VAD + STT + LLM + TTS: **<3s (p95)**
- ✅ Detección de interrupción: **<200ms**

### Reliability
- ✅ VAD false positive rate: **<5%**
- ✅ Interrupciones exitosas: **>85%**

### Stability
- ✅ Uptime 1 hora: **>95%**
- ✅ Crashes en 20 interacciones: **0**

---

## Próximos Pasos

### Semana 3: Hotword Detection

1. Instalar Porcupine:
   ```bash
   pip install pvporcupine
   ```

2. Crear cuenta en [Picovoice Console](https://console.picovoice.ai/)

3. Obtener Access Key

4. Implementar en `src/audio/hotword.py` (ver TODOs)

5. Configurar:
   ```yaml
   audio:
     hotword:
       enabled: true
     push_to_talk:
       enabled: false
   ```

---

## Soporte

### Logs para Debugging
```bash
# Ver logs en tiempo real
tail -f logs/sessions/session_*.log

# Buscar errores
grep ERROR logs/sessions/session_*.log
```

### Performance Profiling
```bash
# Medir latencias
python tests/test_latency.py
```

---

## Versión

**Fase 0** - v0.1.0  
Fecha: 2025-02-06

---

**¡Listo para empezar! 🚀**

```bash
python src/main.py
```
