import sys

# investigacion de los Magic Bytes para cada tipo de archivo (sus firmas)
MAGIC_BYTES = {
    "png": [0x89, 0x50, 0x4E, 0x47],          
    "docx": [0x50, 0x4B, 0x03, 0x04],         
    "mp3": [0x49, 0x44, 0x33],                
    "mp4": [0x00, 0x00, 0x00, 0x18, 0x66, 0x74, 0x79, 0x70],
    "jpg": [0xFF, 0xD8, 0xFF],
    "wav": [0x52, 0x49, 0x46, 0x46],
    "avi": [0x52, 0x49, 0x46, 0x46],
    "pdf": [0x25, 0x50, 0x44, 0x46],
    "ogg": [0x4F, 0x67, 0x67, 0x53],
    "mkv": [0x1A, 0x45, 0xDF, 0xA3],
    "epub": [0x50, 0x4B, 0x03, 0x04],
    "bmp": [0x42, 0x4D]
}

# usar el algoritmo de euclides para descifrar los archivos afn y afin2
def euclides(a, b):
    if a == 0:
        return (b, 0, 1)
    g, y, x = euclides(b % a, a)
    return (g, x - (b // a) * y, y)

#para iterar sobre los valores posibles de a y b, asi probar las congruencias, resolviendo el sistema de ecuaciones
# tomando en cuenta los dos primeros Magic Bytes del formato original P0 y P1 y los dos primeros bytes cifrados C0, C1
# tomando en cuenta que la formula usando euclides es
#C0 = (a * P0 + b) (mod 256) y C1 = (a * P1 + b) (mod256)
# y al restarlas se obtiene C0 - C1) = a * (P0 - P1) (mod 256)
# con euclides se quiere encontrar el inverso multiplicativo de (P0 - P1) y al multiplicarlo por (C0 - C1), entonces se lega a la llave "a" y asi se puede calcular "b"
def llavesEuclides(firma_original, bytes_cifrados):
    # "a" solo puede ser impar 
    for a in range(1, 256, 2):
        # "b" puede ser cualquier byte (0 a 255)
        for b in range(256):
            es_llave_correcta = True
            
            # Comparar la congruencia para cada byte de la firma
            for i in range(len(firma_original)):
                FirmaOriginal = firma_original[i]
                BitesCifrados = bytes_cifrados[i]
                
                # Si falla un solo byte, romper el ciclo y probar la siguiente llave
                if (a * FirmaOriginal + b) % 256 != BitesCifrados:
                    es_llave_correcta = False
                    break
            
            if es_llave_correcta:
                return a, b  
                
    return None, None

#para recuperar el contenido de los archivos originales, se debe hallar el inverso modular de a, usando la formula P = a^(-1) * (C - b) mod 256
def inversoMod(a):
    # Se quiere encontrar un numero que multiplicado por a mod 256 de 1
    for n in range(1, 256):
        if (a * n) % 256 == 1:
            return n
    return None

def descifrarDatos(datosCifrados, a, b):
    inversoA = inversoMod(a)
    # aplicando el corrimiento de bytes a todo el archivo
    traduccion = bytearray([(inversoA * (i - b)) % 256 for i in range(256)])
    return datosCifrados.translate(traduccion)


def decodificarBase64(datos_codificados):
    # Definir el alfabeto de Base64
    alfabeto = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    
    #Diccionario para la optimizacion
    alfabetoDiccionario = {char: indice for indice, char in enumerate(alfabeto)}
            
    #si se lee el archivo en modo binario (rb), convertir los bytes a texto ASCII
    if isinstance(datos_codificados, bytes):
        texto = datos_codificados.decode('ascii', errors='ignore').strip()
    else:
        texto = datos_codificados.strip()
                
    # se quitan los caracteres de relleno al final
    texto = texto.rstrip("=", "").replace("\n", "").replace("\r", "")
            
    bytesDecodificados = bytearray()
    bufferBits = 0
    bitsAcumulados = 0
            
    # checar cada caracter de la cadena
    for char in texto:
        if char in alfabetoDiccionario:
        # se busca el valor del caracter en el alfabeto de Base64 (0-63)
            valor = alfabetoDiccionario[char]        
            # se mueve el buffer 6 bits a la izquierda y se suma el nuevo valor
            bufferBits = (bufferBits << 6) | valor #+valor
            bitsAcumulados += 6
                    
            # 8 bits o más entonces se puede extraer un byte
            if bitsAcumulados >= 8:
                bitsAcumulados -= 8
                # Extraemor el byte usando operaciones a nivel de bits
                byte = (bufferBits >> bitsAcumulados) & 0xFF
                bytesDecodificados.append(byte)
                        
    return bytesDecodificados

#para el archivo que se pase como argumento, se leen las firmas, se hayan las llaves y se descifra el archivo
def main():
    # Se "ingresa" el archivo a la terminal
    if len(sys.argv) < 2:
        print("Uso: python rescate.py <archivoCifrado>")
        return
        
    rutaArchivo = sys.argv[1]
    
    # Se leen los bytes del archivo cifrado
    try:
        with open(rutaArchivo, "rb") as f:
            datosCifrados = f.read()
    except Exception as e:
        print(f"Error al abrir el archivo: {e}")
        return

    print(f"Procesando: {rutaArchivo}.")

    # se comparan las congruencias con cada Magic Byte
    for extension, firma in MAGIC_BYTES.items():
        #tamañoFirma = len(firma)
        #a, b = llavesEuclides(firma, datosCifrados[:2])
        if len(datosCifrados) < len(firma):
                    continue
                    
        bytesCifrArchivo = datosCifrados[:len(firma)]
                
        a, b = llavesEuclides(firma, bytesCifrArchivo)
                        
        if a is not None:
            #validar que la llave descifre correctamente la fun
            #prueba_firma = descifrarDatos(datosCifrados[:len(firma)], a, b)
            
            #if list(prueba_firma) == firma:
            print(f"[+] Formato original: {extension.upper()}")
            print(f"[+] Llave de decimación (a): {a}") #esta llave es la que se multiplica por el byte original, es un numero entero que se utiliza para cifrar el mensaje
            print(f"[+] Llave de desplazamiento (b): {b}") #esta es un numero entero que indica cuantas posiciones se mueve cada letra a lo largo del alfabeto
                
            # Identificar que cifrado se uso para cifrarlo
            if a == 1: print("[*] Cifrado César.")
            elif b == 0: print("[*]  Cifrado Decimado.")
            else: print("[*] Cifrado Afín.")
                
            # Descifrar y guardar
            datosRecuperados = descifrarDatos(datosCifrados, a, b)
            nombreFinal = f"descifrado_{rutaArchivo}.{extension}"
                
            with open(nombreFinal, "wb") as out_f:
                out_f.write(datosRecuperados)
                    
            print(f"[+] Archivo guardado con éxito como: {nombreFinal}")
            return
    
# para BASE64
    print("[-] El sistema no halló llaves válidas.")
    print("[*] Decodificación Base64 mediante desplazamiento de bits...")    
    
    try:
        datosRecuperados = decodificarBase64(datosCifrados)
        
        if len(datosRecuperados) == 0:
            print("[-] El archivo no es Base64.")
            return
        # En base64 no se sabe la extensión original, entonces se guarda como .bin
        # está el comando 
        nombreFinal = f"recuperado_{rutaArchivo}.bin"
        with open(nombreFinal, "wb") as out_f:
            out_f.write(datosRecuperados)
        print(f"[+] Decodificación completada. Archivo guardado como: {nombreFinal}")
    except Exception as e:
        print("[-] Falló la decodificación Base64.")
            
if __name__ == "__main__":
    main()
