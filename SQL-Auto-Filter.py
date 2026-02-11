#----------------SQL-AUTO-FILTER------------------
# Autor: Samuel de la Cruz Gracia

# Descripcion:
# Este programa toma un fichero en formato .txt, en el que los datos estan agrupados en una columna y los introduce como un filtro
# en un script de SQL. Para ello se necesita tener otro fichero en formato .txt con el script de SQL y en el lugar donde se quiera 
# introducir el filtro escribir un doble parentesis "()". Para evitar problemas con la longitud de los filtros en SQL tambien
# se solicita la longitud maxima permitida para cada filtro y el tamaño en el que debe agruparse los datos del filtro por los ORs.
# Para evitar problemas y obtener el codigo de SQL correctamente separado y los datos agrupados es necesario que, en el fichero
# original con el codigo inicial de SQL, el formato de salida sea un .csv

from itertools import islice
import os
import tkinter as tk
from tkinter import messagebox

# Funcion de checkbox para habilitar edicion de valores
def habilitar_edicion():
    if checkbox_var.get():
        # Habilitamos la edición
        entrada_nquery.config(state = "normal")
        entrada_nfiltro.config(state = "normal")
    else:
        # Deshabilitamos y restauramos valores
        entrada_nquery.delete(0, tk.END)
        entrada_nquery.insert(0, text_nquery)
        entrada_nquery.config(state = "disable")

        entrada_nfiltro.delete(0, tk.END)
        entrada_nfiltro.insert(0, text_nfilter)
        entrada_nfiltro.config(state = "disable")
        
# Función aux. para crear un generador y no tener que acceder a toda la lista en simultaneo
def chunks(iteracion, tam):
    it = iter(iteracion)
    for n in tam:
        yield list(islice(it,n))

# Función para la creación de queries filtradas
def fabricator (ruta, fichero, query, parametro, nquery, nfiltro):
    # Comprobaciones iniciales
    if not os.path.isdir(ruta):
        raise ValueError("La ruta introducida no existe")
    
    ruta_fichero = os.path.join(ruta, fichero)
    if not os.path.exists(ruta_fichero):
        raise ValueError("El fichero de valores indicado no existe")
    
    ruta_query = os.path.join(ruta, query)
    if not os.path.exists(ruta_query):
        raise ValueError("El fichero de query indicado no existe")
    
    # Abrimos y guardamos la info del fichero para poder usarla
    with open(ruta_fichero, "r") as f:
        lista_filtro = [line.rstrip() for line in f]
    
    if not lista_filtro:
        raise ValueError("El fichero indicado se encuentra vacío")
    
    # Calculos para determinar la cantidad de queries a crear
    iter_creacion = (len(lista_filtro) + nquery - 1) // nquery + 1
    length_to_split_query = [nquery] * (iter_creacion - 1)
    #Si la lista no es multiplo del limite de valores por query se modifica el último valor
    resto = len(lista_filtro) % nquery
    if resto != 0:
        length_to_split_query[-1] = resto

    #Creamos la lista con la info para la creacion de cada query
    Output_queries = chunks(lista_filtro, length_to_split_query)

    if len(lista_filtro) > nfiltro:
        name_txt = "_Unificada.txt"
    else:
        name_txt = "_Unica.txt"

    #Buscamos en la query los valore () y .csv
    with open (ruta_query,'r') as f:
        string_query = f.read()
    found_parentesis = string_query.find('()')
    found_nombre = string_query.find('.csv\';')
    if found_parentesis < 0:
        raise ValueError("No se encuentra '()' en la query")
    
    name_query = query[:-4] + '_' + name_txt
    ruta_query_unif = os.path.join(ruta, name_query)

    # Creación de queries finales
    with open(ruta_query_unif, "w") as query_unificada:
        for i in range(iter_creacion - 1):
            Output_chunk = next(Output_queries)
            iter_filtro = (len(Output_chunk) + nfiltro - 1)// nfiltro + 1
            length_to_split_filtro = [nfiltro] * (iter_filtro - 1)
            resto = len(Output_chunk) % nfiltro
            if resto != 0:
                length_to_split_filtro[-1] = resto
            #Creamos la lista de valores a añadir en cada query.
            filtros = []
        
            for chunk in chunks(Output_chunk, length_to_split_filtro):
                # Se elige si se quiere con comillas o no
                if habilitar_comillas.get():
                    valores = ','.join("'" + v.replace("'","") + "'" for v in chunk)
                else:
                    valores = ','.join(v.replace("'","") for v in chunk)
            
                filtros.append(parametro + " IN (" + valores + ")")
        
            bloque_filtro = '\nOR\n'.join(filtros)
        
            #Creamos los ficheros txt
            if found_nombre >= 0:
                contenido_filtro = (string_query[:found_nombre] + '_' + str(i + 1) + string_query[found_nombre:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:])
            else:
                contenido_filtro = (string_query[:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:])
        
            query_individual = os.path.join(ruta, query[:-4] + '_' + str(i + 1) + '.txt')
            with open(query_individual,"w") as qi:
                qi.write(contenido_filtro)
            query_unificada.write(contenido_filtro + '\n\n')
    return name_query

def ejecucion_script():
    try:
        valor_ruta = entrada_ruta.get().strip()
        valor_fichero = entrada_fichero.get().strip()
        valor_parametro = entrada_parametro.get().strip()
        valor_query = entrada_query.get().strip()

        # Comprobaciones previas
        if not valor_ruta:
            raise ValueError("El campo de la ruta no puede estar vacío")
        if not valor_fichero:
            raise ValueError("El campo de fichero no puede estar vacío")
        if not valor_query:
            raise ValueError("El campo de query no puede estar vacío")

        if valor_fichero.find(".txt") == -1:
            valor_fichero = valor_fichero + ".txt"
        
        if valor_query.find("txt") == -1:
            valor_query = valor_query + ".txt"
        
        # Contruimos las entradas de los valores predeterminados cuando se habilita la modif de estos
        if checkbox_var.get():
            if not entrada_nquery.get() or not entrada_nfiltro.get():
                raise ValueError("Los campos con nº mximo de valores no pueden estar vacíos")
            valor_nquery = int(entrada_nquery.get())
            valor_nfiltro = int(entrada_nfiltro.get())

            if valor_nquery <= 0 or valor_nquery > 25000:
                raise ValueError("El nº máximo de valores a filtrar por query debe ser mayor que 0 y menor que 25.000")
            if valor_nfiltro <= 0 or valor_nfiltro > 1000:
                raise ValueError("El nº máximo de valores a filtrar por filtro debe ser mayor que 0 y menor que 1.000")
        else:
            valor_nquery = 20000
            valor_nfiltro = 600
        
        # Con los valores tomados se ejecuta la func. fabricator()
        name_query = fabricator(valor_ruta, valor_fichero, valor_query, valor_parametro, valor_nquery, valor_nfiltro)

        # Mostramos en panralla mensaje de ejecución correcta
        messagebox.showinfo("Correcto", "El código se ha ejecutado correctamente. Se ha creado:\n '" + name_query + "'")
            
    except ValueError as error:
        messagebox.showerror("Error en los datos", str(error))
    except Exception as error:
        messagebox.showerror("Error inesperado", f"Ocurrió un error en la ejecución del código:\n{error}")

########## DEFINICIÓN DE LA VENTANA ##################

root = tk.Tk()
root.title("SQL Auto-filter")
root.geometry("420x400")
root.resizable(False,False)

# Campo para ruta
tk.Label(root, text = r"Work path (e.g -> C:\Users\user\...\Queries):").pack(anchor = "w", padx = 10, pady = (5,0))
frame_ruta = tk.Frame(root)
frame_ruta.pack(padx = 10, pady = 0, anchor = "w")
entrada_ruta = tk.Entry(frame_ruta, width = 60)
entrada_ruta.pack(side = "left")
tk.Button(frame_ruta, text = "🗑", font = ("Arial",11), command= lambda:entrada_ruta.delete(0, tk.END)).pack(side = "left", padx = 5)

# Campo filtro
tk.Label(root, text = r"File with values for the filter (e.g -> customers.txt):").pack(anchor = "w", padx = 10, pady = (5,0))
frame_fichero = tk.Frame(root)
frame_fichero.pack(padx = 10, pady = 0, anchor = "w")
entrada_fichero = tk.Entry(frame_fichero, width = 60)
entrada_fichero.pack(side = "left")
tk.Button(frame_fichero, text = "🗑", font = ("Arial",11), command= lambda:entrada_fichero.delete(0, tk.END)).pack(side = "left", padx = 5)

# Campo query
tk.Label(root, text = r"File containing the SQL query (Ex -> query_customer_billing.txt):").pack(anchor = "w", padx = 10, pady = (5,0))
frame_query = tk.Frame(root)
frame_query.pack(padx = 10, pady = 0, anchor = "w")
entrada_query = tk.Entry(frame_query, width = 60)
entrada_query.pack(side = "left")
tk.Button(frame_query, text = "🗑", font = ("Arial",11), command= lambda:entrada_query.delete(0, tk.END)).pack(side = "left", padx = 5)

# Campo parametro
tk.Label(root, text = r"Name of the column to apply the filter (Ex -> CUSTOMER_KEY):").pack(anchor = "w", padx = 10, pady = (5,0))
frame_parametro = tk.Frame(root)
frame_parametro.pack(padx = 10, pady = 0, anchor = "w")
entrada_parametro = tk.Entry(frame_parametro, width = 60)
entrada_parametro.pack(side = "left")
tk.Button(frame_parametro, text = "🗑", font = ("Arial",11), command= lambda:entrada_parametro.delete(0, tk.END)).pack(side = "left", padx = 5)

# Checkbox comillas
habilitar_comillas = tk.BooleanVar(value=True)
tk.Checkbutton(root, text = "Use quotes in the filter.", variable = habilitar_comillas).pack(anchor = "w", padx = 10, pady = 0)

# Checkbox valores predeterminados
checkbox_var = tk.BooleanVar()
tk.Checkbutton(root, text = "Modify standard values.", variable = checkbox_var, command = habilitar_edicion).pack(anchor = "w", padx = 10, pady = 0)

text_nquery = "20.000"
text_nfilter = "600"

frame_valores = tk.Frame(root)
frame_valores.pack(anchor= "w", padx= 10)

tk.Label(frame_valores, text = "Default number of values per query is 20,000:").grid(row= 0, column=0, sticky= "w")
entrada_nquery = tk.Entry(frame_valores, width = 10)
entrada_nquery.insert(0, text_nquery)
entrada_nquery.config(state= "disabled")
entrada_nquery.grid(row= 0, column= 1, padx= 5)
tk.Button(frame_valores, text = "🗑", font = ("Arial",11), command= lambda:entrada_nquery.delete(0, tk.END)).grid(row= 0, column= 2)

tk.Label(frame_valores, text = "Default number of values per filter is 600:").grid(row= 1, column=0, sticky= "w")
entrada_nfiltro = tk.Entry(frame_valores, width = 10)
entrada_nfiltro.insert(0, text_nfilter)
entrada_nfiltro.config(state= "disabled")
entrada_nfiltro.grid(row= 1, column= 1, padx= 5)
tk.Button(frame_valores, text = "🗑", font = ("Arial",11), command= lambda:entrada_nfiltro.delete(0, tk.END)).grid(row= 1, column= 2)

# Boton de ejecución
tk.Button(root, text= "Run", command= ejecucion_script, width= 20, bg = "#4CAF50", fg = "black").pack(pady= 10)


root.mainloop()