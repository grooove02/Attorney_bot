from app.retrieval import retrieve


def test_retrieval_returns_relevant_chunk():
    rows = [
        (1, "contract.pdf", 1, 0, "The agreement may be terminated with thirty days written notice."),
        (2, "contract.pdf", 2, 1, "The parties agree to arbitration in New York."),
        (3, "contract.pdf", 3, 2, "Invoices are payable within fifteen days."),
    ]

    hits = retrieve("termination notice", rows, top_k=2)

    assert hits
    assert hits[0].document_name == "contract.pdf"
    assert "terminated" in hits[0].text.lower()
