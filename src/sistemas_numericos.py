# =============================================================================
# MÓDULO 2 — SISTEMAS NUMÉRICOS Y CRIPTOGRAFÍA BÁSICA
# =============================================================================
#
# Aplica conversiones de sistemas numéricos a los IDs de los barrios
# de Cartagena y a las distancias de la red vial.
#
# Contenido:
#   - Conversión: decimal ↔ binario ↔ hexadecimal (manual, sin bin()/hex())
#   - Codificación XOR simple (criptografía básica) sobre IDs de barrios
#   - Representación de la tabla de nodos en múltiples bases
# =============================================================================

from src.datos import BARRIOS, BARRIO_ID, ID_BARRIO, ARISTAS

SEP      = "=" * 64
SEP_FINO = "-" * 64


class SistemasNumericos:
    """Conversiones entre bases numéricas y codificación XOR básica."""

    # ------------------------------------------------------------------
    # CONVERSIONES MANUALES (sin usar bin(), hex(), int() con base)
    # ------------------------------------------------------------------

    def decimal_a_binario(self, n):
        """Convierte entero decimal a cadena binaria paso a paso."""
        if n == 0:
            return "0", []
        pasos  = []
        bits   = []
        resto  = n
        while resto > 0:
            # divmod(n, 2) retorna (cociente, resto); el resto es el bit actual
            cociente, bit = divmod(resto, 2)
            pasos.append((resto, cociente, bit))
            bits.append(str(bit))
            resto = cociente
        # Los bits se generan del menos al más significativo; reversed los ordena
        binario = "".join(reversed(bits))
        return binario, pasos

    def binario_a_decimal(self, cadena):
        """Convierte cadena binaria a entero decimal."""
        resultado = 0
        pasos     = []
        for idx, bit in enumerate(reversed(cadena)):
            potencia = 2 ** idx
            valor    = int(bit) * potencia
            resultado += valor
            pasos.append((bit, idx, potencia, valor))
        return resultado, pasos

    def decimal_a_hex(self, n):
        """Convierte entero decimal a cadena hexadecimal."""
        DIGITOS_HEX = "0123456789ABCDEF"
        if n == 0:
            return "0", []
        pasos   = []
        digitos = []
        resto   = n
        while resto > 0:
            cociente, rem = divmod(resto, 16)
            pasos.append((resto, cociente, rem, DIGITOS_HEX[rem]))
            digitos.append(DIGITOS_HEX[rem])
            resto = cociente
        hexadecimal = "".join(reversed(digitos))
        return hexadecimal, pasos

    def hex_a_decimal(self, cadena):
        """Convierte cadena hexadecimal a entero decimal."""
        DIGITOS_HEX = "0123456789ABCDEF"
        resultado   = 0
        pasos       = []
        for idx, dig in enumerate(reversed(cadena.upper())):
            valor_dig = DIGITOS_HEX.index(dig)
            potencia  = 16 ** idx
            valor     = valor_dig * potencia
            resultado += valor
            pasos.append((dig, valor_dig, idx, potencia, valor))
        return resultado, pasos

    def binario_a_hex(self, cadena):
        """Convierte binario a hexadecimal (vía decimal)."""
        decimal, _ = self.binario_a_decimal(cadena)
        hexadec, _ = self.decimal_a_hex(decimal)
        return hexadec

    # ------------------------------------------------------------------
    # CODIFICACIÓN XOR — criptografía básica
    # ------------------------------------------------------------------

    def codificar_xor(self, valor, clave):
        """Codifica un entero aplicando XOR bit a bit con la clave."""
        return valor ^ clave

    def decodificar_xor(self, codificado, clave):
        """XOR es simétrico: aplicar la misma clave dos veces devuelve el original."""
        return codificado ^ clave

    def codificar_mensaje_barrios(self, lista_ids, clave):
        """Codifica una secuencia de IDs de barrios con XOR."""
        return [self.codificar_xor(id_, clave) for id_ in lista_ids]

    # ------------------------------------------------------------------
    # VISUALIZACIÓN
    # ------------------------------------------------------------------

    def mostrar_tabla_bases(self):
        print(f"\n{SEP}")
        print("  TABLA DE BARRIOS — Decimal, Binario, Hexadecimal")
        print(SEP)
        print(f"  {'ID':>4}  {'Barrio':<22} {'Decimal':>7}  {'Binario':>8}  {'Hex':>4}")
        print(f"  {SEP_FINO}")
        for barrio in BARRIOS:
            id_ = BARRIO_ID[barrio]
            bin_, _ = self.decimal_a_binario(id_)
            hex_, _ = self.decimal_a_hex(id_)
            print(f"  {id_:>4}  {barrio:<22} {id_:>7}  {bin_:>8}  {hex_:>4}")
        print(SEP)

    def mostrar_conversion_detalle(self, n):
        print(f"\n{SEP}")
        print(f"  CONVERSIÓN PASO A PASO — Decimal {n}")
        print(SEP)

        # Decimal → Binario
        bin_, pasos_bin = self.decimal_a_binario(n)
        print(f"\n  Decimal → Binario:")
        print(f"  {'Número':>8}  {'÷2':>4}  {'Cociente':>9}  {'Bit (resto)':>11}")
        print(f"  {SEP_FINO}")
        for (num, coc, bit) in pasos_bin:
            print(f"  {num:>8}  {'÷2':>4}  {coc:>9}  {bit:>11}")
        print(f"  Leer bits de abajo hacia arriba: {n}₁₀ = {bin_}₂")

        # Decimal → Hexadecimal
        hex_, pasos_hex = self.decimal_a_hex(n)
        print(f"\n  Decimal → Hexadecimal:")
        print(f"  {'Número':>8}  {'÷16':>5}  {'Cociente':>9}  {'Dígito hex':>11}")
        print(f"  {SEP_FINO}")
        for (num, coc, rem, dig) in pasos_hex:
            print(f"  {num:>8}  {'÷16':>5}  {coc:>9}  {dig:>11}")
        print(f"  Leer dígitos de abajo hacia arriba: {n}₁₀ = {hex_}₁₆")

        # Verificación inversa
        dec_b, _ = self.binario_a_decimal(bin_)
        dec_h, _ = self.hex_a_decimal(hex_)
        print(f"\n  Verificación inversa:")
        print(f"  {bin_}₂  → decimal = {dec_b}  {'✓' if dec_b == n else '✗'}")
        print(f"  {hex_}₁₆ → decimal = {dec_h}  {'✓' if dec_h == n else '✗'}")
        print(SEP)

    def mostrar_tabla_aristas_hex(self):
        print(f"\n{SEP}")
        print("  DISTANCIAS DE ARISTAS — En km y representación hexadecimal")
        print(f"  (distancia × 10 para trabajar con enteros)")
        print(SEP)
        print(f"  {'Origen':<22} {'Destino':<22} {'km':>5}  {'×10':>5}  {'Hex':>4}")
        print(f"  {SEP_FINO}")
        for (o, d, km) in ARISTAS:
            km_int  = int(km * 10)
            hex_, _ = self.decimal_a_hex(km_int)
            print(f"  {o:<22} {d:<22} {km:>5.1f}  {km_int:>5}  {hex_:>4}")
        print(SEP)

    def mostrar_codificacion_xor(self):
        print(f"\n{SEP}")
        print("  CODIFICACIÓN XOR — Transmisión de Rutas")
        print(SEP)
        CLAVE = 0b1010   # 10 en decimal — clave de ejemplo

        ruta_ejemplo = ["Centro Histórico", "Manga", "El Bosque", "El Campestre"]
        ids_ruta     = [BARRIO_ID[b] for b in ruta_ejemplo]

        print(f"  Clave XOR      : {CLAVE} = {self.decimal_a_binario(CLAVE)[0]}₂")
        print(f"  Ruta original  : {' → '.join(ruta_ejemplo)}")
        print(f"  IDs originales : {ids_ruta}")
        print()

        codificados   = self.codificar_mensaje_barrios(ids_ruta, CLAVE)
        decodificados = [self.decodificar_xor(c, CLAVE) for c in codificados]

        print(f"  {'Barrio':<22} {'ID':>4}  {'ID bin':>8}  {'XOR':>4}  {'XOR bin':>8}  {'Desc':>4}")
        print(f"  {SEP_FINO}")
        for barrio, id_, cod in zip(ruta_ejemplo, ids_ruta, codificados):
            bin_id,  _ = self.decimal_a_binario(id_)
            bin_cod, _ = self.decimal_a_binario(cod)
            print(f"  {barrio:<22} {id_:>4}  {bin_id:>8}  {cod:>4}  {bin_cod:>8}  {self.decodificar_xor(cod, CLAVE):>4}")

        print()
        print(f"  IDs codificados  : {codificados}")
        print(f"  IDs decodificados: {decodificados}")
        integridad = ids_ruta == decodificados
        print(f"  Integridad       : {'✓ Correcto' if integridad else '✗ Error'}")
        print(SEP)

    def mostrar_todo(self):
        self.mostrar_tabla_bases()
        self.mostrar_conversion_detalle(BARRIO_ID["El Campestre"])  # ID 9
        self.mostrar_tabla_aristas_hex()
        self.mostrar_codificacion_xor()


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    sn = SistemasNumericos()
    sn.mostrar_todo()
