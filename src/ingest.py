"""Ingestão de currículos: leitura de PDFs, chunking e construção/carregamento do índice FAISS."""

from __future__ import annotations

import os
from typing import List, Optional

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import get_settings

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100


def get_embeddings() -> HuggingFaceEmbeddings:
    """Retorna o modelo de embeddings locais (gratuito, sem custo de API)."""
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def carregar_pdfs(diretorio: str) -> List[Document]:
    """Carrega todos os PDFs de um diretório como Documentos do LangChain."""
    documentos: List[Document] = []
    if not os.path.isdir(diretorio):
        return documentos

    for nome_arquivo in sorted(os.listdir(diretorio)):
        if not nome_arquivo.lower().endswith(".pdf"):
            continue
        caminho = os.path.join(diretorio, nome_arquivo)
        loader = PyPDFLoader(caminho)
        docs = loader.load()
        for doc in docs:
            doc.metadata["arquivo"] = nome_arquivo
            doc.metadata["fonte"] = caminho
        documentos.extend(docs)
    return documentos


def dividir_em_chunks(documentos: List[Document]) -> List[Document]:
    """Divide documentos em chunks menores para busca vetorial eficiente."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documentos)


def construir_indice(
    documentos: List[Document],
    persistir_em: Optional[str] = None,
) -> FAISS:
    """Constrói um índice FAISS a partir de documentos e opcionalmente persiste em disco."""
    embeddings = get_embeddings()
    indice = FAISS.from_documents(documentos, embeddings)
    if persistir_em:
        os.makedirs(persistir_em, exist_ok=True)
        indice.save_local(persistir_em)
    return indice


def carregar_ou_construir_indice(
    diretorio_pdfs: str,
    diretorio_indice: str,
) -> FAISS:
    """Carrega o índice FAISS do disco se existir; caso contrário, constrói a partir dos PDFs e salva."""
    embeddings = get_embeddings()
    indice_existe = os.path.isdir(diretorio_indice) and any(
        f.endswith((".faiss", ".pkl")) for f in os.listdir(diretorio_indice)
    )

    if indice_existe:
        return FAISS.load_local(
            diretorio_indice,
            embeddings,
            allow_dangerous_deserialization=True,
        )

    documentos = carregar_pdfs(diretorio_pdfs)
    if not documentos:
        raise FileNotFoundError(
            f"Nenhum PDF encontrado em {diretorio_pdfs} e índice não existe em {diretorio_indice}."
        )
    chunks = dividir_em_chunks(documentos)
    return construir_indice(chunks, persistir_em=diretorio_indice)
