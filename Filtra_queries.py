#----------------QUERIZADOR------------------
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
import sys

# Función aux. para crear un generador y no tener que acceder a toda la lista en simultaneo
def chunks(iteracion, tam):
    it = iter(iteracion)
    for n in tam:
        yield list(islice(it,n))

# Constrimos el bucle que ejecuta la solicitud de inputs
while True:
    solicitud_ruta = input("Introduzca la ruta de trabajo:\n").strip()
    if solicitud_ruta.lower() == "exit":
        sys.exit()
    while True:
        solicitud_fichero = input("Introduzca el nombre del fichero que contiene los elementos a filtrar o \"Cambiar ruta\":\n").strip()
        breaker = solicitud_fichero.lower()
        if breaker == "exit":
            sys.exit()
        elif breaker == "cambiar ruta":
            break
        elif (solicitud_fichero.find(".txt") == -1):
            fichero_aux = solicitud_fichero + ".txt"
        else:
            fichero_aux = solicitud_fichero
        if os.path.exists(solicitud_ruta + '\\' + fichero_aux):
            fichero = fichero_aux
            break
        else:
            print("Fichero no encontrado en la ruta indicada.\n")
    if "fichero" in locals():
        break

# Se muestra eb pantalla la confirmación de utilizar el método estándar de filtrado o cambiarlo
estandar = input("Valores estándar por query generada:\n- 20.000 argumento.\n- 600 argumentos por filtro.\n Indica \'Y\' para confirmar, cualquier otra tecla para cambiar:\n")
if estandar.upper() == "Y":
    nquery = 20000
    nfiltro = 600
else:
    while True:
        try:
            nquery = int(input("Máximo de argumentos por query (Máx. 25.000):\n"))
            if nquery <= 25000:
                break
        except ValueError:
            print("Número no válido. Introduzca un entero (sin decimales).\n")
    while True:
        try:
            nfiltro = int(input("Máximo de argumentos por filtro. (Máx. 600):\n"))
            if nfiltro <= 1000:
                break
        except ValueError:
            print("Número no válido. Introduzca un entero (sin decimales).\n")

# Se solicita el campo a incluir en el filtro (ej. Nº de telefono, dni, etc)
solicitud_parametro = input("Introduzca el nombre del campo que desea filtrar:\n")

# Solicitud de entrada del fichero que contenga la query
while True:
    solicitud_query = input("Introduzca el nombre de la query donde quiere filtrar los valores:\n").strip()
    if solicitud_query.lower() == "exit":
        sys.exit()
    elif (solicitud_query.find(".txt") == -1):
        query = solicitud_query + ".txt"
    else:
        query = solicitud_query
    if os.path.exists(solicitud_ruta + '\\' + query):
        break
    else:
        print("Query no encontrada en la ruta indicada.")

# Se lee el fichero para recopilar la info a filtrar
with open(solicitud_ruta + '\\' + fichero, 'r') as f:
    lista_filtro = [line.rstrip() for line in f]

#Calculamos el num de iteraciones para la creacion de todas las queries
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
with open (solicitud_ruta + '\\' + query,'r') as f:
    string_query = f.read()
found_parentesis = string_query.find('()')
found_nombre = string_query.find('()')
if found_parentesis < 0:
    query_alerta = open(solicitud_ruta + '\\' + 'Error_query_gen.txt', 'w')
    query_alerta.write('No se encuentra \'()\' en la query')
    query_alerta.close()
    sys.exit()

#Bucle para la creacion de las queries
query_unificada = open(solicitud_ruta + '\\' + query[:-4] + '_' + name_txt,'w')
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
        valores = ','.join(f"'{v.replace("\'","")}'" for v in chunk)
        filtros.append(solicitud_parametro + " IN (" + valores + ")")
    bloque_filtro = '\nOR\n'.join(filtros)
    #Creamos los ficheros txt
    if found_nombre >= 0:
        query_final = open(solicitud_ruta + '\\' + query[-4] + '_' + str(i+1) + '.txt','w')
        query_final.write(string_query[:found_nombre] + '_' + str(i+1) + string_query[found_nombre:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:])
        query_final.close()
        query_unificada.write(string_query[:found_nombre] + '_' + str(i+1) + string_query[found_nombre:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:] + '\n' + '\n')
    else:
        query_final = open(solicitud_ruta + '\\' + query[-4] + '_' + str(i+1) + '.txt','w')
        query_final.write(string_query[:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:])
        query_final.close()
        query_unificada.write(string_query[:found_parentesis] + '(' + bloque_filtro + ')' + string_query[found_parentesis + 2:] + '\n' + '\n')
query_unificada.close()