import pytest
from unittest.mock import patch, AsyncMock

@pytest.mark.asyncio
async def test_cv_upload_pdf(client):
    with patch("app.services.cv_service.save_cv", new_callable=AsyncMock) as mock_save:
        mock_save.return_value = "/fake/path/cv.pdf"

        response = await client.post(
            "/cv/upload",
            files={
                "file": ("cv.pdf", "fake pdf content", "application/pdf")
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["filename"] == "cv.pdf"
        assert data["path"] == "/fake/path/cv.pdf"
