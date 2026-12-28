import pymupdf
from fastapi import UploadFile, HTTPException


MAX_PDF_PAGES = 100


async def extract_pdf_file(file: UploadFile):

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty."
            )

        pdf = pymupdf.open(
            stream=content,
            filetype="pdf"
        )

        try:
            if pdf.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Password-protected PDFs are not supported."
                )

            if pdf.page_count > MAX_PDF_PAGES:
                raise HTTPException(
                    status_code=400,
                    detail="PDF exceeds the 100-page limit."
                )

            if pdf.page_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail="The PDF contains no pages."
                )

            extracted_text = []

            for page in pdf:
                extracted_text.append(page.get_text())

            document_text = "\n".join(extracted_text)

            if not document_text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="No readable text found in the PDF. Scanned PDFs require OCR."
                )

            return document_text

        finally:
            pdf.close()

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to process this PDF. It may be corrupted or invalid."
        )

    finally:
        await file.seek(0)
