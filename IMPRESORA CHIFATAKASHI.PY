import xml.etree.ElementTree as ET
import win32print
import win32ui
from tkinter import filedialog, messagebox
import tkinter as tk

def enviar_a_impresora(contenido):
    try:
        printer = win32print.GetDefaultPrinter()
        dc = win32ui.CreateDC()
        dc.CreatePrinterDC(printer)
        dc.StartDoc("Factura Artemisa")
        dc.StartPage()
        
        # Fuente optimizada para POS-80
        font = win32ui.CreateFont({"name": "Courier New", "height": 34, "weight": 400})
        dc.SelectObject(font)
        
        y = 10
        for linea in contenido.split('\n'):
            dc.TextOut(5, y, linea)
            y += 36
            
        dc.EndPage()
        dc.EndDoc()
        dc.DeleteDC()
        messagebox.showinfo("Impresión", "Ticket enviado con éxito.")
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo imprimir: {e}")

def procesar_factura_especifica():
    ruta = filedialog.askopenfilename(filetypes=[("XML SRI", "*.xml")])
    if not ruta: return

    try:
        tree = ET.parse(ruta)
        root = tree.getroot()
        
        # Extraer datos de infoTributaria
        tribu = root.find('infoTributaria')
        emisor = tribu.find('razonSocial').text
        ruc_emisor = tribu.find('ruc').text
        secuencial = tribu.find('secuencial').text

        # Extraer datos de infoFactura
        info = root.find('infoFactura')
        fecha = info.find('fechaEmision').text
        cliente = info.find('razonSocialComprador').text
        ruc_cliente = info.find('identificacionComprador').text
        total = info.find('importeTotal').text

        # Construir el cuerpo del ticket
        sep = "-" * 38 + "\n"
        ticket = f"{emisor[:38].center(38)}\n"
        ticket += f"RUC: {ruc_emisor}\n".center(38)
        ticket += f"FAC: {secuencial}\n".center(38)
        ticket += sep
        ticket += f"FECHA: {fecha}\n"
        ticket += f"CLIENTE: {cliente[:29]}\n"
        ticket += f"RUC/CI: {ruc_cliente}\n"
        ticket += sep
        ticket += f"{'CANT':<5}{'DESCRIPCION':<18}{'TOTAL':>10}\n"
        ticket += sep

        # Lógica para la sección <detalles>
        for det in root.findall('.//detalle'):
            cant = det.find('cantidad').text
            desc = det.find('descripcion').text[:17]
            v_total = det.find('precioTotalSinImpuesto').text
            ticket += f"{cant:<5}{desc:<18}${v_total:>9}\n"

        ticket += sep
        ticket += f"{'TOTAL A PAGAR:':<24}${total:>10}\n"
        ticket += sep
        ticket += "  Servicio de Impresión Artemisa  \n"

        enviar_a_impresora(ticket)

    except Exception as e:
        messagebox.showerror("Error", f"Este XML tiene un formato distinto:\n{e}")

# Ventana Principal
root = tk.Tk()
root.title("Artemisa POS - Edición Especial")
root.geometry("350x250")

tk.Label(root, text="Impresión Chifa Takashi", font=("Arial", 12, "bold")).pack(pady=20)
tk.Button(root, text="Cargar Factura XML", command=procesar_factura_especifica, 
          bg="#E11D48", fg="white", font=("Arial", 10, "bold"), height=2).pack(fill="x", padx=40)

root.mainloop()