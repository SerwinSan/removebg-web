from fastapi import FastAPI, File, UploadFile, Request, Form
from fastapi.responses import Response
from fastapi.templating import Jinja2Templates
from rembg import remove
from PIL import Image
import io

app = FastAPI()

templates = Jinja2Templates(directory="templates")

@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/process-image")
async def process_image(
    file: UploadFile = File(...),
    bg_color: str = Form("transparan") # Menerima input warna dari form
):
    # 1. Baca file gambar asli
    contents = await file.read()
    
    # 2. Hapus background (hasilnya bytes)
    output_contents = remove(contents)
    
    # 3. Proses Ganti Warna (Jika bukan transparan)
    if bg_color != "transparan":
        # Konversi bytes ke Objek Gambar Pillow (RGBA)
        img = Image.open(io.BytesIO(output_contents)).convert("RGBA")
        
        # Buat gambar background baru dengan warna yang dipilih
        # Ukurannya sama dengan gambar asli
        new_bg = Image.new("RGBA", img.size, bg_color)
        
        # Tempelkan gambar orang (foreground) ke atas background warna
        # Parameter ketiga 'img' adalah mask (agar transparansi terjaga)
        new_bg.paste(img, (0, 0), img)
        
        # Simpan hasil gabungan kembali ke format bytes
        buf = io.BytesIO()
        new_bg.save(buf, format="PNG")
        output_contents = buf.getvalue()

    # 4. Kembalikan hasil
    return Response(content=output_contents, media_type="image/png")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)