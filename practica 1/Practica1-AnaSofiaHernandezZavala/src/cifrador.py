import sys

# cifrados, cesar, descimado y afin
def afinCifrado(datos, a, b):
    # 'a' debe ser impar
    if a % 2 == 0:
        print("[-] Error: La llave 'a' debe ser un número impar para que sea reversible.")
        return None
        
    # traduccion aplicando la formula: C = (a * P + b) mod 256
    traducirCifrado = bytearray([(a * i + b) % 256 for i in range(256)])
    
    # Traducir el archivo al instante
    return datos.translate(traducirCifrado)

# para BASE64
def base64Cifrar(datos):
    alfabeto = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    resultado = ""
    
    # Procesar los datos en bloques de 3 bytes
    for i in range(0, len(datos), 3):
        bloque = datos[i:i+3]
        
        # Empaquetar los bytes en un entero de 24 bits
        # Si faltan bytes en el último bloque, rellenar con 0's
        b1 = bloque[0]
        b2 = bloque[1] if len(bloque) > 1 else 0
        b3 = bloque[2] if len(bloque) > 2 else 0
        
        buffer_24bits = (b1 << 16) | (b2 << 8) | b3
        
        # 4 bloques de 6 bits 
        char1 = alfabeto[(buffer_24bits >> 18) & 0x3F]
        char2 = alfabeto[(buffer_24bits >> 12) & 0x3F]
        char3 = alfabeto[(buffer_24bits >> 6) & 0x3F] if len(bloque) > 1 else "="
        char4 = alfabeto[buffer_24bits & 0x3F] if len(bloque) > 2 else "="
        
        resultado += char1 + char2 + char3 + char4
        
    return resultado.encode('ascii') # salida como bytes

# 
def main():
    if len(sys.argv) < 2:
        print("Uso: python cifrador.py <archivo_original>")
        return
        
    archivoRuta = sys.argv[1]
    
    try:
        with open(archivoRuta, "rb") as f:
            datosOriginales = f.read()
    except Exception as e:
        print(f"Error al abrir el archivo: {e}")
        return

    print("\nMenú")
    print("1. Cifrado César (a=1, elegir b)")
    print("2. Cifrado Decimado (elegir a, b=0)")
    print("3. Cifrado Afín (elegir a y b)")
    print("4. Codificación Base64")
    opcion = input("Elige una opción (1-4): ")

    datosCifrados = None
    nombreSalida = f"cifrado_{archivoRuta}"

    if opcion in ['1', '2', '3']:
        a = 1
        b = 0
        
        if opcion == '1':
            b = int(input("Ingresa la llave de desplazamiento 'b' (0-255): "))
        elif opcion == '2':
            a = int(input("Ingresa la llave de decimación 'a' (impar, 1-255): "))
        elif opcion == '3':
            a = int(input("Ingresa la llave de decimación 'a' (impar, 1-255): "))
            b = int(input("Ingresa la llave de desplazamiento 'b' (0-255): "))
            
        datosCifrados = afinCifrado(datosOriginales, a, b)
        
    elif opcion == '4':
        datosCifrados = base64Cifrar(datosOriginales)
        nombreSalida += ".txt" # Base64 se guarda como texto
    else:
        print("[-] Opción no válida.")
        return

    if datosCifrados:
        with open(nombreSalida, "wb") as f:
            f.write(datosCifrados)
        print(f"\n[+] ¡Archivo cifrado con éxito!")
        print(f"[+] Guardado como: {nombreSalida}")

if __name__ == "__main__":
    main()