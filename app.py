import streamlit as st
import pandas as pd
st.set_page_config(
    page_title="Dashboard Financeiro",
    layout="wide"
)

# =========================
# TÍTULO
# =========================

st.title("Dashboard Financeiro")

# =========================
# UPLOAD DE MÚLTIPLOS ARQUIVOS
# =========================

arquivos = st.file_uploader(
    "Selecione uma ou mais planilhas Excel",
    type=["xlsx", "csv"],
    accept_multiple_files=True
)

# =========================
# PROCESSAMENTO
# =========================

if arquivos:

    lista_df = []

    # =========================
    # LEITURA DOS ARQUIVOS
    # =========================

    for arquivo in arquivos:

        # =========================
        # NUBANK
        # =========================

        if "nubank" in arquivo.name.lower():

            df = pd.read_csv(arquivo)

            df = df.rename(columns={
                "Descrição": "Descricao"
            })

            # Mantém apenas colunas relevantes
            df = df[["Data", "Descricao", "Valor"]]

            # Remove negativos
            df["Valor"] = df["Valor"].abs()
            df["Banco"] = "Nubank"

        # =========================
        # BS2
        # =========================

        elif "bs2" in arquivo.name.lower():

            df = pd.read_csv(
                arquivo,
                sep=";",
                skiprows=10,
                engine="python"
            )

            # Remove espaços extras
            df.columns = df.columns.str.strip()

            df = df.rename(columns={
                "Tipo": "Descricao"
            })

            # Mantém apenas colunas relevantes
            df = df[["Data", "Descricao", "Valor"]]

            # Limpa valor
            df["Valor"] = (
                df["Valor"]
                .astype(str)
                .str.replace("R$", "", regex=False)
                .str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False)
                .str.strip()
            )

            # Converte para número
            df["Valor"] = pd.to_numeric(
                df["Valor"],
                errors="coerce"
            )

            # Remove negativos
            df["Valor"] = df["Valor"].abs()
            df["Banco"] = "BS2"
        # =========================
        # C6
        # =========================

        elif "c6" in arquivo.name.lower():

            df = pd.read_csv(
                arquivo,
                sep=",",
                skiprows=8,
                engine="python"
            )

            # Remove espaços extras
            df.columns = df.columns.str.strip()

            # Renomeia colunas
            df = df.rename(columns={
                "Data Lançamento": "Data",
                "Descrição": "Descricao",
                "Entrada(R$)": "Valor"
            })

            # Mantém apenas colunas relevantes
            df = df[["Data", "Descricao", "Valor"]]

            # Converte valor
            df["Valor"] = pd.to_numeric(
                df["Valor"],
                errors="coerce"
            )

            # Remove negativos
            df["Valor"] = df["Valor"].abs()

            # Banco
            df["Banco"] = "C6"
        # =========================
        # ADICIONA ARQUIVO
        # =========================

        df["Arquivo"] = arquivo.name

        lista_df.append(df)

    # =========================
    # CONSOLIDA
    # =========================

    df = pd.concat(lista_df, ignore_index=True)

    # =========================
    # DADOS CARREGADOS
    # =========================

    st.subheader("Dados carregados")

    df_exibicao = df.copy()

    # Formata moeda
    df_exibicao["Valor"] = df_exibicao["Valor"].map(
        lambda x: f"R$ {x:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    # Exibe apenas colunas relevantes
    st.dataframe(
        df_exibicao[
            ["Banco", "Data", "Descricao", "Valor", "Arquivo"]
        ],
        hide_index=True
    )
    # =========================
    # INDICADORES OPERACIONAIS
    # =========================

    st.subheader("Indicadores Operacionais")

    # =========================
    # FILTRO BS2
    # =========================

    # =========================
    # BS2 - CONTA INTERN
    # =========================

    bs2_conta_intern = df[
        (df["Banco"] == "BS2") &
        (df["Descricao"] == "RECEBIM DA CONTA-INTERN")
    ]

    total_conta_intern = bs2_conta_intern["Valor"].sum()

    # =========================
    # BS2 - TED
    # =========================

    bs2_ted = df[
        (df["Banco"] == "BS2") &
        (df["Descricao"] == "RECEBIMENTO TED")
    ]

    total_ted = bs2_ted["Valor"].sum()

    # =========================
    # FILTRO NUBANK
    # =========================

    nubank_filtrado = df[
        (df["Banco"] == "Nubank") &
        (
            df["Descricao"] ==
            "Transferência enviada pelo Pix - PARALLAX PARTICIPACOES LTDA - 31.916.635/0001-67 - BCO BRADESCO S.A. (0237) Agência: 134 Conta: 8151-5"
        )
    ]

    total_nubank = nubank_filtrado["Valor"].sum()

    # =========================
    # FILTRO C6
    # =========================

    c6_filtrado = df[
        (df["Banco"] == "C6") &
        (
            df["Descricao"] ==
            "Transferência de C6 Conta Global"
        )
    ]

    total_c6 = c6_filtrado["Valor"].sum()

        # =========================
    # CONSOLIDAÇÃO FINAL
    # =========================

    servicos_exportação = (
        total_conta_intern +
        total_c6
    )

    servicos_nacionais = total_ted

    transferencias_parallax = total_nubank

    # =========================
    # EXIBE KPIs
    # =========================

    col1, col2 = st.columns(2)

    col1.metric(
        "BS2 Conta Intern",
        f"R$ {total_conta_intern:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    col2.metric(
        "BS2 TED",
        f"R$ {total_ted:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Total PIX Nubank",
        f"R$ {total_nubank:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )
    col4.metric(
        "C6 Conta Global",
        f"R$ {total_c6:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )
    # =========================
    # RESULTADO CONSOLIDADO
    # =========================

    st.subheader("Resultado Consolidado")

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "Serviços de Exportação",
        f"R$ {servicos_exportação:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    col6.metric(
        "Serviços Nacionais",
        f"R$ {servicos_nacionais:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    col7.metric(
        "Transferências Parallax",
        f"R$ {transferencias_parallax:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )    