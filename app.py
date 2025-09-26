import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import io

headers = {"User-Agent": "Mozilla/5.0"}

origens = {
    "vibrador": "https://www.sexyimport.com.br/?115.0.0.0,0,{},0,0,0,vibrador.html",
    "masturbador": "https://www.sexyimport.com.br/?116.0.0.0,0,{},0,0,0,masturbador.html",
    "proteses": "https://www.sexyimport.com.br/?117.0.0.0,0,{},0,0,0,proteses.html",
    "plug-anal": "https://www.sexyimport.com.br/?118.0.0.0,0,{},0,0,0,plug-anal.html",
    "fetiche-e-sado": "https://www.sexyimport.com.br/?119.0.0.0,0,{},0,0,0,fetiche-e-sado.html",
    "acessorios": "https://www.sexyimport.com.br/?120.0.0.0,0,{},0,0,0,acessorios.html"
}

marcas = [40, 41, 42, 43, 45, 48, 52, 57, 59, 60, 61, 62, 63, 64, 69, 72, 73, 75, 76]

def buscar_origem(nome_origem, url_base):
    produtos = []
    pagina = 1
    while True:
        url = url_base.format(pagina)
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        nomes = soup.find_all("span", class_="titulo")
        if not nomes:
            break
        for nome_tag in nomes:
            nome = nome_tag.text.strip()
            codigo_tag = nome_tag.find_next("div", class_="titulo")
            codigo = codigo_tag.text.strip() if codigo_tag else "Código não encontrado"
            botao = nome_tag.find_next("button")
            if botao:
                classes = " ".join(botao.get("class", []))
                if "azul" in classes:
                    disponibilidade = "Disponível"
                elif "cinza" in classes:
                    disponibilidade = "Indisponível"
                else:
                    disponibilidade = "Não identificado"
            else:
                disponibilidade = "Não identificado"
            produtos.append({
                "Origem": nome_origem,
                "Nome": nome,
                "Código": codigo,
                "Disponibilidade": disponibilidade
            })
        pagina += 1
    return produtos

def buscar_marca(marca):
    produtos = []
    pagina = 1
    while True:
        url = f"https://www.sexyimport.com.br/busca.asp?dep=0&busca=&marca={marca}&pg={pagina}"
        try:
            response = requests.get(url, headers=headers, timeout=5)
            soup = BeautifulSoup(response.text, "html.parser")
            nomes = soup.find_all("span", class_="titulo")
            if not nomes:
                break
            for nome_tag in nomes:
                nome = nome_tag.text.strip()
                codigo_tag = nome_tag.find_next("div", class_="titulo")
                codigo = codigo_tag.text.strip() if codigo_tag else "Código não encontrado"
                botao = nome_tag.find_next("button")
                if botao:
                    classes = " ".join(botao.get("class", []))
                    if "azul" in classes:
                        disponibilidade = "Disponível"
                    elif "cinza" in classes:
                        disponibilidade = "Indisponível"
                    else:
                        disponibilidade = "Não identificado"
                else:
                    disponibilidade = "Não identificado"
                produtos.append({
                    "Origem": f"marca_{marca}",
                    "Nome": nome,
                    "Código": codigo,
                    "Disponibilidade": disponibilidade
                })
            pagina += 1
        except requests.exceptions.RequestException:
            break
    return produtos

st.set_page_config(page_title="Catálogo SexyImport", layout="wide")
st.title("📦 Catálogo SexyImport")
st.write("Escolha uma origem abaixo para buscar os produtos e gerar o catálogo.")

todos_produtos = []

# 🔹 Origens em duas colunas
st.subheader("🧩 Origem")
origem_cols = st.columns(2)
for i, (nome_origem, url_base) in enumerate(origens.items()):
    with origem_cols[i % 2]:
        if st.button(nome_origem):
            todos_produtos = buscar_origem(nome_origem, url_base)

# 🔹 Marcas em duas colunas
st.subheader("🏷️ Marcas")
marca_cols = st.columns(2)
for i, marca in enumerate(marcas):
    with marca_cols[i % 2]:
        if st.button(f"marca_{marca}"):
            todos_produtos = buscar_marca(marca)

# 🔹 Botão para buscar tudo
st.subheader("📊 Catálogo completo")
if st.button("Todos"):
    for nome_origem, url_base in origens.items():
        todos_produtos.extend(buscar_origem(nome_origem, url_base))
    for marca in marcas:
        todos_produtos.extend(buscar_marca(marca))

# 🔹 Exibir e baixar resultados
if todos_produtos:
    df = pd.DataFrame(todos_produtos)
    df_deduplicado = df.drop_duplicates(subset=["Nome", "Código"])
    st.success(f"✅ {len(df_deduplicado)} produtos encontrados após deduplicação.")
    st.dataframe(df_deduplicado)

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_deduplicado.to_excel(writer, index=False)
    buffer.seek(0)

    st.download_button(
        label="📥 Baixar Excel",
        data=buffer,
        file_name="catalogo_sexyimport.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
