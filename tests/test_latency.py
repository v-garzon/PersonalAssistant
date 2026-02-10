"""
Latency Test Script
Mide las latencias de cada componente del sistema
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import time
import numpy as np

from utils.config_loader import get_config
from audio.vad import VADSystem
from audio.stt import WhisperSTT
from audio.tts import MacOSTTS
from llm.llama_client import LlamaClient


def test_vad_latency(vad, num_tests=100):
    """Test VAD latency"""
    print("\n🔍 Testing VAD latency...")
    
    # Generate fake audio
    frame_size = vad.get_frame_duration_bytes()
    fake_audio = np.random.randint(-32768, 32768, frame_size, dtype=np.int16).tobytes()
    
    latencies = []
    
    for i in range(num_tests):
        start = time.time()
        vad.is_speech(fake_audio)
        latency = time.time() - start
        latencies.append(latency)
    
    avg = np.mean(latencies)
    p50 = np.percentile(latencies, 50)
    p95 = np.percentile(latencies, 95)
    
    print(f"  Average: {avg*1000:.2f}ms")
    print(f"  P50: {p50*1000:.2f}ms")
    print(f"  P95: {p95*1000:.2f}ms")
    print(f"  ✅ PASS" if p95 < 0.001 else f"  ⚠️ WARNING: High latency")
    
    return latencies


def test_stt_latency(stt, duration=3):
    """Test STT latency with fake audio"""
    print(f"\n🗣️ Testing STT latency ({duration}s audio)...")
    
    # Generate fake audio
    sample_rate = 16000
    samples = int(sample_rate * duration)
    fake_audio = np.random.randn(samples).astype(np.float32) * 0.1
    
    latencies = []
    
    for i in range(3):  # 3 tests
        print(f"  Test {i+1}/3...", end='', flush=True)
        text, latency = stt.transcribe(fake_audio)
        latencies.append(latency)
        print(f" {latency:.2f}s")
    
    avg = np.mean(latencies)
    
    print(f"\n  Average: {avg:.2f}s")
    print(f"  ✅ PASS" if avg < 3.0 else f"  ⚠️ WARNING: High latency")
    
    return latencies


def test_tts_latency(tts):
    """Test TTS latency"""
    print("\n🔊 Testing TTS latency...")
    
    test_phrases = [
        "Hola",
        "Este es un test de latencia",
        "Estoy midiendo cuánto tardo en hablar diferentes frases"
    ]
    
    latencies = []
    
    for phrase in test_phrases:
        word_count = len(phrase.split())
        print(f"  \"{phrase}\" ({word_count} words)...", end='', flush=True)
        
        # Estimate duration
        duration = tts.estimate_duration(phrase)
        print(f" est: {duration:.2f}s", end='', flush=True)
        
        # Actual duration
        start = time.time()
        tts.speak(phrase)
        actual = time.time() - start
        
        print(f", actual: {actual:.2f}s")
        
        latencies.append(actual)
    
    avg = np.mean(latencies)
    print(f"\n  Average: {avg:.2f}s")
    
    return latencies


def test_llm_latency(llm):
    """Test LLM latency across profiles"""
    print("\n🤖 Testing LLM latency (all profiles)...")
    
    test_message = [
        {"role": "system", "content": "Eres un asistente útil."},
        {"role": "user", "content": "Hola, ¿cómo estás?"}
    ]
    
    profiles = ['testing', 'production', 'conversational']
    results = {}
    
    for profile in profiles:
        print(f"\n  Profile: {profile}")
        llm.switch_profile(profile)
        profile_info = llm.get_profile_info()
        
        print(f"    Temp: {profile_info['temperature']}, Max tokens: {profile_info['max_tokens']}")
        
        latencies = []
        
        for i in range(3):
            print(f"    Test {i+1}/3...", end='', flush=True)
            response, latency, tokens = llm.generate(test_message)
            latencies.append(latency)
            print(f" {latency:.2f}s ({tokens} tokens)")
        
        avg = np.mean(latencies)
        results[profile] = {
            'latencies': latencies,
            'average': avg
        }
        
        print(f"    Average: {avg:.2f}s")
        
        # Check against target
        if profile == 'testing':
            target = 0.6
        elif profile == 'production':
            target = 1.5
        else:
            target = 2.5
        
        if avg < target:
            print(f"    ✅ PASS (< {target}s)")
        else:
            print(f"    ⚠️ WARNING: Above target ({target}s)")
    
    return results


def test_total_pipeline_latency(config, vad, stt, llm):
    """Test total pipeline latency (excluding audio capture)"""
    print("\n⚡ Testing Total Pipeline Latency...")
    
    # Fake audio (3s)
    sample_rate = 16000
    samples = int(sample_rate * 3)
    fake_audio = np.random.randn(samples).astype(np.float32) * 0.1
    
    test_message_template = [
        {"role": "system", "content": "Eres un asistente útil."},
        {"role": "user", "content": "{text}"}
    ]
    
    print("\n  Simulating full pipeline:")
    print("  1. STT (Whisper)")
    print("  2. LLM (Llama)")
    print("  3. TTS prep (estimate)")
    
    total_latencies = []
    
    for i in range(3):
        print(f"\n  Pipeline test {i+1}/3:")
        
        # STT
        print("    STT...", end='', flush=True)
        start = time.time()
        text, stt_lat = stt.transcribe(fake_audio)
        print(f" {stt_lat:.2f}s")
        
        # LLM
        print("    LLM...", end='', flush=True)
        messages = [msg if msg["role"] != "user" else {"role": "user", "content": text or "hola"} 
                   for msg in test_message_template]
        response, llm_lat, _ = llm.generate(messages)
        print(f" {llm_lat:.2f}s")
        
        # TTS estimate (no hablar realmente)
        tts_est = len(response.split()) / 180 * 60 if response else 0
        print(f"    TTS (est)... {tts_est:.2f}s")
        
        total = time.time() - start
        total_latencies.append(total)
        
        print(f"    Total: {total:.2f}s")
    
    avg_total = np.mean(total_latencies)
    p95_total = np.percentile(total_latencies, 95)
    
    print(f"\n  Results:")
    print(f"    Average: {avg_total:.2f}s")
    print(f"    P95: {p95_total:.2f}s")
    
    if p95_total < 3.0:
        print(f"    ✅ PASS: Meeting <3s target")
    elif p95_total < 7.0:
        print(f"    ⚠️ WARNING: Above target but acceptable (<7s)")
    else:
        print(f"    ❌ FAIL: Latency too high (>7s)")
    
    return total_latencies


def main():
    print("="*60)
    print("🧪 Asistente - Latency Test Suite")
    print("="*60)
    
    # Load config
    print("\n📋 Loading configuration...")
    config = get_config()
    
    # Initialize components
    print("🔧 Initializing components...")
    
    print("  - VAD...")
    vad = VADSystem(config)
    
    print("  - STT...")
    stt = WhisperSTT(config)
    
    print("  - TTS...")
    tts = MacOSTTS(config)
    
    print("  - LLM...")
    llm = LlamaClient(config)
    
    print("\n✅ All components initialized")
    
    # Run tests
    print("\n" + "="*60)
    print("🧪 Running Tests...")
    print("="*60)
    
    vad_lats = test_vad_latency(vad)
    stt_lats = test_stt_latency(stt)
    tts_lats = test_tts_latency(tts)
    llm_results = test_llm_latency(llm)
    
    # Switch back to production profile
    llm.switch_profile('production')
    
    total_lats = test_total_pipeline_latency(config, vad, stt, llm)
    
    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60)
    
    print(f"\nVAD: {np.mean(vad_lats)*1000:.2f}ms avg")
    print(f"STT: {np.mean(stt_lats):.2f}s avg")
    print(f"TTS: {np.mean(tts_lats):.2f}s avg")
    print(f"LLM (production): {llm_results['production']['average']:.2f}s avg")
    print(f"Total Pipeline (P95): {np.percentile(total_lats, 95):.2f}s")
    
    print("\n" + "="*60)
    print("✅ Tests complete!")
    print("="*60)


if __name__ == "__main__":
    main()
