"""
Test de Conteo 1-100
Script guiado para validar interrupciones y contexto

Este test valida:
- Interrupciones funcionan correctamente
- Contexto se mantiene (recuerda el último número)
- Cambios de dirección
- Cambios de reglas (de dos en dos)
"""

print("""
╔══════════════════════════════════════════════════════════╗
║          TEST DE CONTEO 1-100 (Guiado)                  ║
╚══════════════════════════════════════════════════════════╝

Este test te guiará paso a paso para validar que:
✅ Las interrupciones funcionan
✅ El contexto se mantiene correctamente
✅ El asistente puede cambiar de dirección
✅ El asistente puede cambiar reglas (incrementos)

Duración estimada: 3-5 minutos

Presiona Enter para continuar...
""")
input()

print("""
╔══════════════════════════════════════════════════════════╗
║  PASO 1: Conteo hacia adelante (1→100)                  ║
╚══════════════════════════════════════════════════════════╝

1. Inicia el asistente:
   $ python src/main.py

2. Presiona cmd+space y di:
   "cuenta del uno al cien"

3. El asistente empezará a contar: 1, 2, 3, 4...

4. DÉJALO contar hasta aproximadamente 30-40

""")
input("Presiona Enter cuando hayas completado este paso...")

print("""
╔══════════════════════════════════════════════════════════╗
║  PASO 2: Primera Interrupción                           ║
╚══════════════════════════════════════════════════════════╝

⚠️ MIENTRAS EL ASISTENTE ESTÁ CONTANDO:

1. Presiona cmd+space (interrumpe el conteo)

2. Di: "para"

3. El asistente debería:
   - Parar de contar INMEDIATAMENTE
   - Responder algo como "OK" o "Parado"

✅ Si paró inmediatamente: Las interrupciones funcionan
❌ Si siguió contando: Hay un problema con VAD/interrupciones

""")
result = input("¿El asistente paró inmediatamente? (s/n): ")

if result.lower() != 's':
    print("\n⚠️ PROBLEMA DETECTADO con interrupciones")
    print("Revisa:")
    print("  - VAD aggressiveness en config.yaml")
    print("  - Micrófono tiene permisos")
    print("  - Logs en logs/sessions/")
    print("\nDeten el test aquí y arregla el problema.")
    exit(1)

print("""
╔══════════════════════════════════════════════════════════╗
║  PASO 3: Conteo hacia atrás                             ║
╚══════════════════════════════════════════════════════════╝

1. Presiona cmd+space y di:
   "cuenta hacia atrás desde donde te quedaste"

2. El asistente debería:
   - Recordar el último número (ej: 35)
   - Empezar a contar: 35, 34, 33, 32...

3. DÉJALO contar hacia atrás unos 10-15 números

""")
input("Presiona Enter cuando hayas completado este paso...")

last_number = input("¿Qué número fue el último que escuchaste aproximadamente? (ej: 20): ")

print(f"""
╔══════════════════════════════════════════════════════════╗
║  PASO 4: Segunda Interrupción + Cambio de Regla        ║
╚══════════════════════════════════════════════════════════╝

⚠️ MIENTRAS SIGUE CONTANDO HACIA ATRÁS:

1. Presiona cmd+space (interrumpe de nuevo)

2. Di: "cuenta hacia adelante desde ahí, de dos en dos"

3. El asistente debería:
   - Parar inmediatamente
   - Recordar donde estaba (~{last_number})
   - Empezar a contar: {last_number}, {int(last_number)+2}, {int(last_number)+4}...
   - Contar de 2 en 2

4. Déjalo contar unos números

""")
input("Presiona Enter cuando hayas completado este paso...")

print("""
╔══════════════════════════════════════════════════════════╗
║  PASO 5: Finalizar                                      ║
╚══════════════════════════════════════════════════════════╝

1. Presiona cmd+space y di: "para, gracias"

2. Di: "salir" para cerrar el asistente

""")
input("Presiona Enter cuando hayas finalizado...")

print("""
╔══════════════════════════════════════════════════════════╗
║                    RESULTADOS                            ║
╚══════════════════════════════════════════════════════════╝

Responde las siguientes preguntas sobre tu experiencia:
""")

results = {}

# Pregunta 1
print("\n1. ¿Las interrupciones funcionaron las 2 veces? (s/n)")
results['interruptions'] = input("   ").lower() == 's'

# Pregunta 2  
print("\n2. ¿El asistente recordó el número en el que se quedó? (s/n)")
results['context'] = input("   ").lower() == 's'

# Pregunta 3
print("\n3. ¿Cambió correctamente de dirección (adelante→atrás)? (s/n)")
results['direction'] = input("   ").lower() == 's'

# Pregunta 4
print("\n4. ¿Contó de 2 en 2 correctamente? (s/n)")
results['rule_change'] = input("   ").lower() == 's'

# Pregunta 5
print("\n5. ¿Latencia aceptable (<3s promedio)? (s/n)")
results['latency'] = input("   ").lower() == 's'

# Score
score = sum(results.values())
total = len(results)

print(f"""
╔══════════════════════════════════════════════════════════╗
║                  RESULTADO FINAL                         ║
╚══════════════════════════════════════════════════════════╝

Score: {score}/{total}

""")

if score == total:
    print("🎉 ¡PERFECTO! Fase 0 funcionando al 100%")
    print("\n✅ Interrupciones: PASS")
    print("✅ Contexto: PASS")
    print("✅ Cambio dirección: PASS")
    print("✅ Cambio regla: PASS")
    print("✅ Latencia: PASS")
    print("\n🚀 Listo para continuar con Semana 3 (Hotword)")

elif score >= 4:
    print("✅ MUY BIEN - Sistema casi perfecto")
    print("\nProblemas menores detectados:")
    for key, passed in results.items():
        if not passed:
            print(f"  ⚠️ {key}")
    print("\nRevisa los logs y ajusta configuración si es necesario")

elif score >= 3:
    print("⚠️ ACEPTABLE - Necesita ajustes")
    print("\nProblemas detectados:")
    for key, passed in results.items():
        if not passed:
            print(f"  ❌ {key}")
    print("\nRevisa:")
    print("  - Logs en logs/sessions/")
    print("  - Config VAD aggressiveness")
    print("  - Perfil LLM (cambiar a 'testing')")

else:
    print("❌ NECESITA TRABAJO")
    print("\nMúltiples problemas detectados:")
    for key, passed in results.items():
        status = "✅" if passed else "❌"
        print(f"  {status} {key}")
    
    print("\n⚠️ RECOMENDACIÓN:")
    print("  1. Revisa logs detalladamente")
    print("  2. Ejecuta: python tests/test_latency.py")
    print("  3. Ajusta configuración")
    print("  4. Re-ejecuta este test")

print(f"""
╔══════════════════════════════════════════════════════════╗
║                  PRÓXIMOS PASOS                          ║
╚══════════════════════════════════════════════════════════╝

1. Revisa los logs de esta sesión:
   $ tail -f logs/sessions/session_*.log

2. Si hay problemas de latencia:
   $ python tests/test_latency.py

3. Una vez todo funcione bien, continúa con:
   - Testing exhaustivo (20+ sesiones)
   - Diferentes ambientes (ruido, lab, etc)
   - Semana 3: Hotword Detection

""")

print("✅ Test completado!")
