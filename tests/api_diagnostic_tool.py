#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Herramienta de Diagnóstico de APIs
Testa cada API individualmente para identificar problemas específicos
"""

import json
import asyncio
import aiohttp
import requests
from datetime import datetime, timedelta
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class APIDiagnostic:
    """Diagnosticador de APIs para identificar problemas específicos"""
    
    def __init__(self, config_file='config/config.json'):
        self.config = self.load_config(config_file)
        self.results = {}
    
    def load_config(self, config_file):
        """Cargar configuración con manejo de errores"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            print(f"✅ Configuración cargada desde {config_file}")
            return config
        except FileNotFoundError:
            print(f"❌ Archivo {config_file} no encontrado")
            return {}
        except json.JSONDecodeError as e:
            print(f"❌ Error en formato JSON: {e}")
            return {}
    
    def test_twitter_credentials(self):
        """Probar credenciales de Twitter API v2"""
        print("\n" + "="*50)
        print("🐦 DIAGNOSTICANDO TWITTER API")
        print("="*50)
        
        if 'twitter' not in self.config:
            print("❌ Configuración de Twitter no encontrada")
            self.results['twitter'] = {'status': 'no_config', 'error': 'Missing config section'}
            return
        
        twitter_config = self.config['twitter']
        bearer_token = twitter_config.get('bearer_token')
        
        if not bearer_token:
            print("❌ Bearer token no encontrado")
            self.results['twitter'] = {'status': 'no_token', 'error': 'Missing bearer_token'}
            return
        
        print(f"✅ Bearer token encontrado: {bearer_token[:20]}...")
        
        # Test 1: Verificar autenticación básica
        headers = {'Authorization': f'Bearer {bearer_token}'}
        
        try:
            # Endpoint de prueba simple
            response = requests.get(
                'https://api.twitter.com/2/tweets/search/recent',
                headers=headers,
                params={'query': 'test', 'max_results': 10},
                timeout=10
            )
            
            print(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                tweet_count = len(data.get('data', []))
                print(f"✅ API funcionando correctamente")
                print(f"   Tweets de prueba obtenidos: {tweet_count}")
                self.results['twitter'] = {
                    'status': 'success', 
                    'tweets_found': tweet_count,
                    'response_time': response.elapsed.total_seconds()
                }
                
            elif response.status_code == 401:
                print("❌ Error de autenticación (401)")
                print("   Posible problema: Bearer token inválido o expirado")
                error_data = response.json()
                print(f"   Detalle: {error_data}")
                self.results['twitter'] = {'status': 'auth_error', 'error': error_data}
                
            elif response.status_code == 403:
                print("❌ Error de permisos (403)")
                print("   Posible problema: Tu app no tiene permisos para este endpoint")
                error_data = response.json()
                print(f"   Detalle: {error_data}")
                self.results['twitter'] = {'status': 'permission_error', 'error': error_data}
                
            elif response.status_code == 429:
                print("⚠️  Rate limit alcanzado (429)")
                print("   Espera unos minutos y prueba de nuevo")
                self.results['twitter'] = {'status': 'rate_limited', 'error': 'Too many requests'}
                
            else:
                print(f"❌ Error inesperado: {response.status_code}")
                print(f"   Respuesta: {response.text}")
                self.results['twitter'] = {'status': 'unexpected_error', 'error': response.text}
                
        except requests.exceptions.Timeout:
            print("❌ Timeout - La API no responde")
            self.results['twitter'] = {'status': 'timeout', 'error': 'Request timeout'}
            
        except requests.exceptions.ConnectionError:
            print("❌ Error de conexión")
            self.results['twitter'] = {'status': 'connection_error', 'error': 'Connection failed'}
            
        except Exception as e:
            print(f"❌ Error inesperado: {str(e)}")
            self.results['twitter'] = {'status': 'exception', 'error': str(e)}
    
    def test_reddit_credentials(self):
        """Probar credenciales de Reddit API"""
        print("\n" + "="*50)
        print("📱 DIAGNOSTICANDO REDDIT API")
        print("="*50)
        
        if 'reddit' not in self.config:
            print("❌ Configuración de Reddit no encontrada")
            self.results['reddit'] = {'status': 'no_config', 'error': 'Missing config section'}
            return
        
        reddit_config = self.config['reddit']
        client_id = reddit_config.get('client_id')
        client_secret = reddit_config.get('client_secret')
        user_agent = reddit_config.get('user_agent')
        
        if not all([client_id, client_secret, user_agent]):
            print("❌ Credenciales incompletas de Reddit")
            missing = []
            if not client_id: missing.append('client_id')
            if not client_secret: missing.append('client_secret')
            if not user_agent: missing.append('user_agent')
            print(f"   Faltantes: {', '.join(missing)}")
            self.results['reddit'] = {'status': 'incomplete_config', 'error': f'Missing: {missing}'}
            return
        
        print(f"✅ Client ID: {client_id}")
        print(f"✅ User Agent: {user_agent}")
        print(f"✅ Client Secret: {'*' * len(client_secret)}")
        
        try:
            # Intentar instalar praw si no está disponible
            try:
                import praw
                print("✅ PRAW library disponible")
            except ImportError:
                print("❌ PRAW library no encontrada")
                print("   Instala con: pip install praw")
                self.results['reddit'] = {'status': 'missing_library', 'error': 'PRAW not installed'}
                return
            
            # Test de autenticación
            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
            
            # Probar acceso básico
            test_subreddit = reddit.subreddit('python')  # Subreddit público popular
            
            # Intentar obtener algunos posts
            posts = list(test_subreddit.hot(limit=5))
            
            if posts:
                print(f"✅ Reddit API funcionando correctamente")
                print(f"   Posts de prueba obtenidos: {len(posts)}")
                print(f"   Subreddit de prueba: r/python")
                print(f"   Ejemplo: {posts[0].title[:50]}...")
                
                self.results['reddit'] = {
                    'status': 'success', 
                    'posts_found': len(posts),
                    'test_subreddit': 'python'
                }
            else:
                print("⚠️  API conecta pero no devuelve datos")
                self.results['reddit'] = {'status': 'no_data', 'error': 'No posts returned'}
                
        except Exception as e:
            print(f"❌ Error conectando a Reddit: {str(e)}")
            if "401" in str(e) or "Unauthorized" in str(e):
                print("   Posible problema: Credenciales incorrectas")
            elif "403" in str(e) or "Forbidden" in str(e):
                print("   Posible problema: App no autorizada")
            
            self.results['reddit'] = {'status': 'connection_failed', 'error': str(e)}
    
    def test_youtube_credentials(self):
        """Probar credenciales de YouTube API"""
        print("\n" + "="*50)
        print("📺 DIAGNOSTICANDO YOUTUBE API")
        print("="*50)
        
        if 'youtube' not in self.config:
            print("❌ Configuración de YouTube no encontrada")
            self.results['youtube'] = {'status': 'no_config', 'error': 'Missing config section'}
            return
        
        api_key = self.config['youtube'].get('api_key')
        
        if not api_key:
            print("❌ API key de YouTube no encontrada")
            self.results['youtube'] = {'status': 'no_key', 'error': 'Missing api_key'}
            return
        
        print(f"✅ API Key encontrada: {api_key[:20]}...")
        
        try:
            # Test básico de YouTube API
            url = 'https://www.googleapis.com/youtube/v3/search'
            params = {
                'part': 'snippet',
                'q': 'test',
                'key': api_key,
                'maxResults': 5
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            print(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                video_count = len(data.get('items', []))
                print(f"✅ YouTube API funcionando correctamente")
                print(f"   Videos de prueba encontrados: {video_count}")
                
                self.results['youtube'] = {
                    'status': 'success', 
                    'videos_found': video_count,
                    'quota_used': 100  # Búsqueda simple usa ~100 quota points
                }
                
            elif response.status_code == 400:
                error_data = response.json()
                print(f"❌ Error en request (400): {error_data}")
                self.results['youtube'] = {'status': 'bad_request', 'error': error_data}
                
            elif response.status_code == 403:
                error_data = response.json()
                error_reason = error_data.get('error', {}).get('errors', [{}])[0].get('reason', 'unknown')
                
                if 'quotaExceeded' in error_reason:
                    print("❌ Quota de YouTube excedida")
                    print("   Tu límite diario de API ha sido alcanzado")
                elif 'keyInvalid' in error_reason:
                    print("❌ API Key inválida")
                    print("   Verifica tu API key en Google Cloud Console")
                else:
                    print(f"❌ Error de permisos (403): {error_data}")
                
                self.results['youtube'] = {'status': 'forbidden', 'error': error_data}
                
            else:
                print(f"❌ Error inesperado: {response.status_code}")
                print(f"   Respuesta: {response.text}")
                self.results['youtube'] = {'status': 'unexpected_error', 'error': response.text}
                
        except Exception as e:
            print(f"❌ Error conectando a YouTube: {str(e)}")
            self.results['youtube'] = {'status': 'exception', 'error': str(e)}
    
    async def test_twitter_real_query(self):
        """Probar query real de telecomunicaciones Paraguay"""
        print("\n" + "="*50)
        print("🐦 PROBANDO QUERY REAL DE TWITTER")
        print("="*50)
        
        if self.results.get('twitter', {}).get('status') != 'success':
            print("❌ Saltando prueba - Twitter API no funciona")
            return
        
        bearer_token = self.config['twitter']['bearer_token']
        headers = {'Authorization': f'Bearer {bearer_token}'}
        
        # Query específica para telecomunicaciones Paraguay
        query = '(Tigo OR Personal OR Claro OR Copaco) (Paraguay OR internet OR señal) -is:retweet lang:es'
        
        params = {
            'query': query,
            'max_results': 20,
            'tweet.fields': 'created_at,public_metrics,lang'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    'https://api.twitter.com/2/tweets/search/recent',
                    headers=headers,
                    params=params
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        tweets = data.get('data', [])
                        
                        print(f"✅ Query específica exitosa")
                        print(f"   Tweets encontrados: {len(tweets)}")
                        print(f"   Query usada: {query}")
                        
                        if tweets:
                            print(f"\n📝 EJEMPLOS DE TWEETS ENCONTRADOS:")
                            for i, tweet in enumerate(tweets[:3]):
                                print(f"   {i+1}. {tweet['text'][:80]}...")
                                provider = self.extract_provider(tweet['text'])
                                print(f"      Proveedor detectado: {provider}")
                        
                        self.results['twitter_real'] = {
                            'status': 'success',
                            'tweets_found': len(tweets),
                            'query_used': query
                        }
                    else:
                        error_text = await response.text()
                        print(f"❌ Error en query real: {response.status}")
                        print(f"   Respuesta: {error_text}")
                        self.results['twitter_real'] = {'status': 'failed', 'error': error_text}
        
        except Exception as e:
            print(f"❌ Error en query real: {str(e)}")
            self.results['twitter_real'] = {'status': 'exception', 'error': str(e)}
    
    def extract_provider(self, text):
        """Extraer proveedor mencionado (mismo método que en el scraper)"""
        text_lower = text.lower()
        providers = ['tigo', 'personal', 'claro', 'copaco', 'vox', 'conecta']
        
        for provider in providers:
            if provider in text_lower:
                return provider.capitalize()
        return 'General'
    
    async def run_full_diagnostic(self):
        """Ejecutar diagnóstico completo"""
        print("="*60)
        print("🔍 DIAGNÓSTICO COMPLETO DE APIs")
        print("   Verificando configuración y conectividad...")
        print("="*60)
        
        # Test individual de cada API
        self.test_twitter_credentials()
        self.test_reddit_credentials() 
        self.test_youtube_credentials()
        
        # Test avanzado de Twitter con query real
        await self.test_twitter_real_query()
        
        # Resumen final
        self.print_summary()
        
        return self.results
    
    def print_summary(self):
        """Imprimir resumen de diagnóstico"""
        print("\n" + "="*60)
        print("📊 RESUMEN DE DIAGNÓSTICO")
        print("="*60)
        
        total_apis = 0
        working_apis = 0
        
        for api_name, result in self.results.items():
            total_apis += 1
            status = result.get('status', 'unknown')
            
            if status == 'success':
                working_apis += 1
                print(f"✅ {api_name.upper()}: Funcionando correctamente")
            elif status == 'no_config':
                print(f"⚠️  {api_name.upper()}: No configurado")
            elif status in ['auth_error', 'permission_error']:
                print(f"🔐 {api_name.upper()}: Problema de autenticación")
            elif status == 'rate_limited':
                print(f"⏱️  {api_name.upper()}: Rate limit alcanzado")
            elif status == 'missing_library':
                print(f"📦 {api_name.upper()}: Librería faltante")
            else:
                print(f"❌ {api_name.upper()}: Error - {result.get('error', 'Unknown')}")
        
        print(f"\n📈 ESTADÍSTICAS:")
        print(f"   APIs configuradas: {total_apis}")
        print(f"   APIs funcionando: {working_apis}")
        print(f"   Tasa de éxito: {(working_apis/total_apis)*100:.1f}%")
        
        print(f"\n🎯 RECOMENDACIONES:")
        
        if working_apis == 0:
            print("   ⚠️  Ninguna API funciona - usar solo datos simulados")
            print("   🔧 Verificar credenciales en config.json")
        elif working_apis < total_apis:
            print("   ⚠️  Algunas APIs fallan - combinación datos reales/simulados")
            print("   🔧 Corregir APIs problemáticas para mejores resultados")
        else:
            print("   ✅ Todas las APIs funcionan - usar datos 100% reales")
        
        print(f"\n📋 PRÓXIMOS PASOS:")
        if self.results.get('twitter', {}).get('status') == 'success':
            print("   ✅ Twitter listo para scraping real")
        else:
            print("   🔧 Corregir configuración de Twitter")
            
        if self.results.get('reddit', {}).get('status') == 'success':
            print("   ✅ Reddit listo para scraping real") 
        else:
            print("   🔧 Corregir configuración de Reddit")
            
        if self.results.get('youtube', {}).get('status') == 'success':
            print("   ✅ YouTube listo para scraping real")
        else:
            print("   🔧 Corregir configuración de YouTube")

# Función principal para ejecutar diagnóstico
async def main():
    diagnostic = APIDiagnostic()
    results = await diagnostic.run_full_diagnostic()
    
    # Guardar resultados para referencia
    with open('api_diagnostic_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n💾 Resultados guardados en: api_diagnostic_results.json")
    return results

if __name__ == "__main__":
    asyncio.run(main())