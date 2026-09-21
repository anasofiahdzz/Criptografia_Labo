import sys

# de euclides
def euclides(a, b):
    if a == 0:
        return (b, 0, 1)
    g, y, x = euclides(b % a, a)
    return (g, x - (b // a) * y, y)

def inversoMod(a, m=256):
    g, x, y = euclides(a, m)
    if g != 1:
        return None  # Si no son coprimos, no hay inverso
    return x % m

# validar caracteres
def textoLegible(fragmento_bytes):
    #Verifica si una secuencia de bytes corresponde a texto ASCII legible.
    for byte in fragmento_bytes:
        if not (32 <= byte <= 126 or byte in [9, 10, 13]):
            return False
    return True

#
def dividirAfin(datos_cifrados):
    # Tomar los primeros 30 bytes como muestra
    muestraCifrada = datos_cifrados[:30]
    
    # 'alpha' solo puede ser impar (primo relativo de 256)
    for alpha in range(1, 256, 2):
        inversoAlpha = inversoMod(alpha)
        if inversoAlpha is None:
            continue
            
        # 'beta' puede ser cualquier valor de un byte
        for beta in range(256):
            # Desciframos la muestra de 30 bytes
            muestraDescifrada = bytearray([(inversoAlpha * (byte - beta)) % 256 for byte in muestraCifrada])
            
            # pasar la muestra por nuestro filtro de caracteres
            if textoLegible(muestraDescifrada):
                return alpha, beta
                
    return None, None

#descifrado completo
def descifrarDatos(datosCifrados, alpha, beta):
    inversoAlphaDesc = inversoMod(alpha)
    # Aplicando el corrimiento de bytes a todo el archivo mediante tabla de traduccion
    traduccion = bytearray([(inversoAlphaDesc * (i - beta)) % 256 for i in range(256)])
    return datosCifrados.translate(traduccion)

def main():
    if len(sys.argv) < 2:
        print("Uso: python descifrador_afin.py <archivoCifrado>")
        return
        
    rutaArchivo = sys.argv[1]
    
    try:
        with open(rutaArchivo, "rb") as f:
            datosCifrados = f.read()
    except Exception as e:
        print(f"Error al abrir el archivo: {e}")
        return

    print(f"Procesando: {rutaArchivo}...")

    # Buscar las llaves comprobando si el resultado es texto
    alpha, beta = dividirAfin(datosCifrados)
    
    if alpha is not None:
        print("[+] ¡Ataque exitoso! El contenido es texto legible.")
        print(f"[+] Llave alpha (a): {alpha}")
        print(f"[+] Llave beta (b): {beta}")
        
        # Identificar que cifrado clasico se uso
        if alpha == 1: print("[*] Cifrado Cesar.")
        elif beta == 0: print("[*] Cifrado Decimado.")
        else: print("[*] Cifrado Afin.")
        
        # Descifrar todo el archivo y guardarlo como .txt
        datosRecuperados = descifrarDatos(datosCifrados, alpha, beta)
        nombreFinal = f"recuperado_{rutaArchivo}.txt"
        
        with open(nombreFinal, "wb") as out_f:
            out_f.write(datosRecuperados)
            
        print(f"[+] Archivo guardado con exito como: {nombreFinal}")
    else:
        print("[-] No se hallaron llaves validas. El archivo podria no ser texto o requiere otro analisis.")

if __name__ == "__main__":
    main()