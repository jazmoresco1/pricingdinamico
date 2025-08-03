# oauth_con_años.py - OAuth mejorado que detecta años y modelos específicos

import webbrowser
import requests
from urllib.parse import urlencode
import os
import re

def main():
    print("🤖 OAUTH MERCADOLIBRE - EXTRACCIÓN MEJORADA CON AÑOS")
    print("=" * 55)
    
    print("\n📋 NECESITÁS:")
    print("1. App ID de tu aplicación en MercadoLibre")
    print("2. Secret Key de tu aplicación")
    
    print("\n🔗 CÓMO OBTENER LOS DATOS:")
    print("1. Ve a: https://developers.mercadolibre.com.ar/")
    print("2. Inicia sesión")
    print("3. 'Mis aplicaciones' → Crear nueva o usar existente")
    print("4. Copiá App ID y Secret Key")
    
    # Solicitar datos
    client_id = input("\n📝 App ID (Client ID): ").strip()
    
    if not client_id:
        print("❌ Necesitás el App ID para continuar")
        input("Presiona Enter para salir...")
        return
    
    client_secret = input("📝 Secret Key: ").strip()
    
    if not client_secret:
        print("❌ Necesitás el Secret Key para continuar")
        input("Presiona Enter para salir...")
        return
    
    # Configurar redirect URI temporal
    redirect_uri = "https://httpbin.org/get"
    
    print(f"\n🔧 CONFIGURACIÓN EN MERCADOLIBRE:")
    print("=" * 40)
    print("1. Ve a tu aplicación en MercadoLibre")
    print("2. En 'Redirect URIs' agregá exactamente:")
    print(f"   {redirect_uri}")
    print("3. Guarda los cambios")
    
    input("\n⏸️ Presiona Enter cuando hayas configurado la Redirect URI...")
    
    # Generar URL de autorización
    auth_params = {
        'response_type': 'code',
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'scope': 'read write'
    }
    
    auth_url = f"https://auth.mercadolibre.com.ar/authorization?{urlencode(auth_params)}"
    
    print("\n🚀 AUTORIZACIÓN:")
    print("1. Se va a abrir tu navegador")
    print("2. Autorizá la aplicación")
    print("3. Te redirige a una página con datos JSON")
    print("4. En la URL de esa página, buscá 'code=...'")
    print("5. Copiá solo el código (después del =)")
    
    input("\n⏸️ Presiona Enter para abrir navegador...")
    
    # Abrir navegador
    try:
        webbrowser.open(auth_url)
        print("✅ Navegador abierto")
    except:
        print("❌ No se pudo abrir navegador automáticamente")
        print(f"Abrí manualmente: {auth_url}")
    
    print(f"\n🌐 URL de autorización:")
    print(f"{auth_url}")
    
    # Solicitar código
    print("\n📋 INSTRUCCIONES:")
    print("1. En la página que se abrió, autorizá la app")
    print("2. Te redirige a: https://httpbin.org/get?code=TG-...")
    print("3. Copiá solo la parte después de 'code='")
    print("   Ejemplo: si la URL es '...?code=TG-abc123', copiá 'TG-abc123'")
    
    code = input("\n📝 Pegá el código aquí: ").strip()
    
    if not code:
        print("❌ Necesitás el código de autorización")
        input("Presiona Enter para salir...")
        return
    
    # Intercambiar código por token
    print("\n🔄 Obteniendo access token...")
    
    token_data = {
        'grant_type': 'authorization_code',
        'client_id': client_id,
        'client_secret': client_secret,
        'code': code,
        'redirect_uri': redirect_uri
    }
    
    try:
        response = requests.post('https://api.mercadolibre.com/oauth/token', data=token_data)
        
        if response.status_code != 200:
            print(f"❌ Error del servidor: {response.status_code}")
            print(f"Respuesta: {response.text}")
            input("Presiona Enter para salir...")
            return
        
        tokens = response.json()
        access_token = tokens['access_token']
        
        print("✅ ¡ACCESS TOKEN OBTENIDO!")
        print(f"Token: {access_token[:30]}...")
        
        # Probar token
        print("\n🧪 PROBANDO CONEXIÓN...")
        headers = {'Authorization': f'Bearer {access_token}'}
        
        user_response = requests.get('https://api.mercadolibre.com/users/me', headers=headers)
        
        if user_response.status_code != 200:
            print(f"❌ Error probando token: {user_response.status_code}")
            input("Presiona Enter para salir...")
            return
        
        user_data = user_response.json()
        user_id = user_data['id']
        
        print("✅ ¡CONEXIÓN EXITOSA!")
        print(f"Usuario: {user_data.get('nickname', 'N/A')}")
        print(f"Email: {user_data.get('email', 'N/A')}")
        print(f"ID: {user_id}")
        
        # Obtener publicaciones y extraer keywords MEJORADAS
        print("\n📦 OBTENIENDO PUBLICACIONES...")
        items_response = requests.get(
            f'https://api.mercadolibre.com/users/{user_id}/items/search?status=active&limit=50', 
            headers=headers
        )
        
        keywords_encontradas = set()
        
        if items_response.status_code == 200:
            items_data = items_response.json()
            item_ids = items_data.get('results', [])
            
            print(f"📊 Publicaciones activas: {len(item_ids)}")
            
            # Analizar todas las publicaciones con DETECCIÓN DE AÑOS
            print("\n🔍 EXTRAYENDO KEYWORDS CON AÑOS Y MODELOS:")
            
            for i, item_id in enumerate(item_ids):
                try:
                    item_response = requests.get(f'https://api.mercadolibre.com/items/{item_id}', headers=headers)
                    
                    if item_response.status_code == 200:
                        item = item_response.json()
                        titulo = item['title']
                        precio = item['price']
                        vendidos = item['sold_quantity']
                        
                        print(f"\n📦 {i+1}. {titulo[:70]}...")
                        print(f"   💰 ${precio:,.0f} | 📊 Vendidos: {vendidos}")
                        
                        # NUEVA FUNCIÓN: Extraer keywords con años
                        keywords_producto = extraer_keywords_con_años(titulo)
                        
                        if keywords_producto:
                            keywords_encontradas.update(keywords_producto)
                            print(f"   🎯 Keywords extraídas: {len(keywords_producto)}")
                            for kw in keywords_producto:
                                print(f"      🔍 '{kw}'")
                        else:
                            print(f"   ⚠️ No se detectaron keywords específicas")
                
                except Exception as e:
                    print(f"   ❌ Error con publicación {item_id}: {e}")
        
        # Convertir set a lista y ordenar
        keywords_lista = list(keywords_encontradas)
        keywords_lista.sort()
        
        if keywords_lista:
            print(f"\n🎯 KEYWORDS FINALES EXTRAÍDAS ({len(keywords_lista)}):")
            print("=" * 60)
            for keyword in keywords_lista:
                print(f"🔍 '{keyword}'")
        else:
            print(f"\n⚠️ No se pudieron extraer keywords automáticamente")
            print("Agregando keywords por defecto...")
            keywords_lista = [
                "estribo hilux", "lona hilux", "tapa hilux", "enganche hilux",
                "estribo ranger", "lona ranger", "tapa ranger"
            ]
        
        # Guardar configuración con encoding UTF-8
        nickname_clean = user_data.get('nickname', 'Usuario').replace('"', '').replace("'", "")
        keywords_string = ",".join(keywords_lista)
        
        config_content = f"""# Configuración OAuth MercadoLibre - {nickname_clean}
ML_CLIENT_ID={client_id}
ML_CLIENT_SECRET={client_secret}
ML_ACCESS_TOKEN={access_token}
ML_REFRESH_TOKEN={tokens.get('refresh_token', '')}
ML_USER_ID={user_id}
ML_KEYWORDS={keywords_string}

# Keywords con años y modelos específicos extraídas automáticamente
# Total keywords: {len(keywords_lista)}
# Fecha generación: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        try:
            with open('.env', 'w', encoding='utf-8') as f:
                f.write(config_content)
            print(f"\n✅ CONFIGURACIÓN GUARDADA EN .env (UTF-8)")
        except Exception as e:
            print(f"\n⚠️ No se pudo guardar .env: {e}")
        
        print(f"\n💡 KEYWORDS MEJORADAS INCLUYEN:")
        print("✅ Vehículos específicos con años")
        print("✅ Productos diferenciados por modelo")
        print("✅ Combinaciones precisas para competencia")
        print("✅ Variantes con modificadores (premium, reforzado, etc.)")
        
        print(f"\n🎉 ¡CONFIGURACIÓN COMPLETADA!")
        print("=" * 35)
        print("✅ OAuth funcionando correctamente")
        print("✅ Keywords con años extraídas")
        print("✅ Listo para análisis automatizado")
        
        print(f"\n🚀 PRÓXIMO PASO:")
        print("Ejecutar el automatizador que va a analizar")
        print("todas estas keywords automáticamente")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
    except Exception as e:
        print(f"❌ Error general: {e}")
    
    input("\n📱 Presiona Enter para salir...")

def extraer_keywords_con_años(titulo):
    """Extrae keywords específicas detectando años y modelos de camionetas"""
    keywords = set()
    titulo_lower = titulo.lower()
    
    # Detectar vehículos con sus posibles años
    vehiculos_años = {
        'hilux': {
            'modelos': ['hilux'],
            'años_comunes': ['2005-2015', '2016-2023', '2016-2020', '2021-2023', '2024']
        },
        'ranger': {
            'modelos': ['ranger'],
            'años_comunes': ['2012-2023', '2012-2020', '2021-2023', '2004-2012']
        },
        'amarok': {
            'modelos': ['amarok'],
            'años_comunes': ['2010-2023', '2010-2020', '2021-2023', '2017-2023']
        },
        's10': {
            'modelos': ['s10', 's-10'],
            'años_comunes': ['2012-2023', '2012-2020', '2021-2023']
        },
        'frontier': {
            'modelos': ['frontier'],
            'años_comunes': ['2016-2023', '2008-2015', '2022-2023']
        },
        'l200': {
            'modelos': ['l200'],
            'años_comunes': ['2007-2015', '2016-2023', '2019-2023']
        },
        'alaskan': {
            'modelos': ['alaskan'],
            'años_comunes': ['2017-2023', '2017-2020', '2021-2023']
        }
    }
    
    # Detectar categorías/productos
    categorias_productos = {
        'estribo': ['estribo', 'lateral', 'pisadera'],
        'lona': ['lona', 'marinera', 'toldo'],
        'tapa': ['tapa', 'rigida', 'cover'],
        'enganche': ['enganche', 'ball', 'remolque'],
        'barra': ['barra', 'antivuelco', 'roll'],
        'stop': ['stop', 'luz', 'faro'],
        'sensor': ['sensor', 'estacionamiento'],
        'deflector': ['deflector', 'viento']
    }
    
    # Detectar modificadores
    modificadores = ['premium', 'reforzado', 'original', 'cromado', 'negro', 'aluminio', 'acero']
    
    # 1. Detectar vehículo presente
    vehiculo_detectado = None
    años_detectados = []
    
    for vehiculo, info in vehiculos_años.items():
        for modelo in info['modelos']:
            if modelo in titulo_lower:
                vehiculo_detectado = vehiculo
                break
        if vehiculo_detectado:
            break
    
    # 2. Detectar años específicos en el título
    if vehiculo_detectado:
        # Buscar patrones de años
        patrones_años = [
            r'(\d{4}[-/]\d{4})',  # 2016-2023 o 2016/2023
            r'(\d{4}[-/]\d{2})',  # 2016-23
            r'(\d{4})',           # 2023
        ]
        
        for patron in patrones_años:
            matches = re.findall(patron, titulo)
            años_detectados.extend(matches)
        
        # Si no encuentra años específicos, usar los comunes del vehículo
        if not años_detectados:
            años_detectados = vehiculos_años[vehiculo_detectado]['años_comunes']
    
    # 3. Detectar categoría
    categoria_detectada = None
    for categoria, palabras in categorias_productos.items():
        if any(palabra in titulo_lower for palabra in palabras):
            categoria_detectada = categoria
            break
    
    # 4. Detectar modificadores presentes
    modificadores_detectados = []
    for mod in modificadores:
        if mod in titulo_lower:
            modificadores_detectados.append(mod)
    
    # 5. Generar keywords combinadas
    if vehiculo_detectado and categoria_detectada:
        
        # Keywords base sin años
        keywords.add(f"{categoria_detectada} {vehiculo_detectado}")
        keywords.add(f"{vehiculo_detectado} {categoria_detectada}")
        
        # Keywords con años específicos
        for año in años_detectados:
            keywords.add(f"{categoria_detectada} {vehiculo_detectado} {año}")
            keywords.add(f"{vehiculo_detectado} {categoria_detectada} {año}")
            keywords.add(f"{vehiculo_detectado} {año} {categoria_detectada}")
        
        # Keywords con modificadores
        for mod in modificadores_detectados:
            keywords.add(f"{categoria_detectada} {vehiculo_detectado} {mod}")
            keywords.add(f"{vehiculo_detectado} {categoria_detectada} {mod}")
            
            # Con años y modificadores
            for año in años_detectados:
                keywords.add(f"{categoria_detectada} {vehiculo_detectado} {año} {mod}")
                keywords.add(f"{vehiculo_detectado} {categoria_detectada} {mod} {año}")
    
    # 6. Keywords individuales también
    if categoria_detectada:
        keywords.add(categoria_detectada)
    
    return list(keywords)

def test_extraccion():
    """Función para testear la extracción de keywords"""
    print("\n🧪 TEST DE EXTRACCIÓN DE KEYWORDS CON AÑOS")
    print("=" * 50)
    
    titulos_test = [
        "Estribo Lateral Toyota Hilux 2016-2023 Reforzado Cromado",
        "Lona Marinera Ford Ranger 2012-2020 Premium Impermeable",
        "Tapa Rígida Volkswagen Amarok 2010-2023 Original",
        "Enganche Removible Chevrolet S10 2012-2023 Heavy Duty",
        "Barra Antivuelco Nissan Frontier 2016-2023 Negra"
    ]
    
    for i, titulo in enumerate(titulos_test, 1):
        print(f"\n{i}. Título: {titulo}")
        keywords = extraer_keywords_con_años(titulo)
        print(f"   Keywords extraídas ({len(keywords)}):")
        for kw in sorted(keywords):
            print(f"      🔍 '{kw}'")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_extraccion()
    else:
        main()