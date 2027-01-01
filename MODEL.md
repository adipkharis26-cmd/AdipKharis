# Model yang dipakai aplikasi koin

| File | Isi | Dipakai untuk |
|---|---|---|
| `model_7020/E4.pt` | 5 kelas (rp100, rp1000, rp200, rp500, sisi_garuda) | **model utama** web app dan uji terbaik (8 dari 11 foto) |
| `E1/best.pt` | 4 kelas, E1 dari `04_model_4kelas` | **model kedua** aplikasi desktop: menebak nominal sisi Garuda. Web tidak memakainya lagi, nominal sisi Garuda ditentukan dari jarak dan diameter |
| `model_7020/E1.pt` | 5 kelas, E1 dari `04_model_7020` | pembanding |
| `E5/train/weights/best.pt` | 4 kelas, E5 (scale 0.05 + data internet Garuda) | pembanding (1 dari 11 foto) |

Jalankan uji 11 foto (dari folder `TA_KOIN/app`):

    python app_koin.py --folder "../../UJI DATA SET" --kunci "../../UJI DATA SET/kunci.csv" \
        --model ../../model_7020/E4.pt --model-garuda ../../E1/best.pt --imgsz 1280

Web app (dari folder `TA_KOIN/web`): `python server.py`, lalu buka http://localhost:8000.

YOLOv13 tidak ikut di repo. Pasang sesuai `TA_KOIN/app/README.md` bagian A:
`git clone --depth 1 https://github.com/iMoonLab/yolov13 yolov13` lalu `pip install --no-deps -e yolov13`.
