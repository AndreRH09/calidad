import csv
import json
from datetime import date, timedelta
import os

def generar_factura(destinatario, email, telefono, items):
    # Cargar plantilla base
    with open("factura_base.json", "r", encoding="utf-8") as f:
        factura = json.load(f)

    # === Actualizar fechas ===
    hoy = date.today()
    factura["issueDate"] = hoy.isoformat()
    factura["deliveryDate"] = hoy.isoformat()
    factura["dueDate"] = (hoy + timedelta(days=10)).isoformat()

    # === Datos del comprador ===
    factura["buyer"]["name"] = destinatario
    factura["buyer"]["contact"]["name"] = destinatario
    factura["buyer"]["contact"]["email"] = email
    factura["buyer"]["contact"]["phone"] = telefono
    factura["buyer"]["electronicAddress"] = email

    # === Actualizar ítems ===
    factura["items"] = []
    total_neto = 0
    total_vat = 0
    total_gross = 0

    for item in items:
        nombre = item["nombre"]
        cantidad = item["cantidad"]
        precio_unitario = item["precio_unitario"]
        neto = round(precio_unitario / 1.19, 2)
        vat = round(precio_unitario - neto, 2)
        total_item = round(precio_unitario * cantidad, 2)

        item_data = {
            "name": nombre,
            "description": "",
            "quantity": cantidad,
            "quantityUnit": "H87",
            "grossUnitPrice": precio_unitario,
            "netUnitPrice": neto,
            "grossAmount": total_item,
            "netAmount": round(neto * cantidad, 2),
            "vatAmount": round(vat * cantidad, 2),
            "vatRate": 19,
            "vatCode": "S",
            "enteredUnitPrice": "gross",
            "allowances": [],
            "charges": [],
            "objectReferences": []
        }

        factura["items"].append(item_data)

        total_neto += neto * cantidad
        total_vat += vat * cantidad
        total_gross += total_item

    # === Totales ===
    factura["totals"]["netAmount"] = round(total_neto, 2)
    factura["totals"]["vatAmount"] = round(total_vat, 2)
    factura["totals"]["grossAmount"] = round(total_gross, 2)
    factura["totals"]["dueAmount"] = round(total_gross, 2)
    factura["taxes"]["S-19"]["netAmount"] = round(total_neto, 2)
    factura["taxes"]["S-19"]["vatAmount"] = round(total_vat, 2)

    # === Guardar resultado ===
    nombre_archivo = f"factura_{hoy}_{destinatario.replace(' ', '_')}.json"
    with open(nombre_archivo, "w", encoding="utf-8") as f:
        json.dump(factura, f, ensure_ascii=False, indent=4)

    print(f"✅ Factura generada: {nombre_archivo}")


def leer_csv_y_generar_facturas(archivo_csv):
    if not os.path.exists("factura_base.json"):
        print("❌ No se encontró 'factura_base.json'.")
        return

    with open(archivo_csv, newline='', encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            destinatario = row["destinatario"]
            email = row["email"]
            telefono = row["telefono"]

            # Procesar ítems del CSV
            items_str = row["items"]
            items = []
            for item_str in items_str.split(";"):
                nombre, cantidad, precio = item_str.split(":")
                items.append({
                    "nombre": nombre.strip(),
                    "cantidad": int(cantidad),
                    "precio_unitario": float(precio)
                })

            generar_factura(destinatario, email, telefono, items)


# === Ejecutar ===
if __name__ == "__main__":
    leer_csv_y_generar_facturas("facturas.csv")
