import requests
from bs4 import BeautifulSoup
import pandas as pd
import concurrent.futures

def scrape_page(i):

    try:
        url = f"https://elfondoenlinea.com/busqueda.aspx?buscar=&_tit=1&_autor=1&_isb=1&n=24&p={i}&ord=relevancia"
        resp = requests.get(url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
        resp.raise_for_status()
        print(f"Página {i} cargada correctamente.")
        
        soup = BeautifulSoup(resp.content, "html.parser")
        
        # --- Extracción de datos ---
        m_libros = soup.find_all("p", class_="col-title")
        m_autor = soup.find_all("p", class_=["col-autor"])
        m_precio = soup.find_all("p", class_="col-price")
        
        page_nombres = [libro.text.strip() for libro in m_libros]
        page_autores = [autor.text.strip() for autor in m_autor]
        page_precios = [precio.text.strip() for precio in m_precio]
        
        return page_nombres, page_autores, page_precios

    except requests.exceptions.RequestException as e:
        print(f"Error al cargar la página {i}: {e}")
        return [], [], []

nombres_libros = []
autores = []
precio = []


with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
    future_to_page = {executor.submit(scrape_page, i): i for i in range(0, 3084)}
    
    for future in concurrent.futures.as_completed(future_to_page):
        page_num = future_to_page[future]
        try:
            nombres, auts, price = future.result()
            nombres_libros.extend(nombres)
            autores.extend(auts)
            precio.extend(price)
        except Exception as exc:
            print(f"La página {page_num} generó una excepción: {exc}")

if nombres_libros and autores and precio:
    df = pd.DataFrame({"Nombre del Libro": nombres_libros, "Autor": autores, "Precio": precio})
    df.drop_duplicates(inplace=True)
    df.to_csv("Libros_FCE.csv", index=False)

    print(f"\nSe encontraron {len(df)} libros disponibles.")
    print("\nArchivo 'Libros_FCE.csv' creado con éxito.")
else:
    print("\nNo se pudo extraer ningún libro. El archivo CSV no fue creado.")