def test_reports_pdf_and_assistant_fallback(client, auth_headers):
    # Generate report even with empty DB
    rpt = client.post("/api/reports/generate", headers=auth_headers, json={"title": "Test Report"})
    assert rpt.status_code == 201
    report_id = rpt.json()["id"]

    pdf_res = client.get(f"/api/reports/{report_id}/pdf", headers=auth_headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF")

    # Assistant chat without Gemini key uses grounded local fallback
    chat_res = client.post(
        "/api/assistant/chat",
        headers=auth_headers,
        json={"message": "What vulnerabilities were found on my network?"},
    )
    assert chat_res.status_code == 200
    assert "MATRIXX" in chat_res.json()["message"]
    assert chat_res.json()["gemini_configured"] is False
