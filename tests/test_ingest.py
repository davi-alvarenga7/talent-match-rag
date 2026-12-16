"""Testes de unidade e integração para src/ingest.py."""

from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import pytest
from fpdf import FPDF

from ingest import carregar_pdfs, carregar_ou_construir_indice, dividir_em_chunks


def _criar_pdf_valido(caminho: str, texto: str = "Conteudo de teste do curriculo.") -> None:
    """Cria um PDF valido usando fpdf2."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 10, texto)
    pdf.output(caminho)


class TestCarregarPDFs:
    """Testes para carregar_pdfs."""

    def test_retorna_lista_vazia_quando_diretorio_nao_existe(self) -> None:
        """Diretorio inexistente deve retornar lista vazia."""
        docs = carregar_pdfs("/caminho/que/nao/existe")
        assert docs == []

    def test_retorna_lista_vazia_quando_sem_pdfs(self, tmp_dirs) -> None:
        """Diretorio sem PDFs deve retornar lista vazia."""
        docs = carregar_pdfs(tmp_dirs["data"])
        assert docs == []

    def test_carrega_pdfs_com_metadados(self, tmp_dirs) -> None:
        """Deve carregar PDFs e adicionar metadados de arquivo e fonte."""
        nome = "teste_curriculo.pdf"
        caminho = os.path.join(tmp_dirs["data"], nome)
        _criar_pdf_valido(caminho, "Ana Silva - Desenvolvedora Backend com Python e PostgreSQL.")

        docs = carregar_pdfs(tmp_dirs["data"])
        assert len(docs) == 1
        assert docs[0].metadata["arquivo"] == nome
        assert docs[0].metadata["fonte"] == caminho
        assert "Ana Silva" in docs[0].page_content


class TestDividirEmChunks:
    """Testes para dividir_em_chunks."""

    def test_divide_documentos_em_chunks(self) -> None:
        """Deve dividir documentos longos em multiplos chunks."""
        from langchain_core.documents import Document

        doc = Document(
            page_content="A " * 600,  # 1200 chars, maior que CHUNK_SIZE=500
            metadata={"arquivo": "x.pdf"},
        )
        chunks = dividir_em_chunks([doc])
        assert len(chunks) >= 2
        assert all(c.metadata["arquivo"] == "x.pdf" for c in chunks)


class TestCarregarOuConstruirIndice:
    """Testes para carregar_ou_construir_indice (integracao leve com mock)."""

    @patch("ingest.HuggingFaceEmbeddings")
    @patch("ingest.FAISS")
    def test_constroi_indice_quando_nao_existe(
        self, mock_faiss: MagicMock, mock_embeddings: MagicMock, tmp_dirs
    ) -> None:
        """Quando nao ha indice, deve carregar PDFs, criar chunks e construir indice."""
        mock_embeddings.return_value = MagicMock()
        mock_indice = MagicMock()
        mock_faiss.from_documents.return_value = mock_indice

        # Cria um PDF valido
        caminho_pdf = os.path.join(tmp_dirs["data"], "curriculo.pdf")
        _criar_pdf_valido(caminho_pdf, "Conteudo do curriculo para teste de indexacao.")

        indice = carregar_ou_construir_indice(tmp_dirs["data"], tmp_dirs["vectorstore"])

        mock_faiss.from_documents.assert_called_once()
        mock_indice.save_local.assert_called_once_with(tmp_dirs["vectorstore"])
        assert indice == mock_indice

    @patch("ingest.HuggingFaceEmbeddings")
    @patch("ingest.FAISS")
    def test_carrega_indice_existente(
        self, mock_faiss: MagicMock, mock_embeddings: MagicMock, tmp_dirs
    ) -> None:
        """Quando indice existe, deve carregalo do disco."""
        mock_embeddings.return_value = MagicMock()
        mock_indice = MagicMock()
        mock_faiss.load_local.return_value = mock_indice

        # Cria arquivos de indice existentes
        open(os.path.join(tmp_dirs["vectorstore"], "index.faiss"), "wb").close()
        open(os.path.join(tmp_dirs["vectorstore"], "index.pkl"), "wb").close()

        indice = carregar_ou_construir_indice(tmp_dirs["data"], tmp_dirs["vectorstore"])

        mock_faiss.load_local.assert_called_once()
        assert indice == mock_indice

    @patch("ingest.HuggingFaceEmbeddings")
    def test_erro_quando_sem_pdfs_e_sem_indice(
        self, mock_embeddings: MagicMock, tmp_dirs
    ) -> None:
        """Deve levantar FileNotFoundError se nao houver PDFs nem indice."""
        mock_embeddings.return_value = MagicMock()
        with pytest.raises(FileNotFoundError):
            carregar_ou_construir_indice(tmp_dirs["data"], tmp_dirs["vectorstore"])
