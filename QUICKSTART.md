# 🚀 Quickstart - Asistente Fase 0

## Instalación Rápida (5 minutos)

```bash
cd /Users/victorgarzon/Desktop/Assistant
./setup.sh
```

El script instalará automáticamente:
- Ollama
- Llama 3.2 3B (Q4_K_M)
- Dependencias Python
- Ejecutará test de latencias

---

## Uso Inmediato

```bash
# Activar entorno
source venv/bin/activate

# Iniciar asistente
python src/main.py
```

**Interacción:**
1. Presiona `cmd+space` 
2. Habla tu mensaje
3. Suelta la tecla
4. El asistente responde
5. Puedes interrumpir hablando mientras responde

---

## Test 1-100

Primer test para validar que todo funciona:

```bash
python scripts/test_counting.py
```

Sigue las instrucciones del test guiado (3-5 min).

---

## Configuración Rápida

Edita `config/config.yaml`:

### Cambiar velocidad del asistente

```yaml
llm:
  active_profile: "testing"  # Más rápido (0.3-0.6s)
```

### Ajustar sensibilidad del micrófono

```yaml
audio:
  vad:
    aggressiveness: 1  # 0=muy sensible, 3=poco sensible
```

---

## Troubleshooting Rápido

### No conecta con Ollama
```bash
ollama serve &
```

### Latencia muy alta
```yaml
# En config.yaml
llm:
  active_profile: "testing"
```

### Interrupciones no funcionan
```yaml
# En config.yaml
audio:
  vad:
    aggressiveness: 1
```

---

## Logs

```bash
# Ver última sesión
ls -lt logs/sessions/ | head -1

# Ver en tiempo real
tail -f logs/sessions/session_*.log
```

---

## Métricas Objetivo

- ✅ Latencia total: <3s (p95)
- ✅ Interrupciones: >85% éxito
- ✅ 0 crashes en 20 interacciones

---

## Próximo Paso

Una vez que el test 1-100 pase al 100%:

**Semana 3:** Implementar hotword detection

Ver instrucciones en `src/audio/hotword.py`

---

**¿Problemas?** Revisa `README_FASE0.md` para guía completa
